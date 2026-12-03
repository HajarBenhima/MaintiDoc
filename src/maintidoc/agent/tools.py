"""Outils de recherche exposés à l'agent LangChain.

Le filtre de documents (doc_names) et les groupes d'accès (groups) sont transmis par
la configuration d'exécution (config["configurable"]) : le LLM ne peut pas les modifier.

Chaque outil renvoie (texte pour le LLM, artifact) : l'artifact contient les sources
et images trouvées, affichées par l'interface sans passer par le modèle.
"""
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from maintidoc.config import RERANK_CANDIDATES, USE_HYBRID
from maintidoc.retrieval.search import format_context, search_text

# Seuil « tableau pertinent » : score du reranker (> 0 = jugé pertinent) en mode hybride,
# similarité cosinus BGE-M3 sinon. En dessous, l'outil complète par une recherche texte.
MIN_TABLE_SCORE = 0.0 if USE_HYBRID else 0.45
# Longueur max d'un passage renvoyé au LLM (caractères). Sur CPU, chaque token de contexte
# coûte du temps à chaque appel de l'agent. On préfère moins de passages (k=3) mais entiers :
# couper un passage à 1200 car. faisait perdre la fin des listes (causes de panne).
TEXT_CHARS, TABLE_CHARS, FIGURE_CHARS = 2000, 2000, 1000


def _artifact(nodes=(), images=()) -> dict:
    return {"sources": [{**n.node.metadata, "score": n.score} for n in nodes],
            "images": [{**m, "score": s} for m, s in images]}


def _scope(config: RunnableConfig | None) -> dict:
    """Périmètre de recherche imposé par l'application : documents et groupes d'accès."""
    conf = (config or {}).get("configurable") or {}
    return {"doc_names": conf.get("doc_names") or None, "groups": conf.get("groups")}


def _find(query: str, k: int, type_: str, scope: dict):
    """Recherche d'un type de passage : hybride (RRF + reranker) ou BGE-M3 seul (V1)."""
    if USE_HYBRID:
        from maintidoc.retrieval.hybrid import hybrid_search
        return hybrid_search(query, k=k, n_candidates=RERANK_CANDIDATES, type_=type_, **scope)
    return search_text(query, k=k, type_=type_, **scope)


@tool(response_format="content_and_artifact")
def rechercher_texte(query: str, config: RunnableConfig) -> tuple[str, dict]:
    """Recherche des passages textuels dans les documents techniques indexés.
    À utiliser pour les définitions, explications, procédures, consignes et valeurs
    mentionnées dans le texte."""
    nodes = _find(query, 3, "text", _scope(config))
    return format_context(nodes, TEXT_CHARS) or "Aucun résultat.", _artifact(nodes)


@tool(response_format="content_and_artifact")
def rechercher_tableaux(query: str, config: RunnableConfig) -> tuple[str, dict]:
    """Recherche dans les TABLEAUX des documents (valeurs numériques, scores,
    paramètres, codes d'erreur, matrices de dépannage)."""
    scope = _scope(config)
    tables = _find(query, 3, "table", scope)
    out, nodes = format_context(tables, TABLE_CHARS), list(tables)
    if not tables or (tables[0].score or 0) < MIN_TABLE_SCORE:
        extra = _find(query, 3, "text", scope)
        nodes += extra
        out = (out + "\n\n" if out else "Aucun tableau pertinent.\n\n") + \
            "Passages texte complémentaires :\n" + format_context(extra, TEXT_CHARS)
    return out, _artifact(nodes)


@tool(response_format="content_and_artifact")
def rechercher_figures(query: str, config: RunnableConfig) -> tuple[str, dict]:
    """Recherche des FIGURES, schémas ou images et renvoie leur description et leur page.
    À utiliser quand la question porte sur un schéma, une figure ou une illustration."""
    # en mode hybride, les descriptions (BGE-M3) et les images (CLIP multilingue) sont
    # fusionnées puis reclassées : une seule liste de figures
    figures = _find(query, 3, "image_description", _scope(config))
    images = [(n.node.metadata, n.score) for n in figures if n.node.metadata.get("image_path")]
    return format_context(figures, FIGURE_CHARS) or "Aucune figure.", _artifact(figures, images)


TOOLS = [rechercher_texte, rechercher_tableaux, rechercher_figures]
