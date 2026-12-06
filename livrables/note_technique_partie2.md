# MaintiDoc, Étape 2 : note technique

IA multimodale, recherche hybride et reranker adapté.

## 1. Ce qui change par rapport à la V1

- Le technicien peut **joindre une photo** à sa question.
- La recherche combine **plusieurs recherches** puis un **reranker**.
- Le reranker est **adapté à nos manuels** (fine-tuning).
- Les réponses sont **structurées** (JSON validé) et les citations **vérifiées par le code**.
- Si rien de pertinent n'est trouvé, l'assistant **s'abstient** sans appeler le LLM.

Les détails du jeu de données et des métriques sont dans `L2.5_rapport_metriques.md`.

## 2. Sorties structurées

**Format.** Le LLM répond en JSON (schéma Pydantic, `method="json_schema"` d'Ollama) :
- `status` : `answered`, `needs_clarification`, `not_found` ou `refused` ;
- `answer`, `citations`, `uncertainties`, `clarification_question`.

**Citations courtes.**
- Dans le contexte, les passages sont numérotés `[S1]`, `[S2]`…
- Le LLM cite ces numéros. C'est plus court à écrire qu'une référence complète.
- Le code garde seulement les numéros qui existent, puis les remplace par
  `[fichier.pdf | p.N | élément]`.
- Si la réponse est « answered » sans aucune citation valide, elle passe en `not_found`.

**Résultat.** Une réponse en RAG simple prend 23 à 53 s, contre 1 à 2,5 min en V1.
La raison : le modèle écrit moins (plus de références complètes répétées).

**Bug corrigé.** Le modèle écrivait parfois « 28.4 [S1] » dans la liste des citations.
La validation échouait et on retombait en texte libre. On extrait maintenant les numéros
avec une expression régulière.

## 3. Recherche hybride

**Trois listes de candidats :**
1. BGE-M3 sur la question en français ;
2. BGE-M3 sur sa traduction anglaise (les manuels sont en anglais) ;
3. CLIP sur les images.

**CLIP en français.** En V1, CLIP recevait seulement l'anglais. Nous utilisons maintenant
`clip-ViT-B-32-multilingual-v1` pour le texte. Il est aligné sur le CLIP déjà utilisé pour
les images : pas besoin de réindexer.

**Fusion RRF.** Chaque liste « vote » selon le rang : score = somme de 1 / (60 + rang).
On utilise les rangs, car les scores de BGE-M3 et de CLIP ne sont pas comparables.

**Reranker.** `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` (multilingue). Il relit la
question avec chaque candidat et garde les 5 meilleurs sur 30.

**Abstention.** Si le meilleur score du reranker est sous −5, l'assistant répond
« absent des documents » sans appeler le LLM. Exemple : « prix d'une pizza » → 21 s au
lieu d'une réponse inventée. Le seuil vient de nos mesures : un bon passage a un score
autour de +2,5, une question hors sujet entre −6 et −7.

**Sur nos 21 questions de référence :**

| Configuration | Recall@5 | MRR@10 | nDCG@5 |
|---|---|---|---|
| BGE-M3 seul (V1) | 1,000 | 0,940 | 0,860 |
| Fusion, sans reranker | 0,952 | 0,766 | 0,748 |
| Fusion + reranker | 1,000 | 0,962 | 0,878 |

La fusion seule fait moins bien que la V1 : la liste CLIP ajoute du bruit. Le reranker
corrige ce bruit et fait un peu mieux que la V1.

## 4. Photos de terrain

**Étapes :**
1. **Contrôle rapide, sans modèle** (`vision/quality.py`) :
   - netteté = variance du laplacien ;
   - luminosité = moyenne des niveaux de gris ;
   - taille minimale 200 px.
   Photo floue, sombre ou trop petite → on demande une autre photo, sans recherche.
2. **Lecture par le VLM** (Qwen3-VL, prompt `visual_analysis_v1`), en JSON : équipement,
   organes visibles, textes lisibles (plaque, cadran), anomalies, requête de recherche.
   Équipement « inconnu » → demande de précision.
3. **Recherche** avec la question + la requête du VLM. CLIP compare aussi la photo aux
   figures du manuel (image → image).
4. **La photo n'est pas une source.** Seuls les passages des manuels sont cités.

**Photos utilisées.** Nous n'avons pas de photos de terrain. Nous avons pris 4 photos sous
licence libre sur Wikimedia Commons (pompe, pompe avec moteur, schéma de compresseur,
manomètres), plus 3 versions dégradées (floue, sombre, recadrée). Auteurs et licences :
`data/photos_test/SOURCES.md` (créé par `scripts/fetch_test_photos.py`).

**Seuils.** Mesurés sur ces photos : netteté 900 à 9 600 pour les photos nettes, 2,7 pour
la photo floue → seuil à 60. Luminosité 88 à 230, contre 10 pour la photo sombre → seuil
à 35. Une photo sombre a peu de contraste : dans ce cas, on ne teste pas la netteté.

**Résultats :**

| Photo | Résultat |
|---|---|
| Floue, sombre, recadrée | refusées en 0 s, nouvelle photo demandée |
| Pompe + « elle vibre beaucoup » | pompe reconnue, réponse citée (alignement, p.20 et p.26) |
| Schéma du compresseur | lit « 150 PSI WP » et « 200 SCFM » |
| Manomètres | lit « Wika », « bar », voit de la rouille sur un raccord |

**Un problème de lenteur.** Une question avec photo prenait 160 s. Dans les journaux
d'Ollama : « reloading model, runner options changed ». L'appel au VLM n'indiquait pas la
taille du contexte (4 096 par défaut), le LLM utilisait 8 192 : Ollama rechargeait le même
modèle à chaque changement. Avec la même valeur partout : 63 s. Nous réduisons aussi la
photo à 768 px avant le VLM.

## 5. Jeu de données et reranker adapté

Résumé (détails dans `L2.5_rapport_metriques.md`) :
- 918 questions écrites par le LLM à partir des passages, 4 par passage ;
- négatifs difficiles trouvés par BGE-M3, découpage par page ;
- vérification automatique + 29 exemples vérifiés à la main → 757 exemples gardés ;
- fine-tuning du reranker : 15 min sur CPU, suivi dans MLflow.

**Sur le lot de test (questions jamais vues) :**

| | Reranker d'origine | Reranker adapté |
|---|---|---|
| Recall@5 | 0,765 | 0,815 |
| MRR@10 | 0,640 | 0,668 |
| Réponses qui citent le bon passage | 57 % | 68 % |

Le reranker adapté est activé dans l'application.

## 6. Paramètres

| Paramètre | Valeur |
|---|---|
| Candidats par liste | 30 (BGE-M3), 7 (CLIP) ; 30 gardés après fusion |
| Constante RRF | 60 |
| Passages gardés après reranker | 5 |
| Seuil d'abstention | score reranker < −5 |
| Photo envoyée au VLM | 768 px max., 400 tokens de réponse |
| Seuils photo | netteté ≥ 60, luminosité 35 à 245, côté ≥ 200 px |
| Fine-tuning | 1 époque, lot 16, taux 2e-5, 384 tokens |
| Contexte Ollama | 8 192 tokens pour tous les appels (LLM et VLM) |

## 7. Difficultés rencontrées

**Générer les questions.**
- Le modèle recopiait l'exemple du prompt (« La pompe chauffe, que vérifier ? ») pour tous
  les documents, même pour l'article *Attention*. Nous avons enlevé l'exemple.
- Il renvoyait une liste vide pour de bons passages, parce que le prompt autorisait une
  liste vide « si le passage est inutile ». Règle plus stricte.

**Vérifier avec un modèle 4B.**
- Avec deux passages à la fois, sa réponse changeait selon leur ordre. Nous passons un
  passage à la fois.
- Un exemple dans le prompt (« moteur » au lieu de « pompe ») lui faisait rejeter toutes
  les questions avec le mot « moteur ».
- Même corrigé, il reste trop indulgent : 72 % d'accord avec nous sur le tri.

**Citations.** Le modèle déforme parfois le nom du fichier (« garden » pour « gardner »).
Toutes les citations étaient alors rejetées. Le code accepte maintenant un nom très proche
si la page et l'élément ont bien été récupérés.

**Machine.**
- Le Mac s'est mis en veille la nuit (capot fermé) : la vérification s'est arrêtée.
- Docker Desktop a utilisé 600 % du processeur sans raison : redémarrage nécessaire.
- La base s'est arrêtée après un redémarrage de Docker. Nous avons ajouté
  `restart: unless-stopped`.

## 8. Limites

- **Agent avec photo : 7 à 8 min.** L'agent appelle ses trois outils. Le RAG simple
  répond en environ 1 min. Le graphe LangGraph de l'étape 3 doit limiter les appels.
- **Questions ambiguës.** « Quelle tension ? » (électrique ou courroie) n'est pas toujours
  détectée comme ambiguë.
- **Photos.** Pas de vraies photos de terrain. Une des images du compresseur est un schéma,
  pas une photo.
- **Petits effectifs.** 81 questions de test pour la recherche, 40 pour les réponses.
- **Questions générées par un LLM.** Plus proches des passages que de vraies questions de
  techniciens.
- **CPU seulement.** 1 min par réponse en moyenne ; quelques secondes avec un GPU.
