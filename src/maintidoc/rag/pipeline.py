"""Pipeline RAG simple : recherche -> contexte -> LLM (Qwen via Ollama)."""
import logging
import re

from maintidoc.config import (ANSWER_MAX_TOKENS, RERANK_CANDIDATES, RERANK_MIN_SCORE,
                              USE_HYBRID, load_prompt)
from maintidoc.llm import get_llm
from maintidoc.rag.citations import from_text, label_context, resolve
from maintidoc.retrieval.search import (format_context, search_images, search_queries,
                                        search_text)
from maintidoc.safety.guard import is_action_request, refusal_response
from maintidoc.schemas import MaintiDocAnswer, PhotoAnalysis, RagDraft

log = logging.getLogger(__name__)
P = load_prompt("answer_v4")            # sortie JSON (RagDraft), citations [S1]...
P_TEXT = load_prompt("answer_v3")       # repli en texte libre si le JSON échoue
VISUAL_REQUEST = re.compile(r"\b(figures?|fig\.|sch[ée]mas?|images?|photos?|illustrations?|dessins?|"
                            r"vues?|montre|affiche|diagrammes?)\b", re.I)


PHOTO_QUESTION = "Quel est cet équipement et que dois-je vérifier d'après le manuel ?"


def read_photo(photo: str, question: str) -> tuple[PhotoAnalysis, dict | None]:
    """Analyse la photo. Renvoie (analyse, réponse « demande de précision » si la photo est
    inexploitable, sinon None). Utilisé par le RAG simple et par l'agent."""
    from maintidoc.vision.analyze import analyze_photo, clarification
    a = analyze_photo(photo, question)
    if a.usable:
        return a, None
    result = MaintiDocAnswer(status="needs_clarification",
                             answer=f"Je ne peux pas exploiter cette photo : {a.problem}.",
                             clarification_question=clarification(a))
    return a, {"answer": result.answer, "status": result.status, "structured": result.model_dump(),
               "sources": [], "images": [], "photo_analysis": a.model_dump(),
               "prompt_version": "visual_analysis_v1"}


def with_photo(question: str, a: PhotoAnalysis) -> str:
    """Question enrichie de ce que montre la photo (pour le LLM ou l'agent)."""
    from maintidoc.vision.analyze import describe
    return (f"{question}\n\nPHOTO JOINTE (analyse automatique, ce n'est pas une source, "
            f"ne la cite pas) :\n{describe(a)}")


def answer(question: str, k: int = 5, n_images: int = 2,
           doc_names: list[str] | None = None, groups: list[str] | None = None,
           photo: str | None = None) -> dict:
    """groups : groupes d'accès de l'utilisateur (None = administration, sans filtre).
    photo : chemin d'une photo de terrain jointe à la question (étape 2)."""
    question = (question or "").strip() or (PHOTO_QUESTION if photo else "")
    if is_action_request(question):          # garde-fou avant tout appel au LLM
        return refusal_response()
    analysis = None
    if photo:
        analysis, early = read_photo(photo, question)
        if early:                            # photo floue, sombre, non identifiable...
            return early
    # la recherche porte sur la question + ce que la photo montre (équipement, organes)
    query = (f"{question} {analysis.search_query or analysis.equipment_type}" if analysis
             else question)
    if USE_HYBRID:                           # fusion RRF (texte FR/EN + CLIP) puis reranker
        from maintidoc.retrieval.hybrid import hybrid_search
        nodes = hybrid_search(query, k=k, n_candidates=RERANK_CANDIDATES,
                              doc_names=doc_names, groups=groups, photo=photo)
    else:
        nodes = search_text(query, k=k, doc_names=doc_names, groups=groups)
    # Images affichées : d'abord les figures dont la description a été retrouvée
    # (cohérentes avec la réponse). CLIP seulement à défaut, et seulement si la question
    # demande un visuel : CLIP renvoie toujours « les images les plus proches », même
    # quand aucune ne convient (ex. une question sur un score dans un tableau).
    described = [n for n in nodes if n.node.metadata.get("type") == "image_description"]
    images = [(n.node.metadata, n.score) for n in described[:n_images]]
    if not images and VISUAL_REQUEST.search(question):
        images = [(img.metadata, s) for img, s in search_images(
            question, k=n_images, doc_names=doc_names, groups=groups)]
    sources = [{**n.node.metadata, "score": n.score} for n in nodes]
    if not nodes or (USE_HYBRID and max(n.score or 0 for n in nodes) < RERANK_MIN_SCORE):
        # aucun passage jugé pertinent par le reranker : on s'abstient, sans appeler le LLM
        result = MaintiDocAnswer(
            status="not_found",
            answer="Les documents accessibles ne contiennent pas d'information sur cette question.",
            uncertainties=["Aucun passage pertinent retrouvé (score du reranker trop bas)."])
        return {"answer": result.answer, "status": result.status,
                "structured": result.model_dump(), "sources": sources, "images": [],
                "search_queries": search_queries(query), "prompt_version": "abstention",
                "photo_analysis": analysis.model_dump() if analysis else None}
    context, labels = label_context(nodes)
    llm_question = with_photo(question, analysis) if analysis else question
    msgs = [("system", P["system"]), ("user", P["user"].format(context=context, question=llm_question))]
    try:
        llm = get_llm(0.1, ANSWER_MAX_TOKENS).with_structured_output(RagDraft, method="json_schema")
        result, version = resolve(llm.invoke(msgs), labels), P["version"]
    except Exception as e:               # JSON invalide ou tronqué : réponse en texte libre
        log.warning("sortie JSON rejetée (%s : %s), repli en texte libre",
                    type(e).__name__, str(e)[:300])
        msgs = [("system", P_TEXT["system"]),
                ("user", P_TEXT["user"].format(context=format_context(nodes), question=llm_question))]
        text = get_llm(0.1, ANSWER_MAX_TOKENS).invoke(msgs).content
        result, version = from_text(text, sources), P_TEXT["version"]
    return {
        "answer": result.answer,
        "status": result.status,
        "structured": result.model_dump(),
        "sources": sources,
        "images": [{**m, "score": s} for m, s in images],
        "search_queries": search_queries(query),
        "prompt_version": version,
        "photo_analysis": analysis.model_dump() if analysis else None,
    }
