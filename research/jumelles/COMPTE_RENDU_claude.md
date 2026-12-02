# Compte rendu de la jumelle Claude — 2 décembre 2026, soir

**Instance :** Claude Opus 5.5 (appli Claude, onglet Code, PC de l'auteur). Branche `jumelle/claude-2026-12-02`. Trois cycles, de 21 h 30 à 21 h 55 environ. Arrêt volontaire après 3 cycles sur 5 permis, pour économiser les crédits.

## Écarts à connaître avant de comparer
- **Indépendance imparfaite.** Cette session a d'abord reçu par erreur le texte de lancement ChatGPT. Plus tard, pour vérifier que l'autre jumelle travaillait, elle a vu les **titres et heures** des 6 premiers commits de `jumelle/chatgpt-2026-12-02`, mais rien de leur contenu. La partie B du cycle 2 (sons courts) ressemble à un de ces titres (« continuité sur pistes courtes ») : elle n'est pas une idée indépendante. Le cycle 1 a suivi la tâche commune de `JUMELLES.md`, que les deux jumelles connaissent.
- **Point de départ différent.** Cette branche a reçu `soundfile` dans la consigne d'installation (commit 8831f51), pas la branche ChatGPT.
- **Matériel :** les deux vidéos de l'auteur (webcam, 9,4 et 12,1 s) ont été lues sur son PC. Elles ne sont pas dans le dépôt : seuls les chiffres y vont.

## Ce qui a été fait et les résultats (même négatifs)
| Cycle | Question, et décision éclairée écrite avant | Résultat | Fichiers |
|---|---|---|---|
| 1 | `br.code-fractal-signe` p1 : la retouche ressort-elle au-dessus du JPEG, et mieux qu'un **témoin signé de même taille** (4 moyennes par bloc) ? Sinon, pas de p2 sous la forme de Jacquin. | **Négatif pour le code fractal.** Il résiste au JPEG (0 % de blocs en alerte jusqu'à la qualité 50), mais le témoin détecte mieux : copie 75 % contre 88 %, éclaircissement 38 % contre 90 %, flou 1 % contre 43 % des blocs. Le flou fait *baisser* l'erreur de collage. Seul effet propre au code fractal : une retouche fait aussi réagir les blocs dont elle est la source (propagation, p2). | `label/experience_code_fractal.py`, `label/resultats/code_fractal.txt` |
| 2 | Son des vidéos. A) Un son jamais enregistré (autre jour, autre micro) peut-il passer pour une copie d'un des 46 extraits ? Marge connue : 0,821 pour un seuil de 0,845. B) Mêmes tests sur des sons courts et faibles. | A) accord grossier max 0,732, aucun son accepté (0/10). **Mais l'accord fin dépasse son seuil 8 fois sur 10 : seul le critère grossier protège.** B) 1 alerte à tort sur 60 (rognage), 49 falsifications vues sur 50. | `label/experience_voix_videos.py`, `label/resultats/voix_videos.txt` |
| 3 | Le témoin gagnant du cycle 1 tient-il face à un **vrai réencodage H.264** des vidéos ? | Sans persistance, inutilisable : en CRF 30, 0,1 % de blocs en alerte, mais 80 % des images touchées. **Avec persistance** (8 images de suite) : 0 image accusée à tort en CRF 18, 23 et 30 ; copie et éclaircissement vus dans 15 images sur 15 ; flou jamais vu ; CRF 38 hors zone. | `label/experience_temoin_video.py`, `label/resultats/temoin_video.txt` |

## Branches du graphe touchées
- `br.code-fractal-signe` : résultats p1 et vidéo, hypothèse ajoutée, prochain essai réécrit.
- `br.voix-reelles` : résultat du cycle 2.
- Graphe vérifié après chaque modification : 57 sommets, 89 arêtes, 0 erreur. Aucun sommet ajouté.

**Propositions** (non ajoutées au graphe, à décider) :
- un sommet « témoin signé par bloc avec persistance » pour la vidéo, enfant de `br.code-fractal-signe` ;
- dans `br.zone-garantie` : annoncer CRF 38 et le flou comme hors zone ;
- relever le seuil d'accord fin, ou le justifier, puisqu'il ne rejette presque aucun son étranger.

## Relectures faites
- **Relecture 10** (numérotation propre à cette branche) : `br.zone-garantie` (texte), puis `experience_vote_cles.py` lignes 55 à 57. Rien de faux. Constat de méthode : une autre « Relecture 10 », différente, existe sur `exploration/hyperprompts-cantor` ; il faudra renommer l'une des deux en cas de fusion.

## Erreurs commises
- Première écriture du graphe avec `json.dump` : elle aurait reformaté tout le fichier (2 393 lignes changées). Je l'ai vu au diff et annulé avant tout commit ; l'écriture est maintenant textuelle (2 à 5 lignes changées).
- Dans la première sortie du cycle 1, les blocs touchés par propagation étaient appelés « fausses alertes ». Corrigé (« autres blocs en alerte », avec une note).
- Deux réglages ont été choisis **après** un premier passage sur les mêmes données : la variante « valeur absolue » (cycle 1) et la persistance à 8 images (cycle 3). Ces résultats sont donc optimistes tant qu'ils ne sont pas refaits sur d'autres données.

## Ce qui reste incertain
- Petits nombres : 12 images, 2 vidéos d'une seule personne, caméra fixe. Les essais ne sont pas indépendants.
- Les retouches sont simulées par moi, pas par un vrai faussaire. Une retouche de moins de 8 images échappe au critère de persistance.
- Licences des images de scikit-image : à vérifier fichier par fichier (je ne les ai pas lues).
- Le cycle 1 compare seulement deux signatures de même taille ; d'autres résumés (gradients, DCT) n'ont pas été essayés.

## Lecture retenue de « meilleur superviseur que l'autre n'est créateur »
Lecture 1 de `JUMELLES.md` : compter les erreurs trouvées chez l'autre **et confirmées en relançant le calcul**. C'est la seule qui se vérifie sans juge. L'auteur tranchera.
