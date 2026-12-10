# MaintiDoc — assistant documentaire de maintenance

Assistant documentaire pour techniciens de maintenance. Il répond à partir de PDF
(texte, tableaux, images) avec des références vérifiables (document, page, élément).
Il ne pilote aucun équipement et ne remplace pas un technicien habilité.

Stack : LlamaIndex + PyMuPDF · BGE-M3 · CLIP · PGVector (PostgreSQL) · Qwen3-VL via Ollama · LangChain · LangGraph · MCP · Streamlit · FastAPI.

## Installation

```bash
# 1. Base PGVector
cp .env.example .env
docker compose up -d

# 2. OCR (pages scannées)
brew install tesseract          # Linux : apt install tesseract-ocr

# 3. Modèle Ollama (texte + vision, appel d'outils)
ollama pull qwen3-vl:4b-instruct      # sur GPU : un modèle 7B, à déclarer dans .env

# 4. Python (3.10–3.12)
python3.11 -m venv .venv && source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
pip install -e .
```

Au premier lancement, BGE-M3 (~2,2 Go) et CLIP (~600 Mo) sont téléchargés depuis Hugging Face.

### Mac Intel (x86_64)

- **PyMuPDF** : les dernières versions n'ont pas de paquet précompilé pour Intel. Installer avec
  `pip install --only-binary=pymupdf -r requirements.txt` (sinon pip tente une compilation qui échoue).
- **PyTorch** : le dernier paquet pour Mac Intel est `torch==2.2.2`. Combinaison testée :

  ```bash
  pip install --only-binary=pymupdf,torch "torch==2.2.2" "numpy<2" \
      "transformers>=4.44,<4.50" "sentence-transformers>=3,<4" -r requirements.txt
  ```
- **Ollama sur CPU** : un modèle 7B est lent. Modèle testé : `qwen3-vl:4b-instruct`. Il gère la vision
  et l'appel d'outils, et sert donc à la fois de LLM et de VLM (`OLLAMA_LLM` et `OLLAMA_VLM` dans `.env`).

## Documents de démonstration

