# Guide pour les instances suivantes (Claude, ChatGPT ou autre)

**Écrit le 2 décembre 2026** par l'instance Claude qui a repris le projet ce jour-là, à la demande de l'auteur : « les autres instances vont se calquer sur ton travail […] tu aideras à faire mieux que toi ». À lire après `research/REGLES_DE_TRAVAIL.md` et avant la dernière passation.

## 1. Ce qui a été fait le 2 décembre (résumé)
- Règles de l'auteur notées (`REGLES_DE_TRAVAIL.md`), outils `outils/graphe.py`, `outils/relecture.py`, `outils/passation.py`.
- Un seul graphe de travail, `label/hyperprompt/graphe.json` (décision de l'auteur) : 28 → 57 sommets.
- Cinq cycles de mesures sur le son (sons de synthèse), puis une mesure indépendante sur deux enregistrements de l'auteur : coupes et insertions 230/230, aucune fausse alerte du test de continuité ; **copies rognées de 0,3 s accusées à tort 19/230** (accepté par l'auteur si c'est annoncé, `br.zone-garantie`).
- Fin de session : beaucoup d'idées de l'auteur, notées « pressenties » avec leurs limites (section 4).
- Huit relectures aléatoires ; sept ont fait un constat (journal `research/relectures/journal.md`), la quatrième aucun.

## 2. Erreurs commises, à ne pas refaire
| Erreur | Leçon |
|---|---|
| Audit des graphes avec des chiffres inventés (une empreinte, un nombre de types) | Tout chiffre vient d'un script lancé dans la session. Jamais de mémoire. |
| Hypothèse écrite trop affirmative, texte dépassé laissé dans le graphe (relectures 1 et 2) | Après chaque mesure, relire le sommet entier, pas seulement le champ modifié. |
| `br.trad` testé sur un cas synthétique trop facile | Dire avant l'essai quelle décision il éclaire ; tester tôt sur des perturbations réelles. |
| « Le tatoueur n'existe pas encore » alors que `fractal_wm.py` est un prototype (relecture 6) | Chercher dans tout le dépôt (`git ls-files`, recherche de mots) avant d'affirmer qu'une chose manque. |
| Objection trop forte sur les bords courbes (l'auteur a montré qu'un changement de coordonnées suffit) | Chercher d'abord la construction qui rend l'idée possible, puis seulement ses limites. |
| « Trad serait l'arme du faussaire » présenté comme un argument | Principe de Kerckhoffs : un objet mathématique ne protège rien par son secret ; seule la clé compte. |
| « Des métadonnées à part ne bougent pas quand on modifie la vidéo » | Faux si elles dépendent des pixels de l'original (rapports, différences) : l'auteur avait raison. |
| Chemin de fichier inexact recopié dans deux documents | Vérifier chaque chemin cité avec `ls` ou `git ls-files`. |

**Ne jamais être complaisant** (demande explicite de l'auteur) : dire clairement où il a raison et où ça coince, avec la raison. Il préfère être corrigé.

## 3. Ce qui marche
- Une mesure = un script dans `label/`, un fichier de résultats, des témoins (permutation de clés ou de sons entiers, cas synthétique où l'on connaît la réponse).
- `outils/graphe.py verifier` après chaque modification du graphe.
- Relectures aléatoires : elles trouvent de vraies erreurs. Proposer les corrections, ne pas les appliquer hors du travail en cours sans accord.
- Séparer faits, hypothèses, mesures et décisions ; garder les résultats négatifs.
- Avant chaque publication : une phrase sur ce qui va se passer, le risque, si on peut revenir en arrière ; un accord = une action.
- Sous Windows : lancer Python avec `-X utf8` (sinon erreurs d'encodage) ; les calculs lourds prennent du temps (5 clés × 46 extraits = 55 min sur 16 cœurs).

## 4. Mélanger les idées : la carte en couches
Toutes les idées de l'auteur sont des **couches** qui se cumulent ; chacune couvre un cas où une autre échoue.

| Couche | Rôle | Sommets du graphe |
|---|---|---|
| Adressage de Cantor secret | où lire ou écrire | `mod.adressage`, `br.bords-courbes` (paraboles), `br.partition-par-fichier` |
| Empreinte + registre signé (existe) | reconnaître une copie, sans toucher au fichier | `mod.empreinte`, `mod.registre`, `br.cles-multiples`, `br.vote-cles` |
| Pseudo-tatouage signé | rendre une retouche visible, même à l'œil nu | `br.scene-parallele`, `br.code-fractal-signe` |
| Vrai tatouage | retrouver le certificat sans métadonnées | `mod.tatoueur`, `mod.lecteur-tatouage` |
| Se passer de confiance | vérifier sans croire l'éditeur | `br.sans-confiance` (journal public, VRF, extracteur flou, client qui garde des données) |
| Garantie au client | ne pas accuser à tort ; trois verdicts | `br.zone-garantie` |
| Modules de maths pures | outils communs à toutes les couches | `research/MODULES_MATH.md` |

Ordre imposé quand on cumule : tatouer d'abord, puis calculer et signer l'empreinte ou le pseudo-tatouage sur le fichier tatoué.

## 5. Matériel disponible dans le dépôt public
Les sons de test (`label/sons_test/`) et les voix de l'auteur ne sont **pas** dans le dépôt. Une instance dans le cloud doit fabriquer son propre matériel : signaux synthétiques **difficiles**, images ou sons libres de droits (noter la source et la licence). Ne jamais ajouter de sonneries Microsoft ni d'enregistrement personnel.
