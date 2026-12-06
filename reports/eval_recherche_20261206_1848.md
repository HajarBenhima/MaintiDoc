# Évaluation de la recherche — 2026-12-06 18:48

Jeu : data/reranker/test.jsonl — 81 questions.

| Configuration | Recall@5 | MRR@10 | nDCG@5 | Temps / question |
|---|---|---|---|---|
| A. BGE-M3 seul (V1) | 0.716 | 0.588 | 0.611 | 2.7 s |
| B. Fusion RRF, sans reranker | 0.728 | 0.521 | 0.566 | 0.4 s |
| C. Fusion RRF + reranker d'origine | 0.765 | 0.640 | 0.661 | 3.8 s |
| D. Fusion RRF + reranker adapté (reranker-maintidoc-v1) | 0.815 | 0.668 | 0.698 | 3.5 s |

## Rang du premier passage pertinent

| Config | Id | Question | Rang |
|---|---|---|---|
| A. | atte-chunk_8_15-0 | Quelle est la valeur de l'hyperparamètre epsilon pour le lab | 1 |
| A. | atte-chunk_8_15-1 | Pourquoi le label smoothing améliore-t-il les scores BLEU mê | 1 |
| A. | atte-chunk_8_15-2 | Combien de fois plus de FLOPs le Transformer big utilise-t-i | 5 |
| A. | atte-chunk_8_16-0 | Quel est le score BLEU obtenu par le modèle Transformateur ( | 1 |
| A. | atte-chunk_8_16-1 | Le modèle transformateur grand a-t-il été entraîné avec un t | 1 |
| A. | atte-chunk_8_16-2 | Combien de jours et de GPUs ont été utilisés pour entraîner  | 1 |
| A. | atte-chunk_8_17-0 | Quelle est la longueur maximale de sortie définie pendant l' | 1 |
| A. | atte-chunk_8_17-1 | Comment est estimée la quantité d’opérations en flottant poi | 1 |
| A. | atte-table_2-0 | Quel est le score BLEU du modèle Transformer (base) sur la t | 1 |
| A. | atte-table_2-1 | Le modèle GNMT + RL a-t-il un coût de calcul supérieur à cel | 1 |
| A. | gard-chunk_12_29-0 | Quelle mesure de sécurité est obligatoire avant d’effectuer  | 2 |
| A. | gard-chunk_12_29-1 | Pourquoi faut-il éviter que l'huile ne s'échappe au sol lors | 2 |
| A. | gard-chunk_12_29-2 | Quel facteur peut forcer à réduire les intervalles entre deu | — |
| A. | gard-chunk_12_30-0 | Quelle est la raison principale de vider complètement l'anci | 1 |
| A. | gard-chunk_12_30-1 | Pourquoi ne doit-on pas mélanger des huiles lubrifiantes dif | 1 |
| A. | gard-figure_12_5-0 | Quels sont les composants principaux identifiés dans le sché | 1 |
| A. | gard-table_p12_0-0 | Quel est le risque principal lorsqu’on travaille sur un comp | 4 |
| A. | gard-table_p12_0-1 | Quelle étape doit être effectuée avant tout entretien sur l’ | — |
| A. | gard-table_p12_0-2 | Pourquoi faut-il débrancher la source électrique du démarrag | — |
| A. | gard-table_p12_0-3 | Que signifie « Lockout and tagout » dans ce contexte techniq | — |
| A. | gard-table_p12_1-0 | Quel risque est mentionné dans la section 'CAUTION' concerna | 9 |
| A. | gard-table_p12_1-1 | Pourquoi faut-il éviter d’écouler de l’huile lors de l’utili | 3 |
| A. | gard-table_p12_1-2 | Que doit-on faire immédiatement si de l’huile est versée sur | 7 |
| A. | gard-table_p12_1-3 | Les composants exposés à l’air chaud doivent être nettoyés a | — |
| A. | gard-chunk_13_31-0 | Quelle est la capacité du système en huile pour le compresse | 2 |
| A. | gard-chunk_13_31-1 | Pourquoi faut-il éviter de mélanger différents types d’huile | 7 |
| A. | gard-chunk_13_31-2 | À quel intervalle de temps recommandé doit-on changer l'huil | 1 |
| A. | gard-chunk_13_32-0 | À quel intervalle de temps recommande-t-on envoyer un échant | 1 |
| A. | gard-chunk_13_32-1 | Quelle est la procédure à suivre pour changer l’huile lorsqu | 1 |
| A. | gard-chunk_13_32-2 | Pourquoi faut-il attendre que le moteur atteigne une tempéra | 2 |
| A. | gard-chunk_13_32-3 | Combien de heures doit-on faire tourner la machine après avo | 2 |
| A. | gard-chunk_13_33-0 | À quel intervalle doit-on changer l'huile et les filtres apr | 1 |
| A. | gard-chunk_13_33-1 | Quelle intervention est nécessaire lors du changement d’huil | 1 |
| A. | gard-chunk_13_33-2 | Pourquoi faut-il remplacer complètement l’huile après chaque | 2 |
| A. | gard-figure_13_0-0 | Quels facteurs influencent la fréquence recommandée du chang | 1 |
| A. | gard-figure_13_0-1 | À quel type de condition opérationnelle le tableau donne-t-i | 1 |
| A. | gard-figure_13_0-3 | Le tableau utilise quels unités pour indiquer les valeurs de | 1 |
| A. | gard-table_p13_0-0 | Quelle est la capacité du système d'huile pour le compresseu | 1 |
| A. | gard-table_p13_0-1 | À quelle fréquence doit-on changer l’huile dans ce compresse | 4 |
| A. | gard-table_p13_0-3 | Combien de litres représente la capacité du réservoir d'huil | 4 |
| A. | gard-chunk_16_39-0 | Quelle est la conséquence si l'air ou l'huile sous pression  | 8 |
| A. | gard-chunk_16_39-1 | Quel équipement doit être débranché et verrouillé avant de r | 1 |
| A. | gard-chunk_16_39-2 | Pourquoi ne faut-il pas verser d’huile lors du service du co | — |
| A. | gard-chunk_16_39-3 | À quel moment indique-t-on que le séparateur à huile fin doi | 1 |
| A. | gard-figure_16_3-1 | Le séparateur à huile fin est-il utilisé dans un environneme | 2 |
| A. | gard-table_p16_0-0 | Quelles sont les conséquences d’un air et d’huile sous press | 3 |
| A. | gard-table_p16_0-1 | Comment doit-on procéder avant de travailler sur ce compress | — |
| A. | gard-table_p16_0-2 | Que faut-il faire immédiatement si l’on souhaite effectuer d | — |
| A. | gard-table_p16_0-3 | Pourquoi est-ce crucial de débrancher la source électrique a | — |
| A. | gard-table_p16_1-0 | Quel risque est mentionné dans la section 'CAUTION' concerna | — |
| A. | gard-table_p16_1-1 | Pourquoi faut-il éviter de verser de l’huile lors de l’utili | — |
| A. | gard-table_p16_1-2 | Que doit-on faire immédiatement si de l’huile est répandue s | — |
| A. | gard-table_p16_1-3 | Lequel des éléments suivants doit être déchargé avec précaut | — |
| A. | gard-chunk_27_57-0 | Quels sont les deux niveaux de tension standards pour le com | 2 |
| A. | gard-chunk_27_57-1 | Que se passe-t-il si la tension d’alimentation dépasse la pl | 1 |
| A. | gard-chunk_27_57-2 | Pourquoi un récepteur de surcharge peut-être déclenché lorsq | 2 |
| A. | gard-chunk_27_57-3 | Un contacteur qui « claque » ou un contrôleur électronique q | 5 |
| A. | pent-chunk_21_31-0 | Quelle pièce doit-on dévisser pour exposer les joints de rem | 3 |
| A. | pent-chunk_21_31-1 | Comment retirer les anneau de remplissage lors du changement | 1 |
| A. | pent-chunk_21_31-3 | Pourquoi ne pas sur-torsionner les boulons lors de l'install | 6 |
| A. | pent-figure_17-1 | Comment doit-on positionner les joints lors de leur installa | — |
| A. | pent-figure_17-2 | Pourquoi est-il nécessaire de découper le cadre lors du retr | — |
| A. | pent-chunk_25_38-0 | Quels composants mécaniques sont recommandés comme pièces de | 1 |
| A. | pent-chunk_25_38-1 | Pourquoi est-il important de maintenir un système pompier en | 1 |
| A. | pent-chunk_25_38-2 | Que doit-on faire avant de stocker la pompe pendant des mois | 2 |
| A. | pent-chunk_25_39-0 | Quelle mesure doit-on prendre pour éviter l'oxydation des mé | 1 |
| A. | pent-chunk_25_39-1 | Comment vérifier les fuites après le nettoyage des tuyaux d’ | 9 |
| A. | pent-chunk_25_39-2 | Quel est le nom du composant à lubrifier avant la mise en se | 10 |
| A. | pent-chunk_27_43-0 | Quel est le numéro de référence principal à fournir lors de  | 1 |
| A. | pent-chunk_27_43-1 | Où se trouve généralement l'étiquette portant les informatio | 1 |
| A. | pent-chunk_27_43-2 | Pourquoi faut-il noter les données du nombré sur un document | 1 |
| A. | pent-chunk_32_46-0 | Quel est le délai de garantie pour les pompes centripètes ut | 1 |
| A. | pent-chunk_32_46-1 | Pour quelles pièces la garantie s'applique-t-elle à l’instal | 1 |
| A. | pent-chunk_32_47-0 | Quelles sont les causes de rejet d'une demande de garantie s | 1 |
| A. | pent-chunk_32_47-1 | Que se passe-t-il si l'on utilise un moteur triphasé avec un | 9 |
| A. | pent-chunk_32_47-2 | Pourquoi la garantie est-elle annulée lorsqu'un immergeur es | 1 |
| A. | pent-chunk_32_48-1 | Pourquoi ne peut-on pas demander un service après l'expirati | 1 |
| A. | pent-chunk_32_48-2 | Le vendeur Berkeley est-il responsable des dommages indirect | 1 |
| A. | pent-chunk_32_49-0 | Quelle est la date de début de cette garantie ? | 1 |
| A. | pent-chunk_32_49-2 | Quel numéro de téléphone peut-on appeler pour obtenir des in | 1 |
| A. | pent-chunk_32_49-3 | À quel site web peut-on accéder pour plus d'informations con | 2 |
| B. | atte-chunk_8_15-0 | Quelle est la valeur de l'hyperparamètre epsilon pour le lab | 3 |
| B. | atte-chunk_8_15-1 | Pourquoi le label smoothing améliore-t-il les scores BLEU mê | 2 |
| B. | atte-chunk_8_15-2 | Combien de fois plus de FLOPs le Transformer big utilise-t-i | 6 |
| B. | atte-chunk_8_16-0 | Quel est le score BLEU obtenu par le modèle Transformateur ( | 2 |
| B. | atte-chunk_8_16-1 | Le modèle transformateur grand a-t-il été entraîné avec un t | 2 |
| B. | atte-chunk_8_16-2 | Combien de jours et de GPUs ont été utilisés pour entraîner  | 2 |
| B. | atte-chunk_8_17-0 | Quelle est la longueur maximale de sortie définie pendant l' | 1 |
| B. | atte-chunk_8_17-1 | Comment est estimée la quantité d’opérations en flottant poi | 1 |
| B. | atte-table_2-0 | Quel est le score BLEU du modèle Transformer (base) sur la t | 2 |
| B. | atte-table_2-1 | Le modèle GNMT + RL a-t-il un coût de calcul supérieur à cel | 1 |
| B. | gard-chunk_12_29-0 | Quelle mesure de sécurité est obligatoire avant d’effectuer  | 1 |
| B. | gard-chunk_12_29-1 | Pourquoi faut-il éviter que l'huile ne s'échappe au sol lors | 2 |
| B. | gard-chunk_12_29-2 | Quel facteur peut forcer à réduire les intervalles entre deu | — |
| B. | gard-chunk_12_30-0 | Quelle est la raison principale de vider complètement l'anci | 1 |
| B. | gard-chunk_12_30-1 | Pourquoi ne doit-on pas mélanger des huiles lubrifiantes dif | 1 |
| B. | gard-figure_12_5-0 | Quels sont les composants principaux identifiés dans le sché | 1 |
| B. | gard-table_p12_0-0 | Quel est le risque principal lorsqu’on travaille sur un comp | 3 |
| B. | gard-table_p12_0-1 | Quelle étape doit être effectuée avant tout entretien sur l’ | — |
| B. | gard-table_p12_0-2 | Pourquoi faut-il débrancher la source électrique du démarrag | — |
| B. | gard-table_p12_0-3 | Que signifie « Lockout and tagout » dans ce contexte techniq | — |
| B. | gard-table_p12_1-0 | Quel risque est mentionné dans la section 'CAUTION' concerna | 4 |
| B. | gard-table_p12_1-1 | Pourquoi faut-il éviter d’écouler de l’huile lors de l’utili | 5 |
| B. | gard-table_p12_1-2 | Que doit-on faire immédiatement si de l’huile est versée sur | 9 |
| B. | gard-table_p12_1-3 | Les composants exposés à l’air chaud doivent être nettoyés a | — |
| B. | gard-chunk_13_31-0 | Quelle est la capacité du système en huile pour le compresse | 2 |
| B. | gard-chunk_13_31-1 | Pourquoi faut-il éviter de mélanger différents types d’huile | 4 |
| B. | gard-chunk_13_31-2 | À quel intervalle de temps recommandé doit-on changer l'huil | 1 |
| B. | gard-chunk_13_32-0 | À quel intervalle de temps recommande-t-on envoyer un échant | 2 |
| B. | gard-chunk_13_32-1 | Quelle est la procédure à suivre pour changer l’huile lorsqu | 2 |
| B. | gard-chunk_13_32-2 | Pourquoi faut-il attendre que le moteur atteigne une tempéra | 2 |
| B. | gard-chunk_13_32-3 | Combien de heures doit-on faire tourner la machine après avo | 2 |
| B. | gard-chunk_13_33-0 | À quel intervalle doit-on changer l'huile et les filtres apr | 2 |
| B. | gard-chunk_13_33-1 | Quelle intervention est nécessaire lors du changement d’huil | 2 |
| B. | gard-chunk_13_33-2 | Pourquoi faut-il remplacer complètement l’huile après chaque | 1 |
| B. | gard-figure_13_0-0 | Quels facteurs influencent la fréquence recommandée du chang | 1 |
| B. | gard-figure_13_0-1 | À quel type de condition opérationnelle le tableau donne-t-i | 1 |
| B. | gard-figure_13_0-3 | Le tableau utilise quels unités pour indiquer les valeurs de | 1 |
| B. | gard-table_p13_0-0 | Quelle est la capacité du système d'huile pour le compresseu | 1 |
| B. | gard-table_p13_0-1 | À quelle fréquence doit-on changer l’huile dans ce compresse | 5 |
| B. | gard-table_p13_0-3 | Combien de litres représente la capacité du réservoir d'huil | 5 |
| B. | gard-chunk_16_39-0 | Quelle est la conséquence si l'air ou l'huile sous pression  | 8 |
| B. | gard-chunk_16_39-1 | Quel équipement doit être débranché et verrouillé avant de r | 1 |
| B. | gard-chunk_16_39-2 | Pourquoi ne faut-il pas verser d’huile lors du service du co | 8 |
| B. | gard-chunk_16_39-3 | À quel moment indique-t-on que le séparateur à huile fin doi | 2 |
| B. | gard-figure_16_3-1 | Le séparateur à huile fin est-il utilisé dans un environneme | 1 |
| B. | gard-table_p16_0-0 | Quelles sont les conséquences d’un air et d’huile sous press | 3 |
| B. | gard-table_p16_0-1 | Comment doit-on procéder avant de travailler sur ce compress | — |
| B. | gard-table_p16_0-2 | Que faut-il faire immédiatement si l’on souhaite effectuer d | — |
| B. | gard-table_p16_0-3 | Pourquoi est-ce crucial de débrancher la source électrique a | — |
| B. | gard-table_p16_1-0 | Quel risque est mentionné dans la section 'CAUTION' concerna | — |
| B. | gard-table_p16_1-1 | Pourquoi faut-il éviter de verser de l’huile lors de l’utili | — |
| B. | gard-table_p16_1-2 | Que doit-on faire immédiatement si de l’huile est répandue s | — |
| B. | gard-table_p16_1-3 | Lequel des éléments suivants doit être déchargé avec précaut | — |
| B. | gard-chunk_27_57-0 | Quels sont les deux niveaux de tension standards pour le com | 1 |
| B. | gard-chunk_27_57-1 | Que se passe-t-il si la tension d’alimentation dépasse la pl | 1 |
| B. | gard-chunk_27_57-2 | Pourquoi un récepteur de surcharge peut-être déclenché lorsq | 1 |
| B. | gard-chunk_27_57-3 | Un contacteur qui « claque » ou un contrôleur électronique q | — |
| B. | pent-chunk_21_31-0 | Quelle pièce doit-on dévisser pour exposer les joints de rem | 2 |
| B. | pent-chunk_21_31-1 | Comment retirer les anneau de remplissage lors du changement | 1 |
| B. | pent-chunk_21_31-3 | Pourquoi ne pas sur-torsionner les boulons lors de l'install | 5 |
| B. | pent-figure_17-1 | Comment doit-on positionner les joints lors de leur installa | — |
| B. | pent-figure_17-2 | Pourquoi est-il nécessaire de découper le cadre lors du retr | — |
| B. | pent-chunk_25_38-0 | Quels composants mécaniques sont recommandés comme pièces de | 1 |
| B. | pent-chunk_25_38-1 | Pourquoi est-il important de maintenir un système pompier en | 1 |
| B. | pent-chunk_25_38-2 | Que doit-on faire avant de stocker la pompe pendant des mois | 2 |
| B. | pent-chunk_25_39-0 | Quelle mesure doit-on prendre pour éviter l'oxydation des mé | 1 |
| B. | pent-chunk_25_39-1 | Comment vérifier les fuites après le nettoyage des tuyaux d’ | 9 |
| B. | pent-chunk_25_39-2 | Quel est le nom du composant à lubrifier avant la mise en se | 10 |
| B. | pent-chunk_27_43-0 | Quel est le numéro de référence principal à fournir lors de  | 2 |
| B. | pent-chunk_27_43-1 | Où se trouve généralement l'étiquette portant les informatio | 3 |
| B. | pent-chunk_27_43-2 | Pourquoi faut-il noter les données du nombré sur un document | 1 |
| B. | pent-chunk_32_46-0 | Quel est le délai de garantie pour les pompes centripètes ut | 1 |
| B. | pent-chunk_32_46-1 | Pour quelles pièces la garantie s'applique-t-elle à l’instal | 1 |
| B. | pent-chunk_32_47-0 | Quelles sont les causes de rejet d'une demande de garantie s | 1 |
| B. | pent-chunk_32_47-1 | Que se passe-t-il si l'on utilise un moteur triphasé avec un | 9 |
| B. | pent-chunk_32_47-2 | Pourquoi la garantie est-elle annulée lorsqu'un immergeur es | 1 |
| B. | pent-chunk_32_48-1 | Pourquoi ne peut-on pas demander un service après l'expirati | 1 |
| B. | pent-chunk_32_48-2 | Le vendeur Berkeley est-il responsable des dommages indirect | 1 |
| B. | pent-chunk_32_49-0 | Quelle est la date de début de cette garantie ? | 2 |
| B. | pent-chunk_32_49-2 | Quel numéro de téléphone peut-on appeler pour obtenir des in | 2 |
| B. | pent-chunk_32_49-3 | À quel site web peut-on accéder pour plus d'informations con | 4 |
| C. | atte-chunk_8_15-0 | Quelle est la valeur de l'hyperparamètre epsilon pour le lab | 1 |
| C. | atte-chunk_8_15-1 | Pourquoi le label smoothing améliore-t-il les scores BLEU mê | 1 |
| C. | atte-chunk_8_15-2 | Combien de fois plus de FLOPs le Transformer big utilise-t-i | 4 |
| C. | atte-chunk_8_16-0 | Quel est le score BLEU obtenu par le modèle Transformateur ( | 1 |
| C. | atte-chunk_8_16-1 | Le modèle transformateur grand a-t-il été entraîné avec un t | 1 |
| C. | atte-chunk_8_16-2 | Combien de jours et de GPUs ont été utilisés pour entraîner  | 1 |
| C. | atte-chunk_8_17-0 | Quelle est la longueur maximale de sortie définie pendant l' | 1 |
| C. | atte-chunk_8_17-1 | Comment est estimée la quantité d’opérations en flottant poi | 1 |
| C. | atte-table_2-0 | Quel est le score BLEU du modèle Transformer (base) sur la t | 4 |
| C. | atte-table_2-1 | Le modèle GNMT + RL a-t-il un coût de calcul supérieur à cel | 2 |
| C. | gard-chunk_12_29-0 | Quelle mesure de sécurité est obligatoire avant d’effectuer  | 3 |
| C. | gard-chunk_12_29-1 | Pourquoi faut-il éviter que l'huile ne s'échappe au sol lors | 3 |
| C. | gard-chunk_12_29-2 | Quel facteur peut forcer à réduire les intervalles entre deu | 1 |
| C. | gard-chunk_12_30-0 | Quelle est la raison principale de vider complètement l'anci | 1 |
| C. | gard-chunk_12_30-1 | Pourquoi ne doit-on pas mélanger des huiles lubrifiantes dif | 1 |
| C. | gard-figure_12_5-0 | Quels sont les composants principaux identifiés dans le sché | 1 |
| C. | gard-table_p12_0-0 | Quel est le risque principal lorsqu’on travaille sur un comp | 4 |
| C. | gard-table_p12_0-1 | Quelle étape doit être effectuée avant tout entretien sur l’ | — |
| C. | gard-table_p12_0-2 | Pourquoi faut-il débrancher la source électrique du démarrag | — |
| C. | gard-table_p12_0-3 | Que signifie « Lockout and tagout » dans ce contexte techniq | — |
| C. | gard-table_p12_1-0 | Quel risque est mentionné dans la section 'CAUTION' concerna | 4 |
| C. | gard-table_p12_1-1 | Pourquoi faut-il éviter d’écouler de l’huile lors de l’utili | 4 |
| C. | gard-table_p12_1-2 | Que doit-on faire immédiatement si de l’huile est versée sur | 4 |
| C. | gard-table_p12_1-3 | Les composants exposés à l’air chaud doivent être nettoyés a | 10 |
| C. | gard-chunk_13_31-0 | Quelle est la capacité du système en huile pour le compresse | 2 |
| C. | gard-chunk_13_31-1 | Pourquoi faut-il éviter de mélanger différents types d’huile | 1 |
| C. | gard-chunk_13_31-2 | À quel intervalle de temps recommandé doit-on changer l'huil | 1 |
| C. | gard-chunk_13_32-0 | À quel intervalle de temps recommande-t-on envoyer un échant | 1 |
| C. | gard-chunk_13_32-1 | Quelle est la procédure à suivre pour changer l’huile lorsqu | 1 |
| C. | gard-chunk_13_32-2 | Pourquoi faut-il attendre que le moteur atteigne une tempéra | 2 |
| C. | gard-chunk_13_32-3 | Combien de heures doit-on faire tourner la machine après avo | 2 |
| C. | gard-chunk_13_33-0 | À quel intervalle doit-on changer l'huile et les filtres apr | 1 |
| C. | gard-chunk_13_33-1 | Quelle intervention est nécessaire lors du changement d’huil | 2 |
| C. | gard-chunk_13_33-2 | Pourquoi faut-il remplacer complètement l’huile après chaque | 9 |
| C. | gard-figure_13_0-0 | Quels facteurs influencent la fréquence recommandée du chang | 3 |
| C. | gard-figure_13_0-1 | À quel type de condition opérationnelle le tableau donne-t-i | 1 |
| C. | gard-figure_13_0-3 | Le tableau utilise quels unités pour indiquer les valeurs de | 1 |
| C. | gard-table_p13_0-0 | Quelle est la capacité du système d'huile pour le compresseu | 1 |
| C. | gard-table_p13_0-1 | À quelle fréquence doit-on changer l’huile dans ce compresse | 2 |
| C. | gard-table_p13_0-3 | Combien de litres représente la capacité du réservoir d'huil | 2 |
| C. | gard-chunk_16_39-0 | Quelle est la conséquence si l'air ou l'huile sous pression  | 10 |
| C. | gard-chunk_16_39-1 | Quel équipement doit être débranché et verrouillé avant de r | 1 |
| C. | gard-chunk_16_39-2 | Pourquoi ne faut-il pas verser d’huile lors du service du co | 7 |
| C. | gard-chunk_16_39-3 | À quel moment indique-t-on que le séparateur à huile fin doi | 1 |
| C. | gard-figure_16_3-1 | Le séparateur à huile fin est-il utilisé dans un environneme | 1 |
| C. | gard-table_p16_0-0 | Quelles sont les conséquences d’un air et d’huile sous press | 1 |
| C. | gard-table_p16_0-1 | Comment doit-on procéder avant de travailler sur ce compress | 9 |
| C. | gard-table_p16_0-2 | Que faut-il faire immédiatement si l’on souhaite effectuer d | — |
| C. | gard-table_p16_0-3 | Pourquoi est-ce crucial de débrancher la source électrique a | — |
| C. | gard-table_p16_1-0 | Quel risque est mentionné dans la section 'CAUTION' concerna | — |
| C. | gard-table_p16_1-1 | Pourquoi faut-il éviter de verser de l’huile lors de l’utili | — |
| C. | gard-table_p16_1-2 | Que doit-on faire immédiatement si de l’huile est répandue s | — |
| C. | gard-table_p16_1-3 | Lequel des éléments suivants doit être déchargé avec précaut | — |
| C. | gard-chunk_27_57-0 | Quels sont les deux niveaux de tension standards pour le com | 2 |
| C. | gard-chunk_27_57-1 | Que se passe-t-il si la tension d’alimentation dépasse la pl | 1 |
| C. | gard-chunk_27_57-2 | Pourquoi un récepteur de surcharge peut-être déclenché lorsq | 1 |
| C. | gard-chunk_27_57-3 | Un contacteur qui « claque » ou un contrôleur électronique q | 4 |
| C. | pent-chunk_21_31-0 | Quelle pièce doit-on dévisser pour exposer les joints de rem | 1 |
| C. | pent-chunk_21_31-1 | Comment retirer les anneau de remplissage lors du changement | 1 |
| C. | pent-chunk_21_31-3 | Pourquoi ne pas sur-torsionner les boulons lors de l'install | 6 |
| C. | pent-figure_17-1 | Comment doit-on positionner les joints lors de leur installa | 10 |
| C. | pent-figure_17-2 | Pourquoi est-il nécessaire de découper le cadre lors du retr | — |
| C. | pent-chunk_25_38-0 | Quels composants mécaniques sont recommandés comme pièces de | 1 |
| C. | pent-chunk_25_38-1 | Pourquoi est-il important de maintenir un système pompier en | 1 |
| C. | pent-chunk_25_38-2 | Que doit-on faire avant de stocker la pompe pendant des mois | 1 |
| C. | pent-chunk_25_39-0 | Quelle mesure doit-on prendre pour éviter l'oxydation des mé | 1 |
| C. | pent-chunk_25_39-1 | Comment vérifier les fuites après le nettoyage des tuyaux d’ | 1 |
| C. | pent-chunk_25_39-2 | Quel est le nom du composant à lubrifier avant la mise en se | 7 |
| C. | pent-chunk_27_43-0 | Quel est le numéro de référence principal à fournir lors de  | 1 |
| C. | pent-chunk_27_43-1 | Où se trouve généralement l'étiquette portant les informatio | 1 |
| C. | pent-chunk_27_43-2 | Pourquoi faut-il noter les données du nombré sur un document | 1 |
| C. | pent-chunk_32_46-0 | Quel est le délai de garantie pour les pompes centripètes ut | 1 |
| C. | pent-chunk_32_46-1 | Pour quelles pièces la garantie s'applique-t-elle à l’instal | 1 |
| C. | pent-chunk_32_47-0 | Quelles sont les causes de rejet d'une demande de garantie s | 1 |
| C. | pent-chunk_32_47-1 | Que se passe-t-il si l'on utilise un moteur triphasé avec un | 1 |
| C. | pent-chunk_32_47-2 | Pourquoi la garantie est-elle annulée lorsqu'un immergeur es | 1 |
| C. | pent-chunk_32_48-1 | Pourquoi ne peut-on pas demander un service après l'expirati | 1 |
| C. | pent-chunk_32_48-2 | Le vendeur Berkeley est-il responsable des dommages indirect | 1 |
| C. | pent-chunk_32_49-0 | Quelle est la date de début de cette garantie ? | 1 |
| C. | pent-chunk_32_49-2 | Quel numéro de téléphone peut-on appeler pour obtenir des in | 1 |
| C. | pent-chunk_32_49-3 | À quel site web peut-on accéder pour plus d'informations con | 7 |
| D. | atte-chunk_8_15-0 | Quelle est la valeur de l'hyperparamètre epsilon pour le lab | 1 |
| D. | atte-chunk_8_15-1 | Pourquoi le label smoothing améliore-t-il les scores BLEU mê | 1 |
| D. | atte-chunk_8_15-2 | Combien de fois plus de FLOPs le Transformer big utilise-t-i | 4 |
| D. | atte-chunk_8_16-0 | Quel est le score BLEU obtenu par le modèle Transformateur ( | 1 |
| D. | atte-chunk_8_16-1 | Le modèle transformateur grand a-t-il été entraîné avec un t | 1 |
| D. | atte-chunk_8_16-2 | Combien de jours et de GPUs ont été utilisés pour entraîner  | 1 |
| D. | atte-chunk_8_17-0 | Quelle est la longueur maximale de sortie définie pendant l' | 1 |
| D. | atte-chunk_8_17-1 | Comment est estimée la quantité d’opérations en flottant poi | 1 |
| D. | atte-table_2-0 | Quel est le score BLEU du modèle Transformer (base) sur la t | 5 |
| D. | atte-table_2-1 | Le modèle GNMT + RL a-t-il un coût de calcul supérieur à cel | 2 |
| D. | gard-chunk_12_29-0 | Quelle mesure de sécurité est obligatoire avant d’effectuer  | 5 |
| D. | gard-chunk_12_29-1 | Pourquoi faut-il éviter que l'huile ne s'échappe au sol lors | 10 |
| D. | gard-chunk_12_29-2 | Quel facteur peut forcer à réduire les intervalles entre deu | 1 |
| D. | gard-chunk_12_30-0 | Quelle est la raison principale de vider complètement l'anci | 1 |
| D. | gard-chunk_12_30-1 | Pourquoi ne doit-on pas mélanger des huiles lubrifiantes dif | 1 |
| D. | gard-figure_12_5-0 | Quels sont les composants principaux identifiés dans le sché | 1 |
| D. | gard-table_p12_0-0 | Quel est le risque principal lorsqu’on travaille sur un comp | 2 |
| D. | gard-table_p12_0-1 | Quelle étape doit être effectuée avant tout entretien sur l’ | — |
| D. | gard-table_p12_0-2 | Pourquoi faut-il débrancher la source électrique du démarrag | — |
| D. | gard-table_p12_0-3 | Que signifie « Lockout and tagout » dans ce contexte techniq | — |
| D. | gard-table_p12_1-0 | Quel risque est mentionné dans la section 'CAUTION' concerna | 4 |
| D. | gard-table_p12_1-1 | Pourquoi faut-il éviter d’écouler de l’huile lors de l’utili | 2 |
| D. | gard-table_p12_1-2 | Que doit-on faire immédiatement si de l’huile est versée sur | 2 |
| D. | gard-table_p12_1-3 | Les composants exposés à l’air chaud doivent être nettoyés a | 3 |
| D. | gard-chunk_13_31-0 | Quelle est la capacité du système en huile pour le compresse | 2 |
| D. | gard-chunk_13_31-1 | Pourquoi faut-il éviter de mélanger différents types d’huile | 2 |
| D. | gard-chunk_13_31-2 | À quel intervalle de temps recommandé doit-on changer l'huil | 2 |
| D. | gard-chunk_13_32-0 | À quel intervalle de temps recommande-t-on envoyer un échant | 1 |
| D. | gard-chunk_13_32-1 | Quelle est la procédure à suivre pour changer l’huile lorsqu | 1 |
| D. | gard-chunk_13_32-2 | Pourquoi faut-il attendre que le moteur atteigne une tempéra | 2 |
| D. | gard-chunk_13_32-3 | Combien de heures doit-on faire tourner la machine après avo | 2 |
| D. | gard-chunk_13_33-0 | À quel intervalle doit-on changer l'huile et les filtres apr | 1 |
| D. | gard-chunk_13_33-1 | Quelle intervention est nécessaire lors du changement d’huil | 1 |
| D. | gard-chunk_13_33-2 | Pourquoi faut-il remplacer complètement l’huile après chaque | 1 |
| D. | gard-figure_13_0-0 | Quels facteurs influencent la fréquence recommandée du chang | 3 |
| D. | gard-figure_13_0-1 | À quel type de condition opérationnelle le tableau donne-t-i | 1 |
| D. | gard-figure_13_0-3 | Le tableau utilise quels unités pour indiquer les valeurs de | 1 |
| D. | gard-table_p13_0-0 | Quelle est la capacité du système d'huile pour le compresseu | 1 |
| D. | gard-table_p13_0-1 | À quelle fréquence doit-on changer l’huile dans ce compresse | 1 |
| D. | gard-table_p13_0-3 | Combien de litres représente la capacité du réservoir d'huil | 1 |
| D. | gard-chunk_16_39-0 | Quelle est la conséquence si l'air ou l'huile sous pression  | 8 |
| D. | gard-chunk_16_39-1 | Quel équipement doit être débranché et verrouillé avant de r | 1 |
| D. | gard-chunk_16_39-2 | Pourquoi ne faut-il pas verser d’huile lors du service du co | 8 |
| D. | gard-chunk_16_39-3 | À quel moment indique-t-on que le séparateur à huile fin doi | 1 |
| D. | gard-figure_16_3-1 | Le séparateur à huile fin est-il utilisé dans un environneme | 1 |
| D. | gard-table_p16_0-0 | Quelles sont les conséquences d’un air et d’huile sous press | 1 |
| D. | gard-table_p16_0-1 | Comment doit-on procéder avant de travailler sur ce compress | 1 |
| D. | gard-table_p16_0-2 | Que faut-il faire immédiatement si l’on souhaite effectuer d | — |
| D. | gard-table_p16_0-3 | Pourquoi est-ce crucial de débrancher la source électrique a | — |
| D. | gard-table_p16_1-0 | Quel risque est mentionné dans la section 'CAUTION' concerna | — |
| D. | gard-table_p16_1-1 | Pourquoi faut-il éviter de verser de l’huile lors de l’utili | — |
| D. | gard-table_p16_1-2 | Que doit-on faire immédiatement si de l’huile est répandue s | — |
| D. | gard-table_p16_1-3 | Lequel des éléments suivants doit être déchargé avec précaut | — |
| D. | gard-chunk_27_57-0 | Quels sont les deux niveaux de tension standards pour le com | 3 |
| D. | gard-chunk_27_57-1 | Que se passe-t-il si la tension d’alimentation dépasse la pl | 4 |
| D. | gard-chunk_27_57-2 | Pourquoi un récepteur de surcharge peut-être déclenché lorsq | 5 |
| D. | gard-chunk_27_57-3 | Un contacteur qui « claque » ou un contrôleur électronique q | 1 |
| D. | pent-chunk_21_31-0 | Quelle pièce doit-on dévisser pour exposer les joints de rem | 1 |
| D. | pent-chunk_21_31-1 | Comment retirer les anneau de remplissage lors du changement | 1 |
| D. | pent-chunk_21_31-3 | Pourquoi ne pas sur-torsionner les boulons lors de l'install | 1 |
| D. | pent-figure_17-1 | Comment doit-on positionner les joints lors de leur installa | 4 |
| D. | pent-figure_17-2 | Pourquoi est-il nécessaire de découper le cadre lors du retr | — |
| D. | pent-chunk_25_38-0 | Quels composants mécaniques sont recommandés comme pièces de | 8 |
| D. | pent-chunk_25_38-1 | Pourquoi est-il important de maintenir un système pompier en | 1 |
| D. | pent-chunk_25_38-2 | Que doit-on faire avant de stocker la pompe pendant des mois | 1 |
| D. | pent-chunk_25_39-0 | Quelle mesure doit-on prendre pour éviter l'oxydation des mé | 1 |
| D. | pent-chunk_25_39-1 | Comment vérifier les fuites après le nettoyage des tuyaux d’ | 1 |
| D. | pent-chunk_25_39-2 | Quel est le nom du composant à lubrifier avant la mise en se | 3 |
| D. | pent-chunk_27_43-0 | Quel est le numéro de référence principal à fournir lors de  | 1 |
| D. | pent-chunk_27_43-1 | Où se trouve généralement l'étiquette portant les informatio | 1 |
| D. | pent-chunk_27_43-2 | Pourquoi faut-il noter les données du nombré sur un document | 1 |
| D. | pent-chunk_32_46-0 | Quel est le délai de garantie pour les pompes centripètes ut | 1 |
| D. | pent-chunk_32_46-1 | Pour quelles pièces la garantie s'applique-t-elle à l’instal | 1 |
| D. | pent-chunk_32_47-0 | Quelles sont les causes de rejet d'une demande de garantie s | 1 |
| D. | pent-chunk_32_47-1 | Que se passe-t-il si l'on utilise un moteur triphasé avec un | 1 |
| D. | pent-chunk_32_47-2 | Pourquoi la garantie est-elle annulée lorsqu'un immergeur es | 1 |
| D. | pent-chunk_32_48-1 | Pourquoi ne peut-on pas demander un service après l'expirati | 1 |
| D. | pent-chunk_32_48-2 | Le vendeur Berkeley est-il responsable des dommages indirect | 1 |
| D. | pent-chunk_32_49-0 | Quelle est la date de début de cette garantie ? | 1 |
| D. | pent-chunk_32_49-2 | Quel numéro de téléphone peut-on appeler pour obtenir des in | 1 |
| D. | pent-chunk_32_49-3 | À quel site web peut-on accéder pour plus d'informations con | 6 |
