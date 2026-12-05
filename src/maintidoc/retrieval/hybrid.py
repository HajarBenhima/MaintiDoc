"""Recherche hybride (étape 2) : plusieurs recherches -> fusion RRF -> reranker.

1. Trois listes de candidats :
   - BGE-M3 sur la question d'origine (texte, tableaux, descriptions de figures) ;
   - BGE-M3 sur sa traduction anglaise (les documents sont en anglais) ;
   - CLIP multilingue sur les images (la question en français est comprise directement) ;
   - si le technicien joint une photo : CLIP image -> image (figures du manuel qui ressemblent
     à la photo).
2. Fusion RRF (Reciprocal Rank Fusion) : chaque liste « vote » selon le rang,
   score = somme de 1 / (60 + rang). Les scores des différents modèles ne sont pas
   comparables entre eux ; les rangs, si.
3. Reranker (cross-encoder) : il relit la question ET chaque candidat ensemble, ce qui est
   plus précis qu'une simple distance entre vecteurs. On garde les k meilleurs.
Les filtres d'accès (groupes) et de documents s'appliquent à chaque recherche.
"""
from functools import lru_cache

from llama_index.core.schema import NodeWithScore, TextNode
from llama_index.core.vector_stores import VectorStoreQuery

from maintidoc.config import RERANKER_MODEL, RRF_K
from maintidoc.retrieval.search import build_filters, search_queries
from maintidoc.retrieval.stores import image_store, text_embed_model, text_store


def key(meta: dict) -> tuple:
    """Identifiant commun d'un élément : une figure a le même element_id dans la table
    texte (description) et dans la table images (vecteur CLIP)."""
    return meta.get("doc_name"), meta.get("element_id")


def rrf(result_lists: list[list[tuple]], k: int = RRF_K) -> list[tuple]:
    """Fusion par rangs. result_lists : listes de clés triées du meilleur au moins bon."""
    scores: dict[tuple, float] = {}
    for results in result_lists:
        for rank, item in enumerate(results):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank + 1)
    return sorted(scores, key=scores.get, reverse=True)


def _text_candidates(query: str, n: int, type_, doc_names, groups) -> list[NodeWithScore]:
    res = text_store().query(VectorStoreQuery(
        query_embedding=text_embed_model().get_query_embedding(query),
        similarity_top_k=n, filters=build_filters(type_, doc_names, groups)))
    return [NodeWithScore(node=nd, score=s) for nd, s in zip(res.nodes or [], res.similarities or [])]


def _image_candidates(query: str, n: int, doc_names, groups,
                      photo: str | None = None) -> list[NodeWithScore]:
    from maintidoc.retrieval.clip_encoder import embed_image, embed_text_multilingual
    vector = embed_image(photo) if photo else embed_text_multilingual(query)
    res = image_store().query(VectorStoreQuery(
        query_embedding=vector, similarity_top_k=n,
        filters=build_filters(None, doc_names, groups)))
    out = []
    for nd, s in zip(res.nodes or [], res.similarities or []):
        m = nd.metadata
        text = (f"{m.get('figure_label') or 'Figure'} (page {m.get('page')})\n"
                f"Légende : {m.get('figure_caption') or '—'}\nDescription : {m.get('caption', '')}")
        out.append(NodeWithScore(node=TextNode(text=text, metadata={**m, "type": "image_description"}),
                                 score=s))
    return out


@lru_cache
def reranker():
    from sentence_transformers import CrossEncoder
    return CrossEncoder(RERANKER_MODEL, device="cpu", max_length=512)


def rerank(question: str, nodes: list[NodeWithScore], k: int, model=None) -> list[NodeWithScore]:
    if not nodes:
        return []
    model = model or reranker()
    scores = model.predict([(question, n.node.get_content()) for n in nodes], show_progress_bar=False)
    ranked = sorted(zip(nodes, scores), key=lambda p: float(p[1]), reverse=True)[:k]
    return [NodeWithScore(node=n.node, score=float(s)) for n, s in ranked]


def hybrid_search(question: str, k: int = 5, n_candidates: int = 20, type_: str | None = None,
                  doc_names: list[str] | None = None, groups: list[str] | None = None,
                  use_images: bool = True, use_reranker: bool = True,
                  reranker_model=None, photo: str | None = None) -> list[NodeWithScore]:
    """Candidats fusionnés (RRF) puis reclassés. type_ limite aux passages d'un type.
    photo : chemin d'une photo du technicien (ajoute une liste CLIP image -> image)."""
    if groups is not None and not groups:
        return []
    lists, pool = [], {}
    for q in search_queries(question):                       # question + traduction anglaise
        found = _text_candidates(q, n_candidates, type_, doc_names, groups)
        lists.append([key(n.node.metadata) for n in found])
        for n in found:
            pool.setdefault(key(n.node.metadata), n)
    if use_images and type_ in (None, "image_description"):
        found = _image_candidates(question, max(5, n_candidates // 4), doc_names, groups)
        lists.append([key(n.node.metadata) for n in found])
        for n in found:
            pool.setdefault(key(n.node.metadata), n)         # la description texte est prioritaire
    if photo and type_ in (None, "image_description"):
        found = _image_candidates(question, max(5, n_candidates // 4), doc_names, groups, photo)
        lists.append([key(n.node.metadata) for n in found])
        for n in found:
            pool.setdefault(key(n.node.metadata), n)
    fused = [pool[kk] for kk in rrf(lists)][:n_candidates]
    if not use_reranker:
        return fused[:k]
    return rerank(question, fused, k, reranker_model)
