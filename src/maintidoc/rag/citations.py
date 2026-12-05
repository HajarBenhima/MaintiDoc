"""Citations : numéros courts dans le contexte, puis vérification par le code.

1. label_context() numérote les passages récupérés : [S1], [S2]...
2. Le LLM cite ces numéros (moins de tokens à écrire qu'une référence complète).
3. resolve() garde seulement les numéros qui existent vraiment, remplace [Sn] par la
   référence lisible [fichier.pdf | p.N | élément] et signale les citations inventées.
Une citation ne peut donc pointer que vers un élément réellement récupéré.
"""
import re
from difflib import SequenceMatcher

from llama_index.core.schema import MetadataMode, NodeWithScore

from maintidoc.schemas import Citation, MaintiDocAnswer, RagDraft

SID = re.compile(r"\bS\d+\b")
SHORT_REF = re.compile(r"\[\s*(S\d+(?:\s*[,;]\s*S\d+)*)\s*\]")
FULL_REF = re.compile(r"\[\s*([^\[\]|]+?\.pdf)\s*\|\s*p\.\s*(\d+)\s*\|\s*([^\]\s|]+)\s*\]", re.I)
NEGATIVE = re.compile(r"\b(aucune?|ne contien\w* pas|pas d'information|introuvable|"
                      r"ne (?:peux|sais) pas)\b", re.I)


def readable(meta: dict) -> str:
    return f"[{meta.get('source')} | p.{meta.get('page')} | {meta.get('element_id', meta.get('type'))}]"


def label_context(nodes: list[NodeWithScore], max_chars: int | None = None) -> tuple[str, dict]:
    """Contexte numéroté et table {"S1": métadonnées, ...}."""
    labels, blocks = {}, []
    for i, n in enumerate(nodes, start=1):
        sid = f"S{i}"
        meta = n.node.metadata
        labels[sid] = meta
        text = n.node.get_content(metadata_mode=MetadataMode.NONE)
        if max_chars and len(text) > max_chars:
            text = text[:max_chars].rsplit(" ", 1)[0] + " […]"
        blocks.append(f"[{sid}] {meta.get('source')}, page {meta.get('page')}, "
                      f"{meta.get('type')} {meta.get('element_id')}\n{text}")
    return "\n\n---\n\n".join(blocks), labels


def _citation(meta: dict) -> Citation:
    return Citation(document_id=meta.get("doc_name", ""), source=meta.get("source", ""),
                    page=int(meta.get("page") or 0), element_id=str(meta.get("element_id", "")))


def resolve(draft: RagDraft, labels: dict) -> MaintiDocAnswer:
    """Vérifie les citations du brouillon et produit la réponse finale."""
    # le modèle écrit parfois « 28.4 [S1] » dans citations : on n'en garde que les numéros
    cited = set(SID.findall(" ".join(draft.citations).upper()))
    for group in SHORT_REF.findall(draft.answer):           # numéros cités dans le texte
        cited |= set(SID.findall(group.upper()))
    valid = [s for s in sorted(cited, key=lambda x: int(x[1:])) if s in labels]
    invalid = sorted(cited - set(valid))

    def replace(m):
        refs = [s.strip().upper() for s in re.split(r"[,;]", m.group(1))]
        return " ".join(readable(labels[s]) for s in refs if s in labels)
    text = SHORT_REF.sub(replace, draft.answer).strip()

    status = draft.status
    uncertainties = [u.strip() for u in draft.uncertainties if u and u.strip()]
    clarification = (draft.clarification_question or "").strip() or None
    if invalid:
        uncertainties.append(f"Citations ignorées (non récupérées) : {', '.join(invalid)}")
    if status == "answered" and not valid:
        status = "not_found"
        uncertainties.append("Aucune source vérifiable n'est citée : la réponse n'est pas établie.")
    return MaintiDocAnswer(status=status, answer=text,
                           citations=[_citation(labels[s]) for s in valid],
                           uncertainties=uncertainties,
                           clarification_question=clarification,
                           invalid_citations=invalid)


def from_text(text: str, sources: list[dict]) -> MaintiDocAnswer:
    """Réponse texte de l'agent -> réponse structurée. Les références complètes
    [fichier | p.N | élément] sont gardées seulement si l'élément a été récupéré."""
    known = {(str(s.get("source")).lower(), str(s.get("page")), str(s.get("element_id"))): s
             for s in sources}
    valid, invalid = {}, []
    for m in list(FULL_REF.finditer(text)):
        src, page, elem = m.group(1).strip(), m.group(2), m.group(3).strip()
        key = (src.lower(), page, elem)
        if key not in known:
            # le modèle déforme parfois le nom du fichier (« garden » pour « gardner ») :
            # on accepte si la page et l'élément ont bien été récupérés et le nom est très proche
            close = [k for k in known if k[1:] == (page, elem)
                     and SequenceMatcher(None, k[0], src.lower()).ratio() >= 0.9]
            if close:
                key = close[0]
                text = text.replace(m.group(0), f"[{known[key].get('source')} | p.{page} | {elem}]")
        if key in known:
            valid[key] = known[key]
        else:
            invalid.append(f"{src} p.{page} {elem}")
    uncertainties = []
    if invalid:
        uncertainties.append(f"Citations ignorées (non récupérées) : {', '.join(invalid)}")
    if valid:
        status = "answered"
    elif NEGATIVE.search(text):
        status = "not_found"
    else:
        status = "answered"
        uncertainties.append("Aucune référence vérifiable dans la réponse.")
    return MaintiDocAnswer(status=status, answer=text,
                           citations=[_citation(m) for m in valid.values()],
                           uncertainties=uncertainties, invalid_citations=invalid)
