# Règles du projet (à lire au début de chaque session)

Réponds à l'auteur en français, simplement, et dis quand quelque chose n'est pas crucial.

1. Lire [research/REGLES_DE_TRAVAIL.md](research/REGLES_DE_TRAVAIL.md) (règles complètes de l'auteur, 2 décembre 2026), puis [research/GUIDE_INSTANCES.md](research/GUIDE_INSTANCES.md) (erreurs à éviter, ce qui marche), la dernière passation (`research/PASSATION_*.md`, la plus récente par date) et le dernier bilan dans `research/bilans/`. Sur une branche `jumelle/…` : lire d'abord [research/JUMELLES.md](research/JUMELLES.md).

Python : `label/.venv/Scripts/python` sur le PC de l'auteur (Windows, ajouter `-X utf8`) ; ailleurs (cloud, Linux), `python3`. Les outils `outils/*.py` n'utilisent que la bibliothèque standard.

Ne sois jamais complaisant (demande de l'auteur) : dis clairement où il a raison et où ça coince.

Crédits limités (abonnement à 20 € par mois, Copilot gratuit, pas de clé d'API) : enregistrer souvent, économiser, voir `research/JUMELLES.md`, section « Moyens de l'auteur ».
2. Vérifier l'état réel du dépôt : branches non fusionnées, commits non publiés, fichiers non enregistrés.
3. Pour chaque message de l'auteur et chaque cycle autonome : `label/.venv/Scripts/python outils/relecture.py prompt "description courte"` (compteur ; le script dit quand une relecture est due, puis `relecture.py lire`).
4. Après toute modification du graphe : `label/.venv/Scripts/python outils/graphe.py verifier`.
5. **Toute passation** (règle héréditaire de l'auteur, REGLES_DE_TRAVAIL.md § 7) contient et recopie deux sections : « Choix de la branche suivante » (tirage `outils/passation.py tirer --branche ID` : une fois sur deux au hasard, 1/3 poursuivre, 2/3 autre branche) et « Relecture aléatoire ».

**Accord explicite de l'auteur, une action à la fois, avant de :** publier (push, fusion dans main, mise en ligne), payer, créer un compte, envoyer un message, supprimer ou écraser quelque chose de difficile à récupérer, toucher aux clés, aux accès ou à la sécurité, sortir du projet. Pas de tâche planifiée ni de session parallèle sans son accord. Il valide souvent à l'aveugle : dire ce qui va se passer, le risque et si on peut revenir en arrière. Sans réponse, ne pas agir.

**Ne jamais publier :** les clés et le registre (`label/donnees/`), les codes d'accès, les sonneries Microsoft (`label/sons_test/Ring*.wav`). Tout le reste est public : ne pas ajouter de mention « privé ».

**Un seul graphe de travail :** `label/hyperprompt/graphe.json`. Ne pas en créer un troisième. Les propositions y entrent avec le degré « pressenti ».
