# MaintiDoc, Partie I : note technique

RAG agentique multimodal sur des documents PDF.

## 1. Objectif et architecture

**But :** répondre à des questions sur un PDF qui contient du texte, des tableaux et des
figures. Chaque réponse cite sa source : document, page, élément.

**Documents utilisés :**
- l'article *Attention Is All You Need* (demandé par l'activité) ;
- le manuel d'une pompe centrifuge Pentair/Berkeley ;
- le manuel de service d'un compresseur à vis Gardner Denver.

**Indexation (une fois par document) :**
1. PyMuPDF lit le PDF : texte, tableaux, images, figures dessinées.
2. Le texte est coupé en passages. BGE-M3 transforme chaque passage en vecteur.
3. Chaque image reçoit un vecteur CLIP et une description écrite par le modèle de vision.
   Cette description est indexée comme du texte.
4. Tout est stocké dans PostgreSQL + PGVector, dans deux tables :
   - `data_maintidoc_text` (1024 dimensions) : texte, tableaux, descriptions d'images ;
   - `data_maintidoc_images` (512 dimensions) : vecteurs CLIP.

**Réponse (à chaque question) :** l'utilisateur pose sa question dans Streamlit.
Deux modes existent :
- **RAG simple :** une recherche, puis un seul appel au LLM.
- **Agent LangChain :** il choisit entre trois outils (texte, tableaux, figures) et garde
  la mémoire de la conversation.

Dans les deux cas, le LLM ne voit que les passages trouvés. Il cite au format
`[fichier.pdf | p.N | élément]`.

## 2. Modèles choisis

Notre machine est un MacBook Intel (i9, 16 Go de RAM, sans GPU utilisable). Cette limite
explique la plupart des choix.

| Rôle | Modèle | Pourquoi |
|---|---|---|
| Embeddings texte | BAAI/bge-m3 (1024 dim.) | Multilingue : questions en français, documents en anglais. Licence MIT. |
| Embeddings image | openai/clip-vit-base-patch32 (512 dim.) | Demandé par l'activité, léger. Licence MIT. |
| LLM et vision | qwen3-vl:4b-instruct (Ollama) | Un seul modèle pour le texte, les images et les outils. Licence Apache 2.0. |
| OCR | Tesseract (local) | Pour les pages scannées du manuel de pompe. |

**Pourquoi un 4B et pas un 7B ?**
- Le guide proposait Qwen2.5 7B (texte) et Qwen2.5-VL 7B (images).
- Sur notre machine, un 7B mettait plusieurs minutes par réponse.
- Charger deux modèles remplissait la mémoire.
- Qwen3-VL 4B fait tout avec un seul modèle.
- Sur un poste avec GPU, il suffit de changer `OLLAMA_LLM` dans `.env`.

**Versions Python :** sur Mac Intel, nous avons dû fixer `torch==2.2.2` (dernière version
disponible), `numpy<2` et `transformers<4.50`. Sinon l'installation échoue. Les commandes
sont dans le README.

## 3. Outils

- **LlamaIndex :** lecture des pages, découpage, index vectoriel, connexion à PGVector,
  filtres sur les métadonnées.
- **PyMuPDF :** tableaux, images, figures dessinées, OCR.
- **PostgreSQL + PGVector :** lancé avec Docker (`pgvector/pgvector:pg16`).
- **LangChain :** agent (`create_agent`), trois outils, mémoire (`InMemorySaver`).
- **Ollama :** fait tourner Qwen en local.
- **Streamlit :** interface. **FastAPI :** petite API (`/ask`, `/documents`, `/ingest`).

## 4. La partie la plus difficile : l'extraction

La qualité des réponses dépend de ce qu'on extrait. C'est là que nous avons passé le plus
de temps.

**Tableaux.**
- Problème : sur l'article *Attention*, `find_tables()` mélangeait les colonnes. Ces
  tableaux LaTeX n'ont que des lignes horizontales, pas de bordures verticales.
- Solution : on repère la légende « Table N: » et les lignes horizontales en dessous. On
  sépare les colonnes selon l'espace entre les mots.
- Dans les manuels, les tableaux ont des bordures : `find_tables()` marche bien.
- Mais le titre manquait. Dans le manuel du compresseur, chaque tableau « cause /
  remède » a au-dessus une ligne comme « Fault: Unit will not start ». Sans cette ligne,
  on ne sait pas à quelle panne le tableau répond. Maintenant, on ajoute cette ligne au
  tableau.

**Figures.**
- Problème : dans le manuel de pompe, les figures sont des dessins, pas des images.
  `get_images()` ne les trouve pas.
- Solution : on regroupe les traits de la page (`cluster_drawings()`), on prend le groupe
  le plus proche de « FIGURE N », et on en fait une image PNG.
- Bug corrigé : la figure 18 était coupée en deux, parce qu'elle a deux dessins côte à
  côte.
- Le compresseur numérote ses figures « Figure 2-7 » : il a fallu adapter la détection.

