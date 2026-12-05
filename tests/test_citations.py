"""Citations vérifiées et sortie structurée (sans LLM)."""
from llama_index.core.schema import NodeWithScore, TextNode

from maintidoc.rag.citations import from_text, label_context, resolve
from maintidoc.schemas import RagDraft

NODES = [
    NodeWithScore(node=TextNode(text="Transformer big : 28.4 BLEU EN-DE", metadata={
        "doc_name": "attention", "source": "attention.pdf", "page": 8,
        "element_id": "table_2", "type": "table"}), score=0.66),
    NodeWithScore(node=TextNode(text="Base model : h = 8 heads", metadata={
        "doc_name": "attention", "source": "attention.pdf", "page": 5,
        "element_id": "chunk_5_8", "type": "text"}), score=0.6),
]


def test_context_is_numbered():
    context, labels = label_context(NODES)
    assert context.startswith("[S1] attention.pdf, page 8") and "[S2]" in context
    assert set(labels) == {"S1", "S2"}


def test_valid_citation_is_resolved():
    _, labels = label_context(NODES)
    r = resolve(RagDraft(status="answered", answer="Score de 28.4 [S1].", citations=["S1"]), labels)
    assert r.status == "answered"
    assert "[attention.pdf | p.8 | table_2]" in r.answer and "[S1]" not in r.answer
    assert [c.element_id for c in r.citations] == ["table_2"]


def test_invented_citation_is_rejected():
    _, labels = label_context(NODES)
    r = resolve(RagDraft(status="answered", answer="Valeur 12 [S7].", citations=["S7"]), labels)
    assert r.invalid_citations == ["S7"] and r.citations == []
    assert r.status == "not_found"           # aucune source valide : réponse non établie


def test_citations_found_in_text_only():
    _, labels = label_context(NODES)
    r = resolve(RagDraft(status="answered", answer="8 têtes [S2], score 28.4 [S1, S2].",
                         citations=[]), labels)
    assert {c.element_id for c in r.citations} == {"table_2", "chunk_5_8"}


def test_agent_text_references_checked():
    sources = [n.node.metadata for n in NODES]
    ok = from_text("8 têtes [attention.pdf | p.5 | chunk_5_8].", sources)
    assert ok.status == "answered" and ok.citations[0].page == 5
    bad = from_text("8 têtes [attention.pdf | p.99 | chunk_99_1].", sources)
    assert bad.citations == [] and bad.invalid_citations
    none = from_text("Les documents ne contiennent pas cette information.", sources)
    assert none.status == "not_found"


def test_messy_citation_field():
    _, labels = label_context(NODES)
    r = resolve(RagDraft(status="answered", answer="Score 28.4 [S1].",
                         citations=["28.4 [S1]", "s2"]), labels)
    assert {c.element_id for c in r.citations} == {"table_2", "chunk_5_8"}


def test_nom_de_fichier_deforme_corrige():
    src = [{"source": "gardner_denver_compresseur_K75-100B.pdf", "page": 15,
            "element_id": "figure_15_6", "doc_name": "gardner"}]
    r = from_text("Remplacer le filtre [garden_denver_compresseur_K75-100B.pdf | p.15 | "
                  "figure_15_6].", src)
    assert r.status == "answered" and len(r.citations) == 1 and not r.invalid_citations
    assert "gardner_denver" in r.answer
    # mauvais élément : toujours refusé
    r = from_text("Voir [garden_denver_compresseur_K75-100B.pdf | p.15 | figure_15_9].", src)
    assert r.invalid_citations
