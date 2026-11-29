"""Fonctions de recherche (texte, tableaux, descriptions, CLIP).

- filtre par groupes d'accès (groups) appliqué dans la requête vectorielle ;
- filtre optionnel par document (doc_names) ;
- requête multilingue : question d'origine + reformulation anglaise, résultats fusionnés.
"""
from llama_index.core import VectorStoreIndex
from llama_index.core.schema import MetadataMode, NodeWithScore
from llama_index.core.vector_stores import (FilterOperator, MetadataFilter,
                                            MetadataFilters, VectorStoreQuery)

from maintidoc.access import check_ids
from maintidoc.retrieval.query import translate_query
from maintidoc.retrieval.stores import image_store, text_embed_model, text_store


def build_filters(type_: str | None = None, doc_names: list[str] | None = None,
                  groups: list[str] | None = None) -> MetadataFilters | None:
    """groups=None : pas de filtre d'accès (scripts d'administration uniquement).
    Les valeurs sont validées : PGVectorStore les insère telles quelles dans le SQL."""
    filters = []
    if type_:
        filters.append(MetadataFilter(key="type", value=check_ids([type_], "type")[0]))
    if doc_names:
        filters.append(MetadataFilter(key="doc_name", value=check_ids(doc_names, "document"),
                                      operator=FilterOperator.IN))
    if groups is not None:
        filters.append(MetadataFilter(key="access_groups", value=check_ids(groups, "groupe"),
                                      operator=FilterOperator.ANY))
    return MetadataFilters(filters=filters) if filters else None


def search_queries(query: str, translate: bool = True) -> list[str]:
    queries = [query]
    en = translate_query(query) if translate else ""
    if en and en.lower() != query.lower():
        queries.append(en)
    return queries


def search_text(query: str, k: int = 5, type_: str | None = None,
                doc_names: list[str] | None = None, translate: bool = True,
                groups: list[str] | None = None) -> list[NodeWithScore]:
    """type_ : None (tout), 'text', 'table' ou 'image_description'."""
    if groups is not None and not groups:       # aucun groupe : aucun accès
        return []
    index = VectorStoreIndex.from_vector_store(text_store(), embed_model=text_embed_model())
    retriever = index.as_retriever(similarity_top_k=k,
                                   filters=build_filters(type_, doc_names, groups))
    best: dict[str, NodeWithScore] = {}
    for q in search_queries(query, translate):
        for n in retriever.retrieve(q):
            if n.node.node_id not in best or (n.score or 0) > (best[n.node.node_id].score or 0):
                best[n.node.node_id] = n
    return sorted(best.values(), key=lambda n: n.score or 0, reverse=True)[:k]


def search_images(query: str, k: int = 3, doc_names: list[str] | None = None,
                  groups: list[str] | None = None) -> list[tuple]:
    """Recherche texte -> image avec CLIP (requête anglaise si disponible)."""
    if groups is not None and not groups:
        return []
    from maintidoc.retrieval.clip_encoder import embed_text
    q = search_queries(query)[-1]          # CLIP comprend surtout l'anglais
    res = image_store().query(VectorStoreQuery(query_embedding=embed_text(q),
                                               similarity_top_k=k,
                                               filters=build_filters(None, doc_names, groups)))
    return list(zip(res.nodes or [], res.similarities or []))


def reference(meta: dict) -> str:
    return f"[{meta.get('source')} | p.{meta.get('page')} | {meta.get('element_id', meta.get('type'))}]"


def _clip(text: str, max_chars: int | None) -> str:
    if not max_chars or len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + " […]"


def format_context(nodes: list[NodeWithScore], max_chars: int | None = None) -> str:
    """Bloc de contexte avec identifiants de source citables.
    max_chars : longueur max de chaque passage (contexte plus court = réponse plus rapide)."""
    return "\n\n---\n\n".join(
        f"{reference(n.node.metadata)}\n"
        f"{_clip(n.node.get_content(metadata_mode=MetadataMode.NONE), max_chars)}"
        for n in nodes)
