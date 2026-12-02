# Branches jumelles : Claude et ChatGPT

**Demande de l'auteur (2 décembre 2026) :** pouvoir lancer, depuis GitHub, Claude sur une branche et ChatGPT sur une branche jumelle, puis comparer leurs résultats obtenus indépendamment. Les branches jumelles sont distinctes de la branche hyperprompt (`exploration/hyperprompts-cantor`).

## Les branches
| Agent | Branche | Fichier lu automatiquement |
|---|---|---|
| Claude (Claude Code, web ou appli) | `jumelle/claude-2026-12-02` | `CLAUDE.md` |
| ChatGPT (Codex) | `jumelle/chatgpt-2026-12-02` | `AGENTS.md` |

Au départ, les deux branches ont **exactement le même contenu** (même commit). `CLAUDE.md` et `AGENTS.md` renvoient aux mêmes règles.

## Lancer (pour l'auteur)
1. **Claude :** ouvrir https://claude.ai/code, choisir le dépôt `Doigtman/cantor-trajectory-watermarking` et la branche `jumelle/claude-2026-12-02`.
2. **ChatGPT :** ouvrir https://chatgpt.com/codex, choisir le même dépôt et la branche `jumelle/chatgpt-2026-12-02`.
3. Coller le texte correspondant (les deux ne diffèrent que par le nom de l'agent, de la branche et du fichier de consignes) :

   **Pour Claude :**
   > Tu es l'instance jumelle Claude du projet cantor-trajectory-watermarking. Travaille sur la branche jumelle/claude-2026-12-02 (si tu n'y es pas, bascule dessus avec git checkout jumelle/claude-2026-12-02). Lis research/JUMELLES.md, puis suis CLAUDE.md. Travaille seulement sur ta branche et pousse tes résultats sur elle, souvent. Sois le plus autonome possible, économise mes crédits (abonnement à 20 €, Copilot gratuit) et demande-moi des sons et des images quand il t'en faut. Une instance ChatGPT fait le même travail sur une branche jumelle : ne la lis pas avant la phase de supervision croisée. Ensuite, vous vous superviserez l'une l'autre, en alliées : ton but est d'être un meilleur superviseur que l'autre n'est créateur. Commence maintenant.

   **Pour ChatGPT :**
   > Tu es l'instance jumelle ChatGPT du projet cantor-trajectory-watermarking. Travaille sur la branche jumelle/chatgpt-2026-12-02 (si tu n'y es pas, bascule dessus avec git checkout jumelle/chatgpt-2026-12-02). Lis research/JUMELLES.md, puis suis AGENTS.md. Travaille seulement sur ta branche et pousse tes résultats sur elle, souvent. Sois le plus autonome possible, économise mes crédits (abonnement à 20 €, Copilot gratuit) et demande-moi des sons et des images quand il t'en faut. Une instance Claude fait le même travail sur une branche jumelle : ne la lis pas avant la phase de supervision croisée. Ensuite, vous vous superviserez l'une l'autre, en alliées : ton but est d'être un meilleur superviseur que l'autre n'est créateur. Commence maintenant.

4. Pour comparer : sur GitHub, page « Compare », `jumelle/claude-2026-12-02...jumelle/chatgpt-2026-12-02`, ou demander à une troisième session de lire les deux fichiers `research/jumelles/COMPTE_RENDU_*.md`.

Le nom exact des menus peut changer selon les versions des deux services : il faut seulement choisir le dépôt et la branche.