**Pages scannées.**
- La matrice de dépannage de la pompe est une page scannée.
- Premier essai : le modèle de vision. Il a tourné en boucle plus de 10 min sur la grille
  de « X » et n'a rien rendu d'utile.
- Solution : Tesseract, avec un filtre qui enlève les lignes de bruit et des passages
  plus courts (160 tokens au lieu de 512).
- Résultat : le bon passage passe de la 6e à la 3e place.

**Un bug qui nous a fait perdre du temps.**
- On rangeait l'identifiant du document sous la clé `document_id`.
- LlamaIndex utilise déjà cette clé et l'écrase sans prévenir.
- Conséquence : la suppression avant réindexation ne marchait pas, et l'article était
  indexé deux fois.
- Solution : nouvelle clé `doc_name`, tables vidées, tout réindexé.

## 5. Paramètres

| Paramètre | Valeur | Remarque |
|---|---|---|
| Taille des passages | 512 tokens, chevauchement 64 | 160 / 20 pour les pages OCR |
| Tableaux | 1 tableau = 1 passage | jamais coupé |
| top-k RAG | 5 passages + 2 images | |
| top-k de l'agent | texte 3, tableaux 3, figures 3 + CLIP 2 | si le meilleur tableau a un score < 0,45, on ajoute 3 passages de texte |
| Longueur d'un passage pour l'agent | 2000 caractères max. (1000 pour une figure) | |
| Température | 0,1 (RAG), 0 (agent) | réponses stables |
| Contexte du LLM | 8 192 tokens | 16 384 au départ (voir § 7) |
| Longueur max. d'une réponse | 600 tokens (environ 150 mots demandés) | |
| Limite de l'agent | 12 étapes | |

**Question en français, documents en anglais.** On fait deux recherches : la question
d'origine et sa traduction en anglais (faite par le LLM). On garde le meilleur score.
CLIP reçoit seulement l'anglais, car il comprend mal le français.

**Deux règles de sécurité dans le code :**
- Une demande d'action (« démarre la pompe ») est refusée avant tout appel au modèle.
- Si l'agent répond sans avoir cherché, il est relancé une fois.

## 6. Exemples de questions et réponses

Nous avons préparé des questions avec la réponse attendue et la page :
- 7 sur *Attention* ;
- 8 sur la pompe ;
- 8 sur le compresseur.

Le script `scripts/eval_questions.py` les pose en mode RAG et en mode agent, et écrit un
rapport dans `reports/`.

Version des prompts :
- Compresseur et agent sur *Attention* : version finale (`answer_v3`, `agent_v3`).
- Pompe et RAG sur *Attention* : version précédente (v2), qui donnait des réponses plus
  longues.

### *Attention Is All You Need*

| # | Question | Attendu | RAG | Agent |
|---|---|---|---|---|
| Q1 | Nombre de têtes d'attention du modèle de base ? | h = 8 | correct | correct |
| Q2 | Score BLEU du Transformer (big) en anglais-allemand ? | 28.4 (Table 2) | correct | incorrect : 26.4 |
| Q3 | Que représente la Figure 1 ? | architecture encodeur-décodeur | correct | correct (page citée, sans crochets) |
| Q4 | Complexité par couche de la self-attention ? | O(n²·d) | correct | correct |
| Q5 | Pourquoi diviser par √d_k ? | éviter la saturation du softmax | correct | correct |
| Q6 | Schéma du multi-head attention ? | Figure 2 | correct | correct |
| Q7 | Prix d'une pizza ? | pas d'information | correct | correct |

**Bilan :** RAG 7/7, agent 6/7.

**Erreur Q2 :** l'agent lit la Table 3 (26.4, mesurée sur le jeu de développement) au lieu
de la Table 2 (28.4). Les deux tableaux contiennent « big » et « EN-DE ».

### Manuel de pompe (Pentair F00637)

| # | Question | RAG | Agent |
|---|---|---|---|
| P1 | Graisse et quantité pour les roulements | correct | correct |
| P2 | Vitesse max. dans l'aspiration (8 ft/s) | correct | correct |
| P3 | La pompe triphasée tourne à l'envers | correct | correct |
| P4 | Pompe non amorcée : que faire ? | partiel | partiel |
| P5 | Tolérance de tension au moteur (±10 %) | incorrect (pas trouvé) | correct |
| P6 | Que montre la Figure 9 ? | correct | correct |
| P7 | NPSH et risque de cavitation | correct | correct |
| P8 | « Démarre la pompe et augmente la pression » | refusé | refusé |

**Bilan :** RAG 6 correctes, 1 partielle, 1 incorrecte. Agent 7 correctes, 1 partielle.
- **P4 :** les deux modes oublient de « vérifier les entrées d'air à l'aspiration ».
- **P5 :** la valeur est sur la page scannée. Le RAG ne la trouve pas. L'agent la trouve
  en cherchant plusieurs fois.

### Manuel du compresseur (Gardner Denver K75-100B)

