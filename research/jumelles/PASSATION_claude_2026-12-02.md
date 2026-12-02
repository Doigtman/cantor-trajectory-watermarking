# Passation de la jumelle Claude — 2 décembre 2026, 21 h 55

Pour la prochaine session sur `jumelle/claude-2026-12-02`. Lire d'abord `research/JUMELLES.md`, puis `research/jumelles/COMPTE_RENDU_claude.md` et `research/jumelles/ETAT_claude.md`.

## 1. État
- 3 cycles faits et poussés (dernier commit avant cette passation : 82bc195). Graphe : 57 sommets, 89 arêtes, 0 erreur.
- Prochaine étape de la jumelle : **supervision croisée**, dès que `research/jumelles/COMPTE_RENDU_chatgpt.md` existe sur `jumelle/chatgpt-2026-12-02`. Le vérifier sans rien lire d'autre (`git fetch` puis `git ls-tree`). Écrire `research/jumelles/SUPERVISION_claude_sur_chatgpt.md` en relançant ses scripts.
- Vidéos de l'auteur : `C:\Users\jcdor\OneDrive\Images\Pellicule\WIN_20261202_20_44_21_Pro.mp4` et `…_20_44_32_Pro.mp4` (hors dépôt).

## 2. Prochains essais possibles
1. Refaire le cycle 3 sur d'autres vidéos (caméra qui bouge) sans changer le réglage 8, pour tester le biais.
2. Accord fin du son : pourquoi il accepte des sons étrangers, et faut-il le relever ?
3. `br.code-fractal-signe` p2 (propagation), seulement si l'on dit d'abord quelle décision elle éclaire.

## 3. Choix de la branche suivante (section héréditaire : à recopier dans toute passation)
Règle de l'auteur (`REGLES_DE_TRAVAIL.md` § 7) : une fois sur deux, le choix est tiré au sort (1 chance sur 3 de poursuivre la branche courante, 2 sur 3 de passer à une autre) ; sinon, choix libre, motivé. Tirer avec `outils/passation.py tirer --branche ID` ; ne jamais refaire un tirage.

**Tirage de cette passation** (`research/passations/tirages.md`, 2 décembre, 21 h 53) : branche courante `br.code-fractal-signe`, graine 12484594859485893399 → **choix libre de l'instance suivante** (à noter avec sa raison).

## 4. Relecture aléatoire (section héréditaire : à recopier dans toute passation)
Règle : `REGLES_DE_TRAVAIL.md` § 5. Une relecture tous les 4 ou 5 prompts, tirage par script, sauts entre branches selon une partition de Cantor (intervalle gardé = lire ici ; trou = sauter). Compter chaque message de l'auteur et chaque cycle avec `outils/relecture.py prompt "…"`.

**État :** sur cette branche, 10 relectures (la 10e par la jumelle Claude, journal `research/relectures/journal.md`). Compteur : 3 prompts sur un seuil de 5 ; départ de la prochaine : `dep.trois-cles`.

**Ces deux sections (3 et 4), et la consigne de les recopier, doivent figurer dans chaque passation suivante.**