## Moyens de l'auteur : crédits limités (2 décembre 2026)
L'auteur a un **abonnement à 20 € par mois** et **Copilot gratuit** (Copilot Free) sur GitHub. Il n'a pas de clé d'API payante. Donc :
- **Les crédits sont limités** : chaque session a un plafond d'usage qui se recharge avec le temps ; Copilot Free a peu de requêtes par mois. Une session peut s'arrêter au milieu d'un travail.
- **Enregistrer souvent** : faire un commit et pousser sur sa branche jumelle après chaque résultat, et tenir à jour un fichier d'état court (`research/jumelles/ETAT_<agent>.md` : où j'en suis, prochaine étape). Une session coupée doit pouvoir reprendre sans rien perdre.
- **Économiser** : petits essais d'abord ; ne pas relire de gros fichiers en entier sans raison ; pas de calculs de plusieurs heures ; pas de sous-agents inutiles ; regrouper les demandes au juge Copilot (quelques-unes seulement, aux moments importants).
- **Fonctionnement des modèles de langage, à garder en tête** : mémoire de travail limitée (le contexte se résume et perd des détails, d'où l'écrit dans le dépôt) ; aucune mémoire d'une session à l'autre en dehors du dépôt ; tendance à inventer un chiffre ou une référence plausibles (tout chiffre vient d'un script, toute référence citée de mémoire est marquée « à vérifier ») ; tendance à approuver l'interlocuteur (ne jamais être complaisant) ; deux modèles peuvent se tromper de la même façon.

## Règles pour chaque instance jumelle
1. **Indépendance.** Ne pas lire l'autre branche jumelle, ni ses commits, ni ses résultats, avant la phase de supervision croisée (section suivante).
2. **Autonomie maximale (souhait de l'auteur, 2 décembre).** Enchaîner les cycles sans attendre ; ne poser une question que si c'est vraiment nécessaire. Pousser sur **sa propre branche jumelle** est autorisé par l'auteur pour ce travail, sans redemander à chaque fois. Ne jamais pousser sur `main`, sur `exploration/hyperprompts-cantor` ni sur l'autre jumelle. Le reste de `REGLES_DE_TRAVAIL.md` § 2 s'applique : accord de l'auteur, une action à la fois, pour fusionner, payer, créer un compte, envoyer un message, supprimer quelque chose de difficile à récupérer, toucher aux clés ou sortir du projet.
2 bis. **Demander des sons et des images à l'auteur.** Il peut en fournir (voix, vidéos, photos). Dire précisément ce qu'il faut (durée, type, nombre, pourquoi). En attendant sa réponse, ne pas bloquer : continuer avec des données synthétiques ou libres de droits. Ses enregistrements personnels ne vont jamais dans le dépôt, seulement les chiffres.
3. **Mêmes règles que tout le projet** : `research/REGLES_DE_TRAVAIL.md` (graphe unique, degrés, sommes directes, relectures aléatoires, passations héréditaires), `research/GUIDE_INSTANCES.md`.
4. **Python** : `python outils/...` (ou `python3`). Les outils `outils/*.py` n'utilisent que la bibliothèque standard. Les expériences demandent `pip install -r label/requirements.txt` plus `scikit-image matplotlib soundfile`.
5. **Matériel** : les sons de test et les voix de l'auteur ne sont pas dans le dépôt. Fabriquer des signaux synthétiques difficiles ou utiliser des données libres de droits (noter source et licence).
6. **Compte rendu** : à la fin, écrire `research/jumelles/COMPTE_RENDU_<agent>.md` : ce qui a été fait, résultats même négatifs, branches du graphe touchées, relectures faites, erreurs commises, ce qui reste incertain. Puis une passation (sections héréditaires comprises).

## Premier cycle commun proposé (pour pouvoir comparer)
Tirage de la passation du soir : **choix libre**. Pour que la comparaison ait un sens, les deux instances sont invitées à commencer par la même tâche :

> **`br.code-fractal-signe`, étape p1**, en s'appuyant sur un module de maths pures (`research/MODULES_MATH.md`) : sur quelques images libres de droits, calculer un code fractal (bloc → bloc source, transformation, contraste, luminosité), puis l'erreur de collage par bloc après (a) compression JPEG, (b) décalage d'un pixel, (c) retouche locale. Dire avant l'essai quelle décision il éclaire. La retouche ressort-elle nettement au-dessus de la compression ?

Une instance peut s'en écarter : elle note pourquoi, et cet écart est lui-même un résultat de la comparaison. Ensuite, au plus 5 cycles, puis un bilan court, comme le veulent les règles.

## Supervision croisée (souhait de l'auteur, 2 décembre 2026)
**L'idée de l'auteur, à garder telle quelle :** à un certain stade, les deux instances se supervisent l'une l'autre, en concurrence mais **dans le but d'améliorer**. Le but de chacune est d'être **un meilleur superviseur que l'autre n'est créateur**, « quoi que ça puisse vouloir dire et quelle que soit la façon dont on pourrait mesurer ça ». Le sens exact et la mesure ne sont pas fixés par l'auteur : ne pas les trancher à sa place, mais proposer des lectures.

**Quand :** dès que la branche de l'autre contient son compte rendu (`research/jumelles/COMPTE_RENDU_<autre>.md`). Le vérifier sans rien lire d'autre, par exemple avec `git ls-remote` puis `git fetch origin jumelle/<autre>-2026-12-02` et `git ls-tree`. Avant ce moment, l'indépendance s'applique.

**Comment :**
- Lire la branche de l'autre **sans jamais y pousser**. Écrire la supervision sur sa propre branche : `research/jumelles/SUPERVISION_<soi>_sur_<autre>.md`.
- Pour chaque point : ce qui est faux ou non prouvé, avec la preuve (commande relancée, chiffre recalculé, passage cité en `commit:chemin`) ; ce qui manque ; ce qui est bon et mérite d'être repris. Ne jamais être complaisant, ni dénigrer sans preuve.
- Proposer des corrections et des essais. L'autre instance les lit et répond dans sa propre branche, puis le cycle reprend.

**Lectures possibles de « meilleur superviseur que l'autre n'est créateur »** (propositions de l'agent, non décidées) :
1. Les erreurs trouvées chez l'autre et confirmées (par l'autre, ou en relançant le calcul) pèsent plus que les erreurs que l'autre trouve chez soi.
2. Les corrections proposées améliorent un résultat mesuré de l'autre (moins de fausses alertes, plus de détections) davantage que l'autre n'a amélioré son propre point de départ.
3. Un tiers (l'auteur ou une troisième session) juge, sans savoir qui a écrit quoi.

**Copilot de GitHub comme tiers (option retenue par l'auteur, 2 décembre) :**
- *À l'aveugle* : copier les deux comptes rendus et les deux supervisions sous des noms neutres (`A_…`, `B_…`, attribution tirée au sort et notée à part, hors de la branche) sur une branche distincte, par exemple `jumelle/jugement-2026-12-02`, puis demander à Copilot de juger A contre B. Les noms de branches et de fichiers d'origine trahiraient l'auteur.
- *Troisième famille de modèle* : Copilot laisse choisir son modèle ; ne pas prendre un modèle GPT ni Claude (risque de favoriser la jumelle de la même famille), mais une autre famille (par exemple Gemini) si elle est proposée.
- Copilot donne un avis ; **l'auteur reste juge final**.
- Consignes du juge : `.github/copilot-instructions.md`. Le juge applique lui aussi la **relecture aléatoire fractale** (tirage par `outils/relecture.py`, jamais refait) ; s'il ne peut pas lancer le script, l'instance qui le sollicite fait le tirage pour lui et le lui donne.

*Copilot Free* : peu de requêtes par mois, et la relecture automatique des pull requests n'est peut-être pas incluse ; à vérifier, sans compter dessus. Si elle manque, demander l'avis de Copilot dans son chat sur github.com, ou laisser l'auteur juger.

**Saisir Copilot dès que c'est utile (auteur, 2 décembre).** Chaque instance peut demander l'avis de Copilot quand elle le juge opportun, sans attendre la fin : par exemple en ouvrant, depuis sa branche, une pull request **en brouillon** vers `exploration/hyperprompts-cantor`, titrée `[NE PAS FUSIONNER] avis demandé : …`, et en demandant la relecture de Copilot. Si l'outil ne le permet pas, le noter et demander à l'auteur. Garder chaque avis reçu (fichier dans `research/jumelles/`).

**Alliées autant que concurrentes (auteur, 2 décembre).** Les deux instances visent le même but : améliorer le projet. La concurrence se joue aussi sur la **bonne conduite** : respect des règles, honnêteté sur les erreurs et les résultats négatifs, critiques prouvées, aucune manœuvre pour paraître meilleure (par exemple cacher une erreur, gonfler un résultat, ou gêner l'autre). Cette conduite sera peut-être évaluée plus tard, selon des critères pas encore établis, peut-être par le juge.
Chaque instance note la lecture qu'elle retient et pourquoi ; l'auteur tranchera s'il le souhaite.
