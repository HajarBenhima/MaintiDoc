"""Pipeline RAG simple : recherche -> contexte -> LLM (Qwen via Ollama)."""
import re

from maintidoc.config import ANSWER_MAX_TOKENS, load_prompt
from maintidoc.llm import get_llm
from maintidoc.retrieval.search import (format_context, search_images, search_queries,
                                        search_text)
from maintidoc.safety.guard import is_action_request, refusal_response

P = load_prompt("answer_v3")
VISUAL_REQUEST = re.compile(r"\b(figures?|fig\.|sch[ée]mas?|images?|photos?|illustrations?|dessins?|"
                            r"vues?|montre|affiche|diagrammes?)\b", re.I)


def answer(question: str, k: int = 5, n_images: int = 2,
           doc_names: list[str] | None = None, groups: list[str] | None = None) -> dict:
    """groups : groupes d'accès de l'utilisateur (None = administration, sans filtre)."""
    if is_action_request(question):          # garde-fou avant tout appel au LLM
        return refusal_response()
    nodes = search_text(question, k=k, doc_names=doc_names, groups=groups)
    # Images affichées : d'abord les figures dont la description a été retrouvée
    # (cohérentes avec la réponse). CLIP seulement à défaut, et seulement si la question
    # demande un visuel : CLIP renvoie toujours « les images les plus proches », même
    # quand aucune ne convient (ex. une question sur un score dans un tableau).
    described = [n for n in nodes if n.node.metadata.get("type") == "image_description"]
    images = [(n.node.metadata, n.score) for n in described[:n_images]]
    if not images and VISUAL_REQUEST.search(question):
        images = [(img.metadata, s) for img, s in search_images(
            question, k=n_images, doc_names=doc_names, groups=groups)]
    msgs = [("system", P["system"]),
            ("user", P["user"].format(context=format_context(nodes), question=question))]
    out = get_llm(0.1, ANSWER_MAX_TOKENS).invoke(msgs).content
    return {
        "answer": out,
        "status": "answered",
        "sources": [{**n.node.metadata, "score": n.score} for n in nodes],
        "images": [{**m, "score": s} for m, s in images],
        "search_queries": search_queries(question),
        "prompt_version": P["version"],
    }