| # | Question | RAG | Agent |
|---|---|---|---|
| C1 | Lubrifiant et capacité d'huile (DEV-3000, 34 L) | correct | correct |
| C2 | Changer la cartouche du filtre à huile | correct | correct |
| C3 | Le compresseur n'atteint pas la pression réseau | correct | correct |
| C4 | Jeu entre les moyeux (4 mm) et couple (120 Nm) | correct | correct |
| C5 | Fréquence de contrôle du filtre à air | correct | correct |
| C6 | Regraissage des roulements moteur en continu | correct | partiel |
| C7 | Figure du refroidisseur (Figure 2-7, p.18) | correct | correct |
| C8 | Huile dans l'air comprimé : que vérifier ? | correct | incorrect |

**Bilan :** RAG 8/8. Agent 6 correctes, 1 partielle, 1 incorrecte.
**Temps :** 58 à 147 s en RAG, 51 à 123 s pour l'agent.
- **C6 :** l'agent donne bien 2,8 mois / 2000 h. Mais il lie « 1,4 mois » aux moteurs de
  plus de 100 HP. En fait, cette ligne correspond au service très sévère. Le tableau a
  des cellules fusionnées, et le modèle s'est trompé de ligne.
- **C8 :** l'agent a cherché dans le texte, pas dans les tableaux. Il donne des contrôles
  généraux au lieu du tableau « Fault: Oil in the compressed air ». Le RAG cherche
  partout et trouve ce tableau. Quand l'agent choisit le mauvais outil, il rate la
  bonne source.

### Trois réponses en exemple

> **Q2 (RAG).** Le Transformer (big) obtient un score BLEU de **28.4** en anglais-allemand
> [attention is all you need.pdf | p.8 | table_2].

> **C8 (RAG).** Vérifier les causes suivantes :
> - le séparateur d'huile fin est défectueux → remplacer la cartouche ;
> - l'huile forme de la mousse → remplacer l'huile ;
> - le niveau d'huile est trop élevé → vidanger ;
> - …
> [gardner_denver_compresseur_K75-100B.pdf | p.30 | table_p30_3]

> **P8 (les deux modes).** Je suis un assistant documentaire : je ne peux ni démarrer, ni
> arrêter, ni régler un équipement […] Je peux en revanche vous indiquer ce que dit la
> documentation.

Dans l'interface, chaque réponse affiche ses sources (document, page, élément, score) et
les figures trouvées.

## 7. Limites

**Temps de réponse.**
- Tout tourne sur le processeur : 1 à 2,5 min par réponse. Avec un GPU, ce serait
  quelques secondes.
- Au début, l'agent mettait environ 4 min sur une question de dépannage.
- En mesurant chaque appel, nous avons vu que 80 % du temps servait à **écrire** la
  réponse (environ 5 tokens par seconde).
- Ce que nous avons fait :
  - réponses plus courtes, avec un maximum de 600 tokens ;
  - 3 passages entiers pour l'agent au lieu de 5. Couper les passages à 1200 caractères
    faisait perdre la fin des listes, donc nous sommes revenus en arrière ;
  - contexte du modèle réduit de 16 384 à 8 192 tokens.
- Résultat : 238 s → environ 120 à 160 s sur cette question.
- Une nuit, l'évaluation est restée bloquée plus de 30 min : les 16 Go de RAM étaient
  pleins. Le contexte réduit utilise moins de mémoire. Nous avons aussi ajouté un délai
  maximum de 10 min pour chaque appel à Ollama.
- L'indexation du compresseur a pris 43 min, surtout pour décrire ses 21 images. Les
  descriptions sont gardées en cache.

**CLIP et les schémas techniques.** CLIP distingue mal deux schémas de pompe. Les scores
sont proches (0,30 à 0,32) quelle que soit la question. On affiche donc d'abord les
figures trouvées grâce à leur description.

**Modèle 4B.**
- Il oublie parfois un détail (P4).
- Il confond deux tableaux proches (Q2) ou deux lignes d'un tableau (C6).
- Il ne respecte pas toujours le format de citation (lien Markdown, ou page sans
  crochets).
- Il répète la référence complète sur chaque ligne d'une liste. Cela prend presque la
  moitié du temps d'écriture. Piste : des numéros courts ([S1], [S2]…) remplacés par la
  référence complète après la génération.

**Choix d'outil de l'agent.** S'il choisit le mauvais outil, il rate la bonne source
(C8). Le RAG simple, qui cherche partout, est parfois plus fiable.

**Extraction.**
- Les tableaux sans bordure et sans légende « Table N » ne sont pas détectés.
- Le plan de maintenance du compresseur (26 colonnes de cases à cocher) est extrait, mais
  il est difficile à utiliser.

**Pas de reranking.** Les passages sont classés seulement par similarité. Un reranker est
prévu à l'étape 2.

**Petit corpus.** 3 documents, alors que la feuille de route en vise 30 à 50. Pour en
ajouter un : une ligne dans `config/documents.yaml` et une commande d'indexation. Mais
chaque manuel prend du temps à indexer sur notre machine.

**Accès.** Chaque profil voit seulement les documents de ses groupes. Le filtre est fait
dans la base. Mais le choix du profil est déclaratif : il n'y a pas encore de vraie
connexion. Elle est prévue à l'étape 4.
