# Modules de maths pures

**Date :** 2 décembre 2026. **Origine :** demande de l'auteur (« on DEVRA POUVOIR TIRER PARTIE DES MODULES MATH PUR TEL QUE TRAD ET LES DEUX HOMOLOGUES »). **Statut :** interfaces proposées par l'agent, degré « pressenti » dans le graphe. Rien n'est encore implémenté au-delà d'un premier essai de trad.

## Pourquoi des modules « purs »
Chaque module prend un **objet mathématique abstrait** et rend un objet mathématique abstrait. Il ne lit ni son, ni image, ni clé de l'appli. On peut donc :
- le développer et le tester seul, sur des objets synthétiques ;
- le réutiliser partout : son, image, vidéo, tatouage, pseudo-tatouage ;
- le confier à deux agents différents (branches jumelles) et comparer.

Un module pur peut aussi servir à un faussaire. Ce n'est **pas** une raison de ne pas le construire (correction de l'auteur, 2 décembre) : un faussaire peut l'écrire lui-même, et la sécurité ne doit reposer que sur la clé (principe de Kerckhoffs). Notre propre module mesure au contraire la solidité du schéma.

## Les trois modules

| Module (graphe) | Entrée | Sortie | État |
|---|---|---|---|
| **trad** — `mod.reconstituteur`, branche `br.trad` | fractale de Cantor tronquée et perturbée (ensemble de cellules observées, avec bruit) ; famille de partitions autorisée | partitions monochromes candidates, classées, avec un score ; ou « ambigu » ; ou « rien » | essai synthétique trop facile (`label/resultats/trad.txt`) : rien d'utile appris |
| **lecteur de tatouage** — `mod.lecteur-tatouage` | suite de valeurs perturbées (compression, coupes, insertions) ; clé (graine) ; longueur du message | identifiant lu, score de confiance, ou « rien » ; positions des sauts de continuité | à écrire ; prototype d'inscription dans `fractal_wm.py` |
| **évaluateur de partition** — `mod.evaluateur-partition` | partition, ou graphe de liens entre zones (zone → zone semblable) ; taille minimale d'une retouche | score : part des retouches cohérentes qui touchent au moins une zone liée, et profondeur de propagation obligatoire | à écrire ; lié à `br.code-fractal-signe` |

Les trois partagent les définitions de Cantor (`label/cantor_label/cantor.py`). Leur dépendance mutuelle n'est pas étudiée : sommet `dep.modules-math`, statut « inconnu ».

## Règles pour les écrire
1. Un dossier par module sous `maths/` (`maths/trad/`, `maths/lecteur_tatouage/`, `maths/evaluateur_partition/`), sans importer `label/app/`.
2. Pour chaque module : un fichier d'interface, un générateur d'objets synthétiques **difficiles** (pas seulement du bruit faible), un test sur du bruit pur (« rien » doit sortir), un fichier de résultats.
3. Dire **avant** l'essai quelle décision il doit éclairer (leçon de `br.trad`, cycle 1 : un essai trop facile n'apprend rien).
4. Ne brancher un module sur l'appli qu'après une mesure sur données réelles et l'accord de l'auteur.
