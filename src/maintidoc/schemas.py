"""Sorties structurées de MaintiDoc (validées avec Pydantic).

- RagDraft : ce que le LLM doit produire (JSON contraint par Ollama). Il cite les passages
  par leur numéro court [S1], [S2]... donné dans le contexte.
- MaintiDocAnswer : la réponse finale renvoyée à l'interface et à l'API, après
  vérification des citations par le code.
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field

Status = Literal["answered", "needs_clarification", "not_found", "refused"]


class Citation(BaseModel):
    document_id: str                 # doc_name du document
    source: str                      # nom du fichier PDF
    page: int
    element_id: str                  # chunk_..., table_..., figure_...


class RagDraft(BaseModel):
    """Format demandé au LLM."""
    status: Status = Field(description="answered si le contexte répond ; not_found si le "
                           "contexte ne contient pas l'information ; needs_clarification si "
                           "la question est ambiguë ou incomplète")
    answer: str = Field(description="réponse en français, environ 150 mots, avec les numéros "
                        "des passages entre crochets, ex. [S1]")
    citations: list[str] = Field(default_factory=list,
                                 description="numéros des passages utilisés, ex. [\"S1\", \"S3\"]")
    uncertainties: list[str] = Field(default_factory=list,
                                     description="ce qui n'est pas établi par le contexte")
    clarification_question: Optional[str] = Field(
        default=None, description="question à poser au technicien si needs_clarification")


class PhotoAnalysis(BaseModel):
    """Ce que le VLM voit sur une photo de terrain (prompt visual_analysis_v1)."""
    equipment_type: str = Field(default="inconnu", description="type d'équipement, ou inconnu")
    components: list[str] = Field(default_factory=list, description="organes visibles")
    visible_text: list[str] = Field(default_factory=list, description="textes lisibles")
    observations: list[str] = Field(default_factory=list, description="anomalies visibles")
    usable: bool = Field(default=True, description="false si la photo est inexploitable")
    problem: Optional[str] = Field(default=None, description="pourquoi la photo est inexploitable")
    search_query: str = Field(default="", description="requête courte pour chercher dans le manuel")
    quality: dict = Field(default_factory=dict)          # mesures de quality.py (pas pour le VLM)

    @classmethod
    def vlm_schema(cls) -> dict:
        s = cls.model_json_schema()
        s["properties"].pop("quality", None)
        s["required"] = ["equipment_type", "components", "visible_text", "observations",
                         "usable", "search_query"]
        return s


class TicketText(BaseModel):
    """Ce que le LLM rédige pour un brouillon de ticket (prompt ticket_draft_v1).
    L'équipement et les sources sont ajoutés par le code, pas par le LLM."""
    title: str = Field(description="titre court, moins de 100 caractères")
    description: str = Field(description="description factuelle, 3 à 6 lignes")
    priority: Literal["basse", "normale", "haute", "urgente"]
    priority_reason: str = Field(default="", description="une phrase")


class MaintiDocAnswer(BaseModel):
    """Réponse finale, citations vérifiées."""
    status: Status
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    clarification_question: Optional[str] = None
    proposed_action: Optional[str] = None        # étape 3 (tickets) ; toujours None en V2
    invalid_citations: list[str] = Field(default_factory=list)   # citées mais non récupérées
