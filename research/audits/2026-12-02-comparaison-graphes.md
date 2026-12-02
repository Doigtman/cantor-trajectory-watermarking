# Comparaison des deux graphes existants — 2 décembre 2026

**Méthode :** lecture complète des deux fichiers et des pages de sommets, puis vérification par script des identifiants, des arêtes et des pages. Ce n'est pas une relecture aléatoire. **Statut :** proposition ; l'auteur décide quoi garder.

**Versions comparées**
- **G1 :** `85669dacf113` (branche `exploration/hyperprompts-cantor`), fichier `label/hyperprompt/graphe.json`, identique à celui du commit `3035c90`. La version de `origin/main` (`f680a1d`) n'a pas encore `hyp.continuite` ni `question.cle-son`, et classe `question.coupes-insertions` en « ouvert-conflit ».
- **G2a :** `588466e95f58:hypergraph/graph.json` (`hyperprompt/vertex-graph-foundation-20261123`).
- **G2b :** `660bc0b6ab4e:hypergraph/graph.json` (`research/authenticity-product-20261123`). G2b contient tout l'historique de G2a et ajoute le sommet P1 et la règle « provenance en arbre par défaut ». Il suffit donc d'étudier G2b.

| | G1 (`label/hyperprompt/`) | G2b (`hypergraph/`) |
|---|---|---|
| Taille | 28 sommets, 20 arêtes | 4 sommets (S0, A1, H1, P1), 4 arêtes |
| Vérification | identifiants uniques, arêtes valides | identifiants uniques, arêtes valides, les 4 pages existent |
| Un sommet est… | une courte fiche (module, hypothèse, question, terme…) | une page autonome qui sert de prompt de départ |
| Degré de définition | ordre partiel explicite, lui-même un sommet (`poset.def`) | statut libre (« specified »…) |
| Arêtes | 9 types, avec un degré, mais sans identifiant | 2 types utilisés et 9 réservés, avec un identifiant |
| Provenance | absente des champs | arbre par défaut ; commit source indiqué dans les pages |
| Sommet de référence | aucun | oui, modifiable (P1) |
| Hyperprompt (arbre, dep(s)) | absent | un prompt par page, sans arbre ni dep(s) |
| Dépendance à plusieurs | absente | absente |
| Utilisé par l'appli | oui (onglet « Feuille de route ») | non |
| Mesures | à jour au 30 novembre | figées au 23 novembre |

## Recouvrement
Il n'y a **aucun identifiant commun**. Les thèmes se recoupent en partie :
- P1 (logiciel d'authenticité) recoupe `mod.appli`, `mod.registre` et `garde.verite`. Depuis, `label/` a réalisé une partie de ce que P1 demandait (signature Ed25519, page web). Il n'a pas réalisé le reste (ligne de commande, installateur, verdict « indéterminé »).
- A1 (tatouage audio v0.2) n'a pas d'équivalent direct dans G1 : `mod.tatoueur` cite seulement `fractal_wm.py`.
- H1 (copie de sous-graphes, changement de racine, audits) et S0 (article d'origine) n'ont pas d'équivalent dans G1.

## Constats
1. Dans G1, 8 sommets sont isolés et un morceau de 2 sommets est à part (`hyp.bandes-de-garde` et `terme.trou`). Les isolés sont listés par `outils/graphe.py verifier`. Parmi eux : `terme.partition-monochrome`, `hyp.partition-secrete` et `question.seuils`. Un saut de relecture ne peut pas les atteindre.
2. **Information dépassée :** `ROADMAP.md` dit que les deux branches de graphe contiennent aussi le travail d'`audio-v02`. Ce n'est pas tout à fait vrai : le correctif `2defdf1` (workflow de tests et valeur infinie dans le JSON) est absent des deux. À ne pas oublier en cas de fusion.
3. H1 demandait un validateur. `outils/graphe.py` en fournit maintenant un pour G1, sans intégration continue et sans contrôle des cycles de provenance entre sommets.

## Proposition : garder G1 comme seul graphe et y reprendre les bonnes idées de G2b
Raisons : G1 est plus complet, à jour, utilisé par l'appli et muni d'un ordre partiel. G2b apporte de bonnes **règles**, mais peu de contenu.

1. **Déjà repris à l'essai dans les nouvelles branches de G1 :** parents (provenance), voisines, hyperprompt autonome, sources et risques.
2. **À reprendre si l'auteur est d'accord :** un sommet de référence modifiable, des identifiants d'arêtes, et les types « copie de » et « raffine ». G1 a déjà « raffine ».
3. **À convertir si l'auteur est d'accord :** S0, A1, H1 et P1 deviendraient des sommets de G1, avec une arête « vient de » vers `660bc0b6ab4e:hypergraph/graph.json#<id>` (pour P1, par exemple).
4. **À garder tel quel dans l'historique Git :** `hypergraph/`. Ne supprimer aucune branche.

**Pas crucial aujourd'hui :** les points 2 et 3 peuvent attendre. Seul compte le choix de ne pas faire avancer les deux graphes en parallèle.

## Décision de l'auteur (2 décembre 2026)
« oui garde celui la » : `label/hyperprompt/graphe.json` reste le seul graphe de travail. `hypergraph/` reste dans l'historique Git, sans suppression. Les points 2 et 3 de la proposition (reprendre des règles de G2b, convertir S0, A1, H1, P1) ne sont pas encore décidés.
