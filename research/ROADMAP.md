# Feuille de route de reprise — 23 novembre 2026

## Mission de l'instance successeur
Lire le README scientifique, le prototype `fractal_wm.py`, puis cette feuille de route. Vérifier l'état réel du dépôt avant de modifier le code. Ne jamais confondre hypothèse, prototype et preuve. Conserver les versions et les expériences négatives.

## Branches
A. Détecteur mathématique abstrait : partitions de Cantor, identifiabilité, distances, résolution et contre-exemples.
B. Granularité et compression : troncature, perturbations, indistinguabilité à résolution fixée.
C. Insertion : axes temps, fréquence, produits 2D, futurs supports image et vidéo ; qualité perceptuelle.
D. Détection technique : extraction, synchronisation, contrôle des faux positifs et faux négatifs.
E. Paramètres : clés, cartes réinjectées, registre externe, adresses fractales, pseudo-watermarking.
F. Hyperprompt : arbre de prompts, `dep(s)`, arbre des résultats, auto-enrichissement proposé, supervision et versionnement.
G. Graph-friendly : graphes de concepts, nœuds eux-mêmes graphes, ordre partiel de précision, flèches de particularisation/généralisation, auto-référence ; décidabilité non établie.
H. Veille et prospection : exploration aléatoire des sources, technologies nouvelles, applications et collaborations potentielles.
I. Compression et authentification conjointes : hypothèses falsifiables et essais comparatifs de conception codec/signature.

## Contrat d'un nœud
Identifiant ; parents ; dépendances ; objectif ; entrées ; sorties ; hypothèses ; degré de formalisation ; sources ; tests ; statut ; risques ; prochaine action. Statuts : idée, spécifié, implémenté, testé, répliqué, rejeté, bloqué.

## Première session
1. Inventorier fichiers, licences, dépendances et figures réellement présentes.
2. Exécuter des tests de non-régression sur le prototype v0.2 (trois axes × trois fractales).
3. Calibrer les scores contre de mauvaises clés et mesurer qualité perceptuelle, robustesse et attaques.
4. Créer trois premiers nœuds du graphe avec provenance et statut.
5. Proposer une expérience contrôlée sur la convergence compression/authentification.
6. Documenter les résultats, y compris négatifs, dans `experiences/`.

## Revue de couverture
Effectuer deux séries de vingt vérifications aléatoires de passages de 30–40 lignes des sources et de la conversation **effectivement accessibles** ; noter les plages, manques, corrections et limites de la méthode. Une vérification thématique n'est pas une validation sémantique complète. Ne jamais inventer une transcription manquante.

## Publication et reprise
Les autres articles et les conversations sont conservés dans leurs espaces dédiés. Les documents historiques originaux restent inchangés et datés ; les synthèses sont des fichiers séparés. Une autre instance doit pouvoir commencer par une tâche mesurable et produire : faits, hypothèses, modifications, tests, objections, décisions et prochaines actions.

## Organisation du travail (ajout du 1er décembre 2026)
**Conventions provisoires.** `{…}` : action à faire, ou au moins à noter. `[…]` : remarque plutôt méta. Elles ne remplacent pas une confirmation nécessaire.

**Graphes et versions.** Pour relier un graphe à sa copie, on peut changer l'adresse du sommet de référence de la copie, puis relier seulement les deux sommets de référence. L'historique Git est déjà un graphe : pour citer une version d'un sommet, utiliser `commit:chemin#identifiant`. Un lien entre commits dit « vient après », pas « raffine » ou « contredit » : ces relations restent à écrire. Détails : [note du 1er décembre](brouillons/notes/2026-12-01-architecture-hyperprompt.md).

**Lecture aléatoire (module à faire).** Relire régulièrement un ou deux passages choisis au hasard, signaler les oublis ou les contradictions, et garder une trace des passages lus. Proposer les corrections sans les appliquer hors de la demande en cours.

**Espace de dialogue entre agents (idée).** Prévoir un espace commun où les agents laissent des propositions. Les actions importantes demandent la confirmation de l'auteur.

**Compte rendu à venir.** Comparer `hypergraph/graph.json` (branches non fusionnées) et `label/hyperprompt/graphe.json` avant de créer un troisième graphe. Puis décider quoi garder, restructurer ou recommencer, en conservant l'historique Git.

## Dernière passation
`PASSATION_2026-11-29.md` : prototype d'appli d'authenticité (image + son) dans `label/`, résultats mesurés, limites et prochaines actions.
