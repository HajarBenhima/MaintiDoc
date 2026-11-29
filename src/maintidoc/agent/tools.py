"""Outils de recherche exposés à l'agent LangChain.

Le filtre de documents (doc_names) et les groupes d'accès (groups) sont transmis par
la configuration d'exécution (config["configurable"]) : le LLM ne peut pas les modifier.

Chaque outil renvoie (texte pour le LLM, artifact) : l'artifact contient les sources
et images trouvées, affichées par l'interface sans passer par le modèle.
"""
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from maintidoc.retrieval.search import format_context, reference, search_images, search_text

MIN_TABLE_SCORE = 0.45   # en dessous, on complète par une recherche texte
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


@tool(response_format="content_and_artifact")
def rechercher_texte(query: str, config: RunnableConfig) -> tuple[str, dict]:
    """Recherche des passages textuels dans les documents techniques indexés.
    À utiliser pour les définitions, explications, procédures, consignes et valeurs
    mentionnées dans le texte."""
    nodes = search_text(query, k=3, type_="text", **_scope(config))
    return format_context(nodes, TEXT_CHARS) or "Aucun résultat.", _artifact(nodes)


@tool(response_format="content_and_artifact")
def rechercher_tableaux(query: str, config: RunnableConfig) -> tuple[str, dict]:
    """Recherche dans les TABLEAUX des documents (valeurs numériques, scores,
    paramètres, codes d'erreur, matrices de dépannage)."""
    scope = _scope(config)
    tables = search_text(query, k=3, type_="table", **scope)
    out, nodes = format_context(tables, TABLE_CHARS), list(tables)
    if not tables or (tables[0].score or 0) < MIN_TABLE_SCORE:
        extra = search_text(query, k=3, type_="text", **scope)
        nodes += extra
        out = (out + "\n\n" if out else "Aucun tableau pertinent.\n\n") + \
            "Passages texte complémentaires :\n" + format_context(extra, TEXT_CHARS)
    return out, _artifact(nodes)


@tool(response_format="content_and_artifact")
def rechercher_figures(query: str, config: RunnableConfig) -> tuple[str, dict]:
    """Recherche des FIGURES, schémas ou images et renvoie leur description et leur page.
    À utiliser quand la question porte sur un schéma, une figure ou une illustration."""
    scope = _scope(config)
    described = search_text(query, k=3, type_="image_description", **scope)
    clip = search_images(query, k=2, **scope)
    parts = [format_context(described, FIGURE_CHARS)]
    for node, score in clip:
        m = node.metadata
        parts.append(f"{reference(m)} {m.get('figure_label', '')} (similarité CLIP {score:.2f})\n"
                     f"Légende : {m.get('figure_caption') or '—'}\n"
                     f"Description : {m.get('caption', '')[:FIGURE_CHARS]}")
    images = [(n.node.metadata, n.score) for n in described] + \
        [(node.metadata, score) for node, score in clip]
    return "\n\n".join(p for p in parts if p) or "Aucune figure.", \
        _artifact(described, images)


TOOLS = [rechercher_texte, rechercher_tableaux, rechercher_figures]
