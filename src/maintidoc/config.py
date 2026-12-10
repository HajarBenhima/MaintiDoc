"""Configuration centralisée (lue depuis .env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")
# Le client MCP lance le serveur dans un sous-processus : sans cette ligne, les tokenizers
# Hugging Face affichent un avertissement à chaque appel.
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

PG = dict(
    host=os.getenv("PG_HOST", "localhost"),
    port=os.getenv("PG_PORT", "5432"),
    user=os.getenv("PG_USER", "maintidoc"),
    password=os.getenv("PG_PASSWORD", "maintidoc"),
    database=os.getenv("PG_DB", "maintidoc"),
)

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_LLM = os.getenv("OLLAMA_LLM", "qwen2.5:7b")
OLLAMA_VLM = os.getenv("OLLAMA_VLM", "qwen2.5vl:7b")
# Contexte du LLM (tokens). 8192 suffit (prompt + résultats d'outils raccourcis) et réserve
# deux fois moins de mémoire que 16384 : sur un poste à 16 Go, cela évite le swap.
LLM_NUM_CTX = int(os.getenv("LLM_NUM_CTX", "8192"))
# Longueur max d'une réponse (tokens). Sur CPU, l'écriture (~5 tokens/s) domine le temps total.
ANSWER_MAX_TOKENS = int(os.getenv("ANSWER_MAX_TOKENS", "600"))
# Durée pendant laquelle Ollama garde le modèle en mémoire entre deux questions.
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "30m")
# Délai max d'un appel à Ollama (s) : sans lui, un serveur bloqué fige l'application.
OLLAMA_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "600"))
# Reformulation de la requête en anglais (corpus anglophone, questions en français)
QUERY_TRANSLATION = os.getenv("QUERY_TRANSLATION", "true").lower() == "true"

TEXT_EMBED_MODEL = os.getenv("TEXT_EMBED_MODEL", "BAAI/bge-m3")
TEXT_EMBED_DIM = int(os.getenv("TEXT_EMBED_DIM", "1024"))
CLIP_MODEL = os.getenv("CLIP_MODEL", "openai/clip-vit-base-patch32")
CLIP_DIM = int(os.getenv("CLIP_DIM", "512"))
# Encodeur de texte multilingue aligné sur l'espace image de CLIP ViT-B/32 :
# une question en français trouve directement les images (pas de réindexation).
CLIP_TEXT_MODEL = os.getenv("CLIP_TEXT_MODEL", "sentence-transformers/clip-ViT-B-32-multilingual-v1")

# Étape 2 : recherche hybride (fusion RRF) et reranker
USE_HYBRID = os.getenv("USE_HYBRID", "true").lower() == "true"
RERANKER_BASE = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"
RERANKER_MODEL = os.getenv("RERANKER_MODEL", RERANKER_BASE)
if RERANKER_MODEL.startswith("models/"):      # reranker adapté (L2.4), non versionné dans Git
    _local = PROJECT_ROOT / RERANKER_MODEL
    RERANKER_MODEL = str(_local) if _local.exists() else RERANKER_BASE
RRF_K = int(os.getenv("RRF_K", "60"))                 # constante classique de la fusion RRF
RERANK_CANDIDATES = int(os.getenv("RERANK_CANDIDATES", "30"))   # 30 > 20 sur nos questions
# Si tous les passages ont un score de reranker sous ce seuil, aucune source n'est
# pertinente : on répond « absent des documents » sans appeler le LLM.
RERANK_MIN_SCORE = float(os.getenv("RERANK_MIN_SCORE", "-5"))

# Tables PGVector (LlamaIndex ajoute le préfixe "data_")
TEXT_TABLE = "maintidoc_text"
IMAGE_TABLE = "maintidoc_images"

PDF_DIR = PROJECT_ROOT / "data" / "pdfs"
IMAGE_DIR = PROJECT_ROOT / "data" / "images"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

CHUNK_SIZE = 512
CHUNK_OVERLAP = 64
# Pages OCR (tableaux de dépannage...) : passages plus courts, une cause/action par passage
OCR_CHUNK_SIZE = 160
OCR_CHUNK_OVERLAP = 20


# Étape 3 : base de maintenance (fictive), serveur MCP, graphe LangGraph
MAINTENANCE_DB = PROJECT_ROOT / "data" / "maintenance.db"
GRAPH_CHECKPOINTS = PROJECT_ROOT / "data" / "graph_checkpoints.db"
# Secret des jetons (identité et approbation). Jamais dans Git ni dans les prompts.
MAINTIDOC_SECRET = os.getenv("MAINTIDOC_SECRET", "")
# Budgets du graphe, appliqués dans le code. Le guide vise 60 s avec un GPU ; sur notre CPU
# un seul appel au LLM prend 30 à 60 s, d'où une limite plus haute par défaut.
GRAPH_MAX_MCP_CALLS = int(os.getenv("GRAPH_MAX_MCP_CALLS", "3"))
GRAPH_MAX_LLM_CALLS = int(os.getenv("GRAPH_MAX_LLM_CALLS", "6"))
GRAPH_MAX_SECONDS = int(os.getenv("GRAPH_MAX_SECONDS", "300"))


def load_prompt(name: str) -> dict:
    """Charge un prompt versionné depuis prompts/<name>.yaml."""
    import yaml
    with open(PROMPTS_DIR / f"{name}.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)
