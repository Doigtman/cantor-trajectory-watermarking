# Passation de session — 29 novembre 2026

Compte rendu destiné à la prochaine session (humaine ou agent). À lire après `research/ROADMAP.md`.
Règle conservée : faits, hypothèses, mesures et décisions sont séparés ; les résultats négatifs restent.

## 1. Ce qui existe maintenant (dossier `label/`)

Un **prototype d'appli d'authenticité** (« label ») pour photos et sons, sans rien inscrire dans le contenu
(mode 4 du cadre : registre externe + empreinte). Principe :

1. **Labelliser** : l'appli calcule une empreinte hiérarchique du contenu, lue à travers des **produits de
   Cantor secrets** (partitions dérivées d'une clé maîtresse et d'une version de schéma), plus le SHA-256 et la
   date ; le tout est signé Ed25519 et stocké dans un registre SQLite.
2. **Vérifier** une copie (recompressée, redimensionnée, envoyée par messagerie…) : recalage grossier → fin
   (les niveaux grossiers de la fractale recalent avant la lecture fine), puis décision :
   *authentique* / *retouche détectée (avec la zone)* / *non reconnu*.

| Élément | Fichier | Statut |
|---|---|---|
| Adressage de Cantor, produits F_y × F_x | `cantor_label/cantor.py` | mesuré-confirmé |
| Empreinte 3 canaux (moyenne, texture, orientation) | `cantor_label/empreinte.py` | mesuré-confirmé |
| Recalage et carte des retouches | `cantor_label/verif.py` | mesuré-confirmé |
| Son vu comme une image (spectrogramme log-mel), décision le long du temps | `cantor_label/son.py` | mesuré-confirmé |
| Registre signé, versions de schéma `img-0.2` et `son-0.1` | `app/moteur.py` | implémenté |
| Appli web (FastAPI + une page HTML) : photo, micro, fichier | `app/serveur.py`, `app/static/index.html` | implémenté |
| Graphe hyperprompt du projet (poset du degré de définition) | `hyperprompt/graphe.json` | nommé |
| Mise en ligne pilote (Fly.io, code d'accès) | `Dockerfile`, `fly.toml`, `MISE_EN_LIGNE.md` | préparé, **non déployé** |

Détails, méthode et tableaux complets : `label/README.md`. Résultats bruts : `label/resultats/`.

## 2. Résultats mesurés (à ne pas surinterpréter)

**Image (`img-0.2`)** — voir `label/README.md` et `resultats/tableau.md` :
- partition secrète contre grille publique : un faussaire qui vise le découpage est détecté 1/15 fois avec
  une grille publique, 15/15 avec Cantor secret à 3 canaux ;
- **faille connue** : un faussaire qui recale moyenne *et* écart-type sur des blocs de 4 px passe encore 3/15.
- hypothèse « bandes de garde » (les trous protégeraient des débordements) : **réfutée** (0,953 → 0,907).

**Son (`son-0.1`)** — 23 enregistrements, validation croisée en 2 moitiés, une seule clé :
- copies authentiques (MP3 16–64 kbit/s, Opus « note vocale », téléphone 8 kHz, souffle, rognage) :
  **1 fausse alarme sur 138** ; retrouvé sans identifiant 136/138 ;
- détectés et bien situés : 0,6 s remplacées par la même voix 22/23, 1 s rendue muette 22/23,
  2 s remplacées par un autre son 18/23 ;
- **coupes et insertions : 0/23** (non détectées) ;
- passage décisif : compter les bits en désaccord par fenêtre de temps (écart binomial) au lieu de comparer
  des taux : fausses alarmes 8/138 → 1/138.

## 3. Limites honnêtes

- Petits jeux de test (images de démonstration ; voix de synthèse Windows pour le son), **une seule clé** par
  expérience : les scores varient sensiblement d'une clé à l'autre. Seuils à recalibrer sur un jeu séparé.
- Son : la séparation « jamais labellisé » / « copie authentique » n'a **aucune marge** sur ce jeu
  (accord grossier 0,84 contre 0,85 ; deux sonneries proches).
- Un son très modifié (¼ remplacé par du bruit fort) sort « non reconnu » plutôt que « retouche ».
- Le registre prouve « ce contenu existait ainsi à telle date, enregistré par tel compte », pas « ce contenu
  est vrai » (sommet `garde.verite`).
- Originalité : les briques (empreinte perceptuelle à clé, registre, transparence) existent déjà
  (Fridrich 1999, Venkatesan 2000, C2PA, Certificate Transparency). L'originalité probable est la
  **combinaison** : une même hiérarchie d'adresses de Cantor sert de clé, de localisation, de mesure de
  profondeur et de recalage. **Recherche bibliographique à faire avant toute revendication.**

## 4. Prochaines actions, par ordre conseillé

1. **Coupes et insertions audio** (`question.coupes-insertions`) : recalage temporel *par morceaux* ; un saut
   du décalage local = une coupe ou une insertion, avec son instant (le « test de continuité » de la Partie II).
   À ajouter à `cantor_label/son.py`, `experience_son.py`, `tests/test_son.py`.
2. **Mise en ligne pilote** pour quelques amis : l'auteur crée lui-même son compte Fly.io et choisit le code
   d'accès (jamais écrit dans le dépôt), puis les quatre commandes de `MISE_EN_LIGNE.md`.
3. Recalibrer les seuils sur un grand jeu séparé, **plusieurs clés** ; mesurer le vrai taux de fausses alarmes.
4. Fermer la faille « moyenne + écart-type 4 px » : niveau 5 pour texture/orientation, structure intra-cellule.
5. Meilleur critère « inconnu » pour le son.
6. Journal public (une racine de Merkle de 32 octets par jour) et co-signature ; partitions par certificat
   engagées puis révélées.
7. Tatoueur (inscrire l'identifiant du certificat, ≈ 64 bits ; candidat `fractal_wm.py`) et reconstituteur.
8. Recherche bibliographique sur l'existant.

## 5. Reprendre le travail

```powershell
cd label
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt scikit-image httpx soundfile matplotlib
.venv\Scripts\python tests\test_appli.py      # 6 cas image
.venv\Scripts\python tests\test_son.py        # 8 cas son (sons de test requis, voir ci-dessous)
.venv\Scripts\python -m uvicorn app.serveur:app --port 8000   # puis http://localhost:8000
```

- Les clés (`donnees/`) sont créées au premier lancement et **ne doivent jamais être publiées** (voir
  `.gitignore`). Une nouvelle installation = nouvelles clés = registre vide.
- Les sons de test ne sont pas dans le dépôt (droits) : les voix `fr1–8`, `en1–4` se régénèrent avec
  `outils/voix_tts.ps1` (Windows) ; les sonneries `Ring01–10.wav` se copient depuis `C:\Windows\Media`
  vers `sons_test/`.
- `experience_son.py` demande `soundfile` (codecs MP3/Opus) et ~10 min.

## 6. Décisions prises pendant la session

- Pas d'écriture dans le contenu pour l'instant (mode 4) : rien d'audible ni de visible.
- Version de schéma portée par chaque certificat ; une évolution de l'appli commence par un sommet du graphe.
- Pilote : hébergement en ligne (Fly.io, quelques € par mois), protégé par un code d'accès partagé.
- Le prototype vit dans `label/` pour laisser intact l'article principal (`README.md` racine).