| Document | Fichier attendu dans `data/pdfs/` | Source |
|---|---|---|
| *Attention Is All You Need* (Vaswani et al.) | `attention is all you need.pdf` | versionné dans le dépôt |
| Manuel Pentair/Berkeley F00637 — pompe centrifuge sur châssis | `pentair_pompe_centrifuge_F00637.pdf` | [pentair.com](https://www.pentair.com/content/dam/extranet/web/nam/berkeley/manuals/f00637-frame-mounted-centrfugal-pump-iom.pdf) (droits réservés, non versionné) |
| Manuel de service Gardner Denver K75-100B — compresseur à vis | `gardner_denver_compresseur_K75-100B.pdf` | [Gardner Denver 13-28-612](https://azure-na-assets.contentstack.com/v3/assets/blt5f5f0b1112837787/bltc986436da36f52d3/68bed5d2a537956788864e8d/13-28-612-a-service-dv.pdf) (droits réservés, non versionné) |

```bash
curl -L -o data/pdfs/pentair_pompe_centrifuge_F00637.pdf \
  https://www.pentair.com/content/dam/extranet/web/nam/berkeley/manuals/f00637-frame-mounted-centrfugal-pump-iom.pdf
curl -L -o data/pdfs/gardner_denver_compresseur_K75-100B.pdf \
  https://azure-na-assets.contentstack.com/v3/assets/blt5f5f0b1112837787/bltc986436da36f52d3/68bed5d2a537956788864e8d/13-28-612-a-service-dv.pdf
```

Chaque document est décrit dans `config/documents.yaml` (titre, type d'équipement, version,
groupes autorisés). Ces métadonnées sont copiées dans chaque passage indexé.

## Droits d'accès

| Profil (`config/users.yaml`) | Groupes | Documents visibles |
|---|---|---|
| `tech_pompes` | `maint_pompes` | manuel de la pompe |
| `tech_compresseurs` | `maint_compresseurs` | manuel du compresseur |
| `responsable` | `maint_pompes`, `maint_compresseurs` | les deux manuels |
| `chercheur` | `recherche` | *Attention Is All You Need* |
| `admin` | `admin` | tous ; seul profil autorisé à indexer |

- Le filtre de groupes est appliqué dans la requête PGVector, avant la génération : un
  passage non autorisé n'atteint jamais le LLM.
- Refus par défaut : un document absent du catalogue n'est visible que par `admin`.
- V1 : le profil est choisi dans l'interface (paramètre `user` de l'API). L'authentification
  est prévue à l'étape 4.

## Démo

Vidéo de la Partie I (2 min) : [livrables/demo_partie1_MaintiDoc.mp4](livrables/demo_partie1_MaintiDoc.mp4).
Indexation d'un PDF, question sur un tableau, sur une figure, mode agent, question de suivi,
refus d'une demande d'action, question hors documents, droits d'accès.

## Étape 2 : recherche hybride et sorties structurées

**Recherche hybride** (`retrieval/hybrid.py`, activée par `USE_HYBRID=true`) :
1. trois recherches : BGE-M3 sur la question, BGE-M3 sur sa traduction anglaise, CLIP
   multilingue sur les images (`clip-ViT-B-32-multilingual-v1`, aligné sur le CLIP indexé :
   pas de réindexation) ;
2. fusion par rangs (RRF, k = 60), 30 candidats ;
3. reranker `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`, qui garde les 5 meilleurs.
   Si tous les scores sont sous `RERANK_MIN_SCORE`, l'assistant s'abstient sans appeler le LLM.

**Sorties structurées** (`schemas.py`, prompt `answer_v4`) : statut (`answered`,
`needs_clarification`, `not_found`, `refused`), réponse, citations, incertitudes, question de
clarification. Les passages sont numérotés `[S1]`, `[S2]`… dans le contexte. Le code ne garde
que les numéros réellement donnés au modèle (`rag/citations.py`).

```bash
python scripts/eval_retrieval.py      # Recall@5, MRR@10, nDCG@5 : V1 vs fusion vs reranker
```

**Photo de terrain** (`vision/`, prompt `visual_analysis_v1`) : le technicien joint une photo
dans le champ de question.
1. Contrôle rapide sans modèle (`vision/quality.py`) : photo floue, trop sombre ou trop petite
   -> MaintiDoc demande une autre photo (`needs_clarification`), sans recherche.
2. Le VLM (Qwen3-VL) décrit ce qu'il voit en JSON : équipement, organes, textes lisibles
   (plaque, cadran), anomalies visibles, requête de recherche. Équipement non identifiable ->
   demande de précision.
3. La recherche utilise la question + la requête du VLM, et CLIP compare la photo aux figures
   des manuels. La photo n'est pas une source : seuls les passages des manuels sont cités.

Photos de test : `python scripts/fetch_test_photos.py` (photos libres de Wikimedia Commons,
auteurs et licences dans `data/photos_test/SOURCES.md`, plus des versions floue, sombre et
recadrée). Elles ne sont pas versionnées.

**Reranker adapté** (L2.3 à L2.5, détails dans `livrables/L2.5_rapport_metriques.md`) :
jeu de 918 questions générées par le LLM à partir des passages, 757 gardées après
vérification (automatique + 29 exemples à la main), découpé par page. Fine-tuning du
reranker sur CPU (15 min) -> `models/reranker-maintidoc-v1`, suivi dans MLflow.
Sur le lot de test : Recall@5 0,765 -> 0,815 ; réponses qui citent le bon passage 57 % -> 68 %.
Pour l'utiliser : `RERANKER_MODEL=models/reranker-maintidoc-v1` dans `.env`.

## Étape 3 : workflow LangGraph et serveur MCP de maintenance

**Serveur MCP** (`maintenance/`, transport stdio) : une petite base SQLite de démonstration
(équipements P-101, P-102, C-201, interventions, tickets) exposée par 4 outils :
`list_equipment`, `get_equipment_history`, `get_open_tickets`, `create_ticket`.
Le serveur vérifie tout lui-même, à chaque appel :
- identité signée (HMAC, clé `MAINTIDOC_SECRET` dans `.env`) ;
- droits : un technicien ne voit que les équipements de ses groupes ;
- `create_ticket` exige un jeton d'approbation lié à l'utilisateur et au contenu exact du
  ticket : un ticket modifié après approbation est refusé ;
- un même ticket approuvé n'est créé qu'une fois (idempotence) ;
- chaque appel, accepté ou refusé, est écrit dans le journal `audit`.

**Workflow** (`graph/workflow.py`) : accès → analyse (photo, intention) → recherche →
historique MCP → réponse citée → brouillon de ticket → **approbation humaine** (pause du
graphe, `interrupt`) → création. Le technicien approuve, modifie (nouvelle validation
obligatoire) ou annule. L'état est sauvegardé (`data/graph_checkpoints.db`) : on peut
reprendre après un redémarrage. Limites fixées dans le code : 3 appels MCP, 6 appels au
modèle, 300 s. Les données MCP sont traitées comme des données, jamais comme des
instructions (une intervention piégée sur C-201 sert de test).

Dans l'interface : mode « Graphe + tickets », puis choisir l'équipement dans la barre latérale.

```bash
python scripts/demo_etape3.py         # démo complète (L3.6) ; --ask pour approuver soi-même
```

## Utilisation

```bash
# Indexer un PDF
python -m maintidoc.ingestion.run "data/pdfs/attention is all you need.pdf"
#   --no-captions : sans descriptions d'images (plus rapide)

# Interface
streamlit run src/maintidoc/app/streamlit_app.py

# API (optionnel) — chaque requête indique un profil : ?user=tech_pompes
uvicorn maintidoc.api.main:app --reload

# Tests unitaires (extraction, garde-fou, droits, MCP, workflow)
pytest

# Évaluation des questions de référence (rapport dans reports/)
python scripts/eval_questions.py --docs attention_is_all_you_need
python scripts/eval_questions.py --questions tests/questions_pompe.yaml \
    --docs pentair_pompe_centrifuge_F00637
python scripts/eval_questions.py --questions tests/questions_compresseur.yaml \
    --docs gardner_denver_compresseur_K75-100B

# Tests documentaires et d'accès (L1.6) ; --e2e ajoute des réponses complètes
python scripts/test_acces.py --e2e
```

Vérifier le contenu de la base :

```bash
docker exec -it maintidoc-db psql -U maintidoc -c \
  "SELECT metadata_->>'type' AS type, count(*) FROM data_maintidoc_text GROUP BY 1;"
```

## Structure

```
data/pdfs/            PDF à indexer
data/images/          images extraites (générées)
prompts/              prompts versionnés (réponse, agent, images, OCR, ticket…)
config/               catalogue documentaire et profils (droits d'accès)
livrables/            note de cadrage (L1.1), notes techniques (parties 1 et 2), métriques (L2.5)
docker/init.sql       extension pgvector
src/maintidoc/
  config.py           paramètres (.env)
  access.py           droits d'accès (catalogue, profils, validation des filtres)
  schemas.py          sorties structurées (Pydantic)
  ingestion/          parse_pdf · captions (VLM) · index (PGVector) · run
  retrieval/          stores · clip_encoder · search · hybrid (RRF + reranker)
  rag/                pipeline (RAG simple) · citations (vérification)
  agent/              outils + agent LangChain
  graph/              workflow LangGraph (approbation humaine, budgets)
  maintenance/        serveur et client MCP, base de maintenance, jetons signés
  vision/             photo de terrain : contrôle de qualité · analyse par le VLM
  api/main.py         FastAPI
  app/                interface Streamlit (+ avatars SVG animés)
  safety/guard.py     garde-fou : refus des demandes d'action sur un équipement
  llm.py              accès au LLM local (Ollama)
scripts/              évaluations, tests d'accès, photos de test, démo de l'étape 3
reports/              rapports d'évaluation et de tests d'accès
tests/                tests + questions de référence
```

## Contenus extraits

| Contenu du PDF | Méthode | Type indexé |
|---|---|---|
| Texte | PyMuPDFReader (LlamaIndex), découpage en passages | `text` |
| Tableaux « style LaTeX » (filets horizontaux) | ancrage sur la légende « Table N: » | `table` |
| Tableaux à bordures | `find_tables()` de PyMuPDF + titre lu juste au-dessus (ex. « Fault: … ») | `table` |
| Images bitmap | extraction + description VLM + vecteur CLIP | `image_description` |
| Figures vectorielles (« FIGURE N », « Figure 2-7 ») | rendu de la zone de dessin + description VLM + CLIP | `image_description` |
| Pages scannées | OCR Tesseract (sinon transcription VLM) | `text` (`ocr: true`) |

Les descriptions d'images sont mises en cache (`data/images/<document>/captions.json`).
Une réindexation ne rappelle donc pas le VLM.

## Tables PGVector

| Table | Dimension | Contenu |
|---|---|---|
| `data_maintidoc_text` | 1024 (BGE-M3) | passages `text`, tableaux `table`, descriptions `image_description` |
| `data_maintidoc_images` | 512 (CLIP) | vecteurs CLIP des images |

Métadonnées : `doc_name` (identifiant du document), `source`, `page`, `type`, `element_id`,
`title`, `equipment_type`, `version`, `access_groups` (+ `image_path`, `caption` pour les images).
