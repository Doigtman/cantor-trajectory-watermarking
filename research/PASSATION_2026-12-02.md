# Passation de session — 2 décembre 2026

> **Remplacée le soir même** par [`PASSATION_2026-12-02_soir.md`](PASSATION_2026-12-02_soir.md). Ce fichier reste valable pour le détail des mesures.

Pour l'instance suivante. À lire d'abord : `CLAUDE.md` (racine), puis `research/REGLES_DE_TRAVAIL.md` (règles de l'auteur), puis ce fichier, puis `research/bilans/2026-12-02.md`.
Faits, hypothèses, mesures et décisions restent séparés ; les résultats négatifs restent.

## 1. Où en est le dépôt
- Branche de travail : `exploration/hyperprompts-cantor`. Elle contient `origin/main`, le commit `3035c90` (coupes et insertions, jamais publié avant cette session) et le travail du 1er décembre qui n'était pas enregistré.
- `appli/lancement-local` et `claude/organisation-publique` sont d'anciennes branches locales, contenues dans la branche de travail. Branches GitHub non fusionnées : voir `research/audits/2026-12-02-comparaison-graphes.md`.
- État de la publication : voir § 6.

## 2. Décisions de l'auteur
- **Un seul graphe de travail : `label/hyperprompt/graphe.json`** (« oui garde celui la », 2 décembre). `hypergraph/` reste dans l'historique Git. Non décidé : reprendre des règles de `hypergraph/` ou convertir ses sommets S0, A1, H1 et P1.
- Publier sur GitHub « dès que résultats concluants ». Chaque publication demande quand même son accord explicite, une action à la fois (règles, § 2).
- Ses enregistrements personnels ne vont pas dans le dépôt : seuls les chiffres y vont (choix de l'agent, conforme à la note `research/brouillons/notes/2026-12-01-architecture-hyperprompt.md`).

## 3. Outils
| Outil | Rôle |
|---|---|
| `outils/graphe.py verifier / afficher ID… -r 1 / citer ID` | contrats du graphe (identifiants, arêtes, branches, dep(s), sommets « dépendance ») |
| `outils/relecture.py prompt / lire / constat / etat` | compteur, relectures selon Cantor, journal `research/relectures/journal.md` |
| `label/dependances.py` | tests de dépendance à deux et à trois (rangs, permutation de clés entières), avec témoins |
| `.claude/launch.json` | appli sur http://127.0.0.1:8011 (le `.bat` de l'auteur utilise le port 8010) |

Compteur des relectures : voir `research/relectures/etat.json` (relecture due quand `prompts_depuis_relecture` atteint `seuil`).

## 4. Mesures du 2 décembre (détails dans le graphe et `label/resultats/`)
Sur les 22 sons de test (voix de synthèse et sonneries, déjà utilisés pour les réglages), bon certificat connu :
- `br.cle-son` : 25 fausses alertes sur 2640 copies authentiques, avec 20 clés nouvelles ; copies rognées 14/440 ; variation entre clés non établie (p = 0,09).
- `br.canaux-son` : sur les copies rognées, les trois canaux sont dépendants deux à deux ; à trois, pas de dépendance détectée après correction.
- `br.vote-cles` : un vote « au moins 2 clés sur 3 » fait passer les fausses alertes de 0,95 % à 0,12 % et les détections de 83,6 % à 86,9 %.
- `br.somme-verdict-son` : fenêtres ⊕ continuité, pas de dépendance détectée ; une fausse alerte de continuité sur 1320 (son court rogné).
- `br.trad` : essai synthétique trop facile ; plus de profondeur n'aide pas.

**Vraies voix de l'auteur (`br.voix-reelles`)** : voir § 5.

## 5. Vraies voix (`br.voix-reelles`) — première mesure indépendante
Deux enregistrements de l'auteur (`OneDrive\Documents\Enregistrements audio\Enregistrement (423).m4a` et `(424).m4a`, 4,6 et 6,7 min), découpés en 46 extraits de 15 s dans `label/sons_test/voix_auteur/` (ignoré par Git, **à ne jamais publier**). Pour les recréer : `ffmpeg -i <fichier> -ac 1 -ar 16000 -f segment -segment_time 15 -c:a pcm_s16le label/sons_test/voix_auteur/a423_%02d.wav` (idem `a424`). Limites inchangées, 5 clés nouvelles, bon certificat connu ; `label/resultats/voix_reelles.txt`.

| | résultat |
|---|---|
| coupes 1,5 s / insertions 1,5 s | **230/230** et **230/230** (test de continuité) |
| fausses alertes du test de continuité | **0/1380** |
| remplacements (même voix) / 1 s muette | 215 et 218 sur 230 / 204 sur 230 |
| fausses alertes, toutes copies authentiques | 24/1380 (1,7 %), toutes du détecteur par fenêtres |
| **copies rognées de 0,3 s** | **19/230 (8,3 %)**, contre 3,2 % sur les sons de synthèse |
| effet de la clé | la clé 0 cause 18 des 24 fausses alertes (p < 0,0001) |
| recherche sans identifiant | bon certificat 1er : 273/276 ; extrait jamais labellisé accepté : 0/46 |

**Lecture.** Résultat concluant : le test de continuité tient sur de vraies voix. Résultat négatif : le détecteur par fenêtres accuse à tort des copies simplement rognées, et beaucoup plus avec certaines clés. La clé réelle de l'appli n'a pas été testée : cela demande de toucher aux clés, donc l'accord de l'auteur. Limites : une seule voix, un seul micro, extraits non indépendants.

## 6. Publication et points à surveiller
- Le 2 décembre, l'auteur a demandé de publier (« je veux du résultat publié »). La branche `exploration/hyperprompts-cantor` est poussée sur GitHub, et l'auteur a ouvert la **pull request n° 7** (https://github.com/Doigtman/cantor-trajectory-watermarking/pull/7), prête à fusionner, **non fusionnée** en fin de session. Fusionner dans `main` reste la décision de l'auteur. Tant que ce n'est pas fait, une session qui part de `main` (par exemple dans le cloud) doit partir de cette branche.
- L'adresse e-mail du commit `3035c90` est déjà publique (`README.md`, `LICENSE-docs.md` et 11 commits de `origin/main`) : l'historique n'a donc pas été réécrit, et les identifiants de commits cités restent valables.
- L'ancienne instance de l'appli (port 8010, lancée le 30/11 à 12 h 48) tourne encore avec l'ancien code ; elle n'a pas été arrêtée.
- Calculs lourds : 16 processus occupent tout le processeur ; l'expérience sur les vraies voix a pris 55 min.

## 7. Prochaines actions conseillées
**Souhait de l'auteur en fin de session (2 décembre) :** passer à un **autre aspect** du projet ; la session suivante choisit elle-même un nœud du graphe (cohérent avec le tirage « choix libre » de la section 8). Les pistes ci-dessous restent disponibles, sans priorité imposée.

1. **Copies rognées** : comprendre pourquoi le détecteur par fenêtres les accuse (piste : `br.canaux-son`, recalage commun). Corriger sans perdre les détections, puis remesurer sur les vraies voix **et** sur d'autres voix, pour ne pas régler sur un seul jeu.
2. `br.qualite-cle` : une clé mauvaise sur un jeu de sons l'est-elle aussi sur un autre ? Puis, avec l'accord de l'auteur, tester la clé réelle de l'appli.
3. `br.vote-cles` : nouvelle version de schéma à trois empreintes, si l'auteur le décide.
4. Demander d'autres voix à l'auteur (autres personnes, autres micros), sans le relancer s'il ne répond pas.
5. `br.montages-bords` : lancer `label/experience_bords.py`.

### Ajouts de fin de session (2 décembre, idées de l'auteur, toutes « pressenties » dans le graphe)
`br.cles-multiples`, `br.sans-confiance` (dont : le **client** garde tout ou partie des données ; `terme.client`), `br.partition-par-fichier` (dont la variante signal + RSA + extracteur flou), `br.bords-courbes` (paraboles à la place des droites). Le tatouage existe en prototype (`fractal_wm.py`, v0.2) mais n'est pas branché sur l'appli `label/`.

### Leçon de méthode (valable pour toutes les branches)
`br.trad` (cycle 1) a été testé sur un cas synthétique trop facile : corrélation presque parfaite jusqu'à 40 % de bruit, donc rien appris d'utile. À faire autrement : tester tout de suite sur des perturbations réelles (compression, vraies voix) et dire avant l'essai quelle décision il doit éclairer. Rappel : un bon « traducteur » (fractale perturbée → partition présumée) servirait à lire un tatouage sans registre. Ce n'est pas un argument contre lui qu'un faussaire puisse s'en servir (correction de l'auteur, 2 décembre) : c'est un objet mathématique, qu'un faussaire peut construire lui-même ; la sécurité ne doit pas reposer sur le secret de l'algorithme (principe de Kerckhoffs). Au contraire, notre propre traducteur mesure la solidité du schéma : s'il retrouve la partition à partir d'un signal labellisé, le schéma est faible, que nous le publiions ou non.

## 8. Choix de la branche suivante (section héréditaire : à recopier dans toute passation)
Règle de l'auteur (`REGLES_DE_TRAVAIL.md` § 7) : une fois sur deux, le choix est tiré au sort (1 chance sur 3 de poursuivre la branche courante, 2 sur 3 de passer à une autre) ; sinon, choix libre, motivé. Tirer avec `outils/passation.py tirer --branche ID` ; ne jamais refaire un tirage.

**Tirage de cette passation** (`research/passations/tirages.md`) : branche courante `br.voix-reelles`, graine 9671100325029470454 → **choix libre de l'instance suivante**. Proposition non contraignante : la piste 1 de la section 7 (copies rognées).

## 9. Relecture aléatoire (section héréditaire : à recopier dans toute passation)
Règle : `REGLES_DE_TRAVAIL.md` § 5. Une relecture tous les 4 ou 5 prompts, tirage par script, sauts entre branches selon une partition de Cantor (intervalle gardé = lire ici ; trou = sauter). Compter chaque message de l'auteur et chaque cycle avec `outils/relecture.py prompt "…"`.

**État en fin de session (2 décembre) :** 4 relectures faites (journal `research/relectures/journal.md`), compteur remis à 0, prochain seuil 5 ; le départ de la prochaine est `br.canaux-son`. Constat de la relecture 3 appliqué (texte de `mod.empreinte` précisé) ; relecture 4 sans constat. Constat de méthode en attente de l'accord de l'auteur : favoriser les passages jamais lus (la relecture 2 a relu le même passage que la relecture 1). La boucle complète est décrite dans `research/brouillons/notes/2026-12-01-architecture-hyperprompt.md` (ajout du 2 décembre).

**Ces deux sections (8 et 9), et la consigne de les recopier, doivent figurer dans chaque passation suivante.**
