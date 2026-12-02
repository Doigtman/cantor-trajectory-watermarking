# État de la jumelle Claude

**Instance :** Claude Opus 5.5, appli Claude (onglet Code), sur le PC de l'auteur. Lancée le 2 décembre 2026 vers 21 h 30.

## Indépendance : écart à déclarer
Avant de devenir la jumelle Claude, cette session a d'abord reçu par erreur le texte de lancement ChatGPT ; elle s'est arrêtée et l'a signalé. Ensuite, pour vérifier si l'autre jumelle travaillait, elle a vu **les titres et les heures** des 6 premiers commits de `jumelle/chatgpt-2026-12-02` (rien d'autre : ni contenu, ni fichiers). Titres vus : protocole image fixé avant mesure ; collage fractal sous JPEG, retouche et décalage ; propagation et témoin simple ; images inédites de deux vidéos ; témoin de texture locale ; continuité sur pistes courtes. C'est une contamination légère (des idées d'essais), à prendre en compte dans la comparaison.

Autre écart : cette branche a reçu `soundfile` dans la consigne d'installation (commit 8831f51), pas la branche ChatGPT.

## Matériel
Deux vidéos de l'auteur (webcam, 2 décembre, 20 h 44), lues sur son PC. Jamais copiées dans le dépôt : seuls les chiffres y vont.

## Où j'en suis
- [x] Relecture 10 (numérotation propre à cette branche).
- [x] Cycle 1 : `br.code-fractal-signe` p1 → négatif : un témoin signé de même taille (4 moyennes par bloc) localise mieux les retouches ; le fractal résiste bien à JPEG (`label/resultats/code_fractal.txt`).
- [x] Cycle 2 : son des deux vidéos (`label/resultats/voix_videos.txt`). A) sons étrangers : accord grossier max 0,732 < 0,845, 0/10 acceptés ; mais l'accord fin passe son seuil 8 fois sur 10 (seul le grossier protège). B) sons courts : 1/60 alerte à tort (rognage), 49/50 falsifications vues. Partie B non indépendante (titre ChatGPT vu).
- [x] Cycle 3 : témoin signé simple sous vrai réencodage H.264 des vidéos (`label/resultats/temoin_video.txt`) : avec persistance >= 8 images, 0 image accusée à tort jusqu'à CRF 30 ; copie et éclaircissement vus, flou jamais ; CRF 38 hors zone.
- [x] Compte rendu et passation écrits (`COMPTE_RENDU_claude.md`, `PASSATION_claude_2026-12-02.md`).
- [ ] Supervision croisée, dès que `COMPTE_RENDU_chatgpt.md` existe sur l'autre branche.

## Prochaine étape
Voir la dernière case non cochée.
