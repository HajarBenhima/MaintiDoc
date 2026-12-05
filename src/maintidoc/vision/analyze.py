"""Analyse d'une photo de terrain : contrôle de qualité, puis lecture par le VLM (Qwen3-VL).

Le résultat (PhotoAnalysis) sert à :
- demander une précision si la photo est inexploitable (pas de recherche dans ce cas) ;
- enrichir la recherche (type d'équipement, organes, textes lus sur la plaque) ;
- donner au LLM ce que montre la photo. La photo n'est PAS une source : seuls les passages
  des manuels peuvent être cités.
"""
import io
import logging

import ollama
from PIL import Image

from maintidoc.config import (LLM_NUM_CTX, OLLAMA_BASE_URL, OLLAMA_KEEP_ALIVE, OLLAMA_TIMEOUT,
                              OLLAMA_VLM, load_prompt)
from maintidoc.schemas import PhotoAnalysis
from maintidoc.vision.quality import measure, problems

log = logging.getLogger(__name__)
P = load_prompt("visual_analysis_v1")
_client = ollama.Client(host=OLLAMA_BASE_URL, timeout=OLLAMA_TIMEOUT)
VLM_SIDE = 768        # le temps du VLM croît avec le nombre de pixels : on réduit la photo


def _small(path: str) -> bytes:
    img = Image.open(path).convert("RGB")
    img.thumbnail((VLM_SIDE, VLM_SIDE))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def analyze_photo(path: str, question: str = "") -> PhotoAnalysis:
    m = measure(path)
    defects = problems(m)
    if defects:                              # inutile d'appeler le VLM
        return PhotoAnalysis(usable=False, problem=", ".join(defects), quality=m)
    r = _client.chat(model=OLLAMA_VLM, format=PhotoAnalysis.vlm_schema(),
                     # même num_ctx que le LLM : sinon Ollama recharge le modèle à chaque changement
                     options={"temperature": 0, "num_predict": 400, "repeat_penalty": 1.15,
                              "num_ctx": LLM_NUM_CTX},
                     keep_alive=OLLAMA_KEEP_ALIVE,
                     messages=[{"role": "user", "images": [_small(path)],
                                "content": P["prompt"].format(question=question or "(aucune)")}])
    try:
        a = PhotoAnalysis.model_validate_json(r["message"]["content"])
    except ValueError as e:
        log.warning("analyse de photo invalide : %s", str(e)[:200])
        return PhotoAnalysis(usable=False, problem="la photo n'a pas pu être analysée", quality=m)
    if a.equipment_type.strip().lower() in ("", "inconnu", "unknown"):
        a.usable = False
        a.problem = a.problem or "l'équipement n'est pas identifiable sur la photo"
    a.quality = m
    return a


def clarification(a: PhotoAnalysis) -> str:
    """Question posée au technicien quand la photo est inexploitable."""
    return ("Pouvez-vous envoyer une autre photo, nette et bien éclairée, qui montre "
            "l'équipement en entier ou sa plaque signalétique, et préciser de quel équipement "
            "il s'agit ?")


def describe(a: PhotoAnalysis) -> str:
    """Résumé de l'analyse, ajouté au contexte du LLM."""
    parts = [f"Équipement : {a.equipment_type}"]
    if a.components:
        parts.append("Organes visibles : " + ", ".join(a.components))
    if a.visible_text:
        parts.append("Textes lisibles : " + " ; ".join(a.visible_text))
    parts.append("Anomalies visibles : " + (", ".join(a.observations) or "aucune signalée"))
    return "\n".join(parts)
