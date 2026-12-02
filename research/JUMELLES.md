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
3. Dans les deux, coller **la même phrase** :

   > Lis research/JUMELLES.md puis suis CLAUDE.md (ou AGENTS.md). Travaille seulement sur ta branche jumelle et pousse tes résultats sur elle.

4. Pour comparer : sur GitHub, page « Compare », `jumelle/claude-2026-12-02...jumelle/chatgpt-2026-12-02`, ou demander à une troisième session de lire les deux fichiers `research/jumelles/COMPTE_RENDU_*.md`.

Le nom exact des menus peut changer selon les versions des deux services : il faut seulement choisir le dépôt et la branche.

## Règles pour chaque instance jumelle
1. **Indépendance.** Ne pas lire l'autre branche jumelle, ni ses commits, ni ses résultats, tant que l'auteur n'a pas demandé la comparaison.
2. **Sa branche seulement.** Travailler et pousser uniquement sur sa propre branche jumelle. Ne jamais pousser sur `main`, sur `exploration/hyperprompts-cantor` ni sur l'autre jumelle. Pousser sur sa propre branche jumelle est autorisé par l'auteur pour ce travail ; tout le reste de `REGLES_DE_TRAVAIL.md` § 2 s'applique.
3. **Mêmes règles que tout le projet** : `research/REGLES_DE_TRAVAIL.md` (graphe unique, degrés, sommes directes, relectures aléatoires, passations héréditaires), `research/GUIDE_INSTANCES.md`.
4. **Python** : `python outils/...` (ou `python3`). Les outils `outils/*.py` n'utilisent que la bibliothèque standard. Les expériences demandent `pip install -r label/requirements.txt` plus `scikit-image matplotlib`.
5. **Matériel** : les sons de test et les voix de l'auteur ne sont pas dans le dépôt. Fabriquer des signaux synthétiques difficiles ou utiliser des données libres de droits (noter source et licence).
6. **Compte rendu** : à la fin, écrire `research/jumelles/COMPTE_RENDU_<agent>.md` : ce qui a été fait, résultats même négatifs, branches du graphe touchées, relectures faites, erreurs commises, ce qui reste incertain. Puis une passation (sections héréditaires comprises).

## Premier cycle commun proposé (pour pouvoir comparer)
Tirage de la passation du soir : **choix libre**. Pour que la comparaison ait un sens, les deux instances sont invitées à commencer par la même tâche :

> **`br.code-fractal-signe`, étape p1**, en s'appuyant sur un module de maths pures (`research/MODULES_MATH.md`) : sur quelques images libres de droits, calculer un code fractal (bloc → bloc source, transformation, contraste, luminosité), puis l'erreur de collage par bloc après (a) compression JPEG, (b) décalage d'un pixel, (c) retouche locale. Dire avant l'essai quelle décision il éclaire. La retouche ressort-elle nettement au-dessus de la compression ?

Une instance peut s'en écarter : elle note pourquoi, et cet écart est lui-même un résultat de la comparaison. Ensuite, au plus 5 cycles, puis un bilan court, comme le veulent les règles.
