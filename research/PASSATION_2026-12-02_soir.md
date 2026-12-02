# Passation de session — 2 décembre 2026, soir

Pour l'instance suivante, **et pour les deux instances jumelles** (Claude et ChatGPT, voir `research/JUMELLES.md`). Remplace la passation du matin (`PASSATION_2026-12-02.md`), qui reste valable pour le détail des mesures.

Ordre de lecture : `CLAUDE.md` (ou `AGENTS.md`), `research/REGLES_DE_TRAVAIL.md`, **`research/GUIDE_INSTANCES.md`** (erreurs à éviter, ce qui marche, carte des idées), ce fichier, `research/MODULES_MATH.md`, puis la passation du matin et `research/bilans/2026-12-02.md` si besoin.

## 1. État du dépôt
- Branche de travail : `exploration/hyperprompts-cantor`, publiée ; pull request n° 7 vers `main`, ouverte, **non fusionnée** (décision de l'auteur).
- Branches jumelles créées à partir d'elle : `jumelle/claude-2026-12-02` et `jumelle/chatgpt-2026-12-02` (contenu identique au départ).
- Graphe `label/hyperprompt/graphe.json` : 57 sommets, 89 arêtes, 0 erreur (`outils/graphe.py verifier`).

## 2. Décisions de l'auteur ajoutées ce soir
- Rognage : des fausses alertes limitées au rognage sont acceptables **si on le dit honnêtement** au client ; un client qui garde son original peut toujours prouver (`br.zone-garantie`).
- Moyens proportionnels au succès : « si les gens paient un peu, ça suffit à les protéger » (`eco.abonnements-serveurs`).
- Trad n'est pas « l'arme du faussaire » : objet mathématique, constructible par n'importe qui (Kerckhoffs).
- Les instances suivantes **doivent pouvoir tirer parti des modules de maths pures** : trad et ses deux homologues, le lecteur de tatouage et l'évaluateur de partition (`research/MODULES_MATH.md`).
- Mélanger toutes les idées (carte en couches : `GUIDE_INSTANCES.md` § 4).
- Comparer Claude et ChatGPT sur des branches jumelles distinctes de la branche hyperprompt (`research/JUMELLES.md`). Les jumelles sont le plus autonomes possible, demandent à l'auteur des sons et des images, puis se supervisent l'une l'autre : le but de chacune est d'être un meilleur superviseur que l'autre n'est créateur (sens et mesure non fixés par l'auteur).

## 3. Branches nouvelles (toutes « pressenties »)
`br.cles-multiples`, `br.sans-confiance`, `br.partition-par-fichier`, `br.bords-courbes`, `br.zone-garantie`, `br.scene-parallele`, `br.code-fractal-signe` ; modules `mod.lecteur-tatouage`, `mod.evaluateur-partition` ; dépendance `dep.modules-math` (statut « inconnu ») ; terme `terme.client`.

## 4. Prochaines actions conseillées (sans priorité imposée)
1. `br.code-fractal-signe` p1 : erreur de collage par bloc sous un code fractal signé ; compression contre retouche locale, sur images libres de droits. Pur Python, aucune donnée privée.
2. Modules de maths pures : refaire trad avec des cas **difficiles**, puis écrire l'évaluateur de partition.
3. `br.zone-garantie` p0 : écrire la zone de garantie (rognage exclu et annoncé tant qu'il n'est pas corrigé).
4. `br.cles-multiples` : vote pour k = 3, 5, 7, 9 clés avec les données déjà calculées (demande les sons de test, absents du dépôt public).

## 5. Choix de la branche suivante (section héréditaire : à recopier dans toute passation)
Règle de l'auteur (`REGLES_DE_TRAVAIL.md` § 7) : une fois sur deux, le choix est tiré au sort (1 chance sur 3 de poursuivre la branche courante, 2 sur 3 de passer à une autre) ; sinon, choix libre, motivé. Tirer avec `outils/passation.py tirer --branche ID` ; ne jamais refaire un tirage.

**Tirage de cette passation** (`research/passations/tirages.md`, 2 décembre, 18 h 33) : branche courante `br.code-fractal-signe` (dernière branche travaillée ce soir), graine 4190745592381316397 → **choix libre de l'instance suivante**. Ce tirage est nouveau parce que la passation est nouvelle ; celui du matin (`br.voix-reelles`, graine 9671100325029470454, choix libre aussi) valait pour la passation du matin. Proposition non contraignante : l'action 1 de la section 4. Pour les jumelles : voir `research/JUMELLES.md` (premier cycle commun proposé, pour pouvoir comparer).

## 6. Relecture aléatoire (section héréditaire : à recopier dans toute passation)
Règle : `REGLES_DE_TRAVAIL.md` § 5. Une relecture tous les 4 ou 5 prompts, tirage par script, sauts entre branches selon une partition de Cantor (intervalle gardé = lire ici ; trou = sauter). Compter chaque message de l'auteur et chaque cycle avec `outils/relecture.py prompt "…"`.

**État en fin de session :** 8 relectures faites (journal `research/relectures/journal.md`) ; sept ont fait un constat. Compteur : voir `research/relectures/etat.json` (seuil courant 5) ; le départ de la prochaine est `terme.client`. Constat de méthode en attente de l'accord de l'auteur : favoriser les passages jamais lus (le passage `moteur.py` l. 7–9 a été tiré deux fois). Chaque branche jumelle a sa propre copie du compteur et du journal : elles divergent, c'est voulu.

**Ces deux sections (5 et 6), et la consigne de les recopier, doivent figurer dans chaque passation suivante.**
