# cantor-label — un label d'authenticité par registre à adressage de Cantor (prototype image v0.1)

**Idée en une phrase.** L'organisme qui délivre le label ne garde pas une copie du fichier : il garde une
empreinte hiérarchique de quelques Ko, signée, indexée par les **adresses d'une fractale de Cantor dont la
partition génératrice est secrète**. Vérifier une image, même compressée, c'est relire cette empreinte
adresse par adresse : on obtient *jusqu'à quelle profondeur* l'image est authentique, et *où* elle a été retouchée.

![démo](figures/fig_demo.png)

*Un faussaire remplace une zone puis recale ses moyennes pour tromper un registre à grille publique : la grille
ne voit rien, le registre à partition de Cantor secrète localise la retouche.*

```
python experiences.py           # robustesse : JPEG, flou, réduction, recadrage, décalage, rotation ; 15 images
python experience_faussaire.py  # A. largeur des trous ; B. faussaire adaptatif
python figures.py
```
(dépendances : numpy, scipy, pillow, matplotlib, scikit-image, cryptography)

## L'appli (démo)

Sous Windows, décompresser l’archive dans un dossier accessible en écriture. Avec Python 3 installé,
ouvrir le dossier `label` et double-cliquer sur `Lancer-Cantor-Label.cmd`. Le premier démarrage
installe les dépendances si nécessaire, puis ouvre [Cantor Label](http://127.0.0.1:8000) dans le navigateur.
Garder la fenêtre de lancement ouverte durant l’utilisation. Les certificats et les clés locales sont
créés dans `label/donnees/`. Conserver ce dossier pour retrouver les certificats au prochain lancement.

Pour essayer l’audio, labelliser un WAV original, noter l’identifiant du certificat, puis vérifier
l’original et une copie dont une seconde a été coupée au milieu. Un rognage en bord peut aussi
déclencher une alerte. Une alerte appelle une vérification avec l’original.

```
python -m uvicorn app.serveur:app --port 8000     # puis ouvrir http://localhost:8000
python tests/test_appli.py                        # test de bout en bout (images)
python tests/test_son.py                          # test de bout en bout (son)
```

- **Labelliser** : prendre une photo (sur téléphone, l'appareil photo s'ouvre directement), enregistrer un son
  au micro, ou choisir une image ou un son (MP3, M4A, Opus, WAV…, décodés par le navigateur).
  On reçoit un certificat signé et daté. Le fichier n'est pas conservé, seulement une empreinte de 5,5 Ko.
- **Vérifier** : n'importe quelle copie. Le verdict est « identique », « aucune retouche détectée » (copie compatible avec le certificat),
  « alerte de retouche » avec la carte des zones, ou « non reconnue ».
  L'identifiant du certificat est facultatif : l'appli retrouve le certificat par les niveaux grossiers.
- **Feuille de route** : le graphe hyperprompt du projet (`hyperprompt/graphe.json`), affiché dans l'appli.
- **Conçue pour évoluer** : chaque certificat garde la version du schéma qui l'a produit. Les partitions
  secrètes sont re-dérivées de la clé maîtresse et de la version, jamais stockées. Une nouvelle version
  (niveau 5, audio…) s'ajoute sans invalider les anciens labels.

## Comment ça marche

1. **Adressage (`cantor_label/cantor.py`).** Une partition monochrome U ⊂ [0,1] (union finie d'intervalles
   ouverts) laisse b composantes ; l'ablation itérée à la profondeur p donne bᵖ intervalles, chacun ayant une
   adresse à p chiffres en base b. Le produit F × F découpe l'image en cellules adressées.
2. **Empreinte (`empreinte.py`).** Pour chaque cellule parente, chacun de ses b² enfants reçoit un bit :
   « plus clair que la moyenne de ses frères ». Ce bit ne dépend pas de la luminosité ni du contraste globaux.
   Les niveaux grossiers ne dépendent que de grandes régions : c'est l'auto-similarité qui les fait survivre
   à la compression. Avec b = 3 et p = 4 : 7 380 bits plus un drapeau de fiabilité par bit, soit **1,8 Ko par image**.
3. **Registre (`registre.py`).** L'enregistrement contient l'empreinte, les paramètres, le SHA-256 du fichier
   original et la date, le tout signé Ed25519. Les niveaux 1 et 2 servent d'index pour retrouver l'enregistrement
   à partir de l'image seule.
4. **Vérification (`verif.py`).** On obtient le taux d'accord par niveau, la *profondeur d'authenticité*
   (dernier niveau au-dessus du seuil) et une carte des désaccords par adresse, qui localise la retouche.

## Résultats (15 images de scikit-image, un essai par réglage)

Accord des bits fiables par niveau, N1/N2/N3/N4 :

| attaque | grille régulière | Cantor (trous 0,10) |
|---|---|---|
| JPEG qualité 30 | 1.00/1.00/1.00/0.97 | 1.00/1.00/1.00/0.89 |
| JPEG qualité 5 | 0.99/0.98/0.96/0.85 | 1.00/0.97/0.93/0.74 |
| réduction à 25 % + JPEG 70 | 1.00/1.00/1.00/0.96 | 1.00/1.00/0.99/0.84 |
| décalage de 2 % | 1.00/0.98/0.92/0.76 | 1.00/0.97/0.86/0.67 |
| rotation de 3° | 0.94/0.89/0.83/0.65 | 0.91/0.86/0.74/0.60 |
| **image non apparentée** | 0.51/0.50/0.50/0.50 | 0.49/0.49/0.50/0.50 |

L'image est retrouvée dans le registre sans aucun identifiant dans 15 cas sur 15 pour toutes les attaques,
sauf la rotation de 3° (13/15 pour la grille, 12/15 pour Cantor). Une image non apparentée reste à 0,50 aux
niveaux 3 et 4, qui comptent des milliers de bits ; l'écart avec une image authentique même très dégradée
(≥ 0,58) est donc statistiquement massif. Tableau complet : `resultats/tableau.md`.

![résultats](figures/fig_resultats.png)

**Ce que disent les mesures, sans arrangement :**

- **L'hypothèse « les trous de Cantor servent de bandes de garde » est réfutée** dans cette configuration.
  (Hypothèse introduite pendant le prototypage : les intervalles retirés auraient protégé chaque cellule
  des débordements de ses voisines après décalage ou compression.)
  Plus les trous sont larges, moins l'empreinte est robuste (panneau A) : les trous jettent des pixels, et
  les cellules plus petites sont plus bruitées. Conclusion de conception : il faut des trous minimes.
- **Ce qui sert, c'est le système d'adresses paramétré par une partition secrète** (panneau B). Contre un
  registre à grille publique, un faussaire qui recale les moyennes de sa retouche sur cette grille devient
  invisible : 0,02 de désaccord, contre 0,01 de bruit de fond. Contre une partition de Cantor secrète, la même
  stratégie laisse 0,23 de désaccord. Deviner une autre partition ne l'aide pas davantage (0,33). Le coût en
  robustesse d'une partition secrète à trous de 0,005 est faible : 0,948 contre 0,953.
- **Limite actuelle.** Un faussaire qui recale ses moyennes sur des blocs de 4 px fait tomber *tous* les
  registres vers 0,09. Ce n'est pas tout à fait invisible (le fond est à 0,00), mais l'écart reste faible.
  C'est une faiblesse des caractéristiques employées (des moyennes), pas de l'adressage. Prochaine étape :
  aux niveaux fins, des caractéristiques de texture et de gradient.

## v0.2 — caractéristiques fines, produits de Cantor distincts par canal, recalage

`python experience_fines.py` (≈ 17 min ; `--sans-recalage` pour la variante sans recalage)

Trois ajouts, sans toucher à l'image (tout se passe à la lecture) :

- **Trois canaux de mesure** : moyenne, texture (énergie de détail) et orientation des contours
  (horizontale ou verticale). Chaque canal peut être lu à travers **son propre produit F_y × F_x**, soit
  6 partitions secrètes indépendantes, de sorte que les canaux visent des zones différentes.
- **Décision par canal, par contraste** : le score d'un canal est sa pire fenêtre de 128 px moins la
  médiane de l'image. Une dégradation globale s'annule, une retouche locale ressort. Chaque canal a son
  propre seuil, fixé au pire score observé sur les 15 images *authentiques* soumises à JPEG 30, flou,
  décalage de 1 % et réduction. Il n'y a donc aucune fausse alarme sur ce jeu, par construction.
- **Recalage du grossier vers le fin** (`aligner`) : les niveaux 2 et 3, qui survivent, servent à
  retrouver la petite transformation subie (translation, échelle, rotation) avant de lire les niveaux fins.
  C'est l'auto-similarité utilisée comme outil de mise au point.

Faussaires retouchées détectées sur 15, sans aucune fausse alarme sur les images authentiques
attaquées (avec recalage ; second chiffre : la falsification est ensuite recompressée en JPEG 70) :

| le faussaire, qui connaît tout sauf les partitions… | écart visuel dans la zone | grille publique | Cantor secret, 1 canal | Cantor secret, 3 canaux |
|---|---|---|---|---|
| colle une zone d'une autre image | 79,6 | 15 / 15 | 15 / 15 | 15 / 15 |
| … puis recale les moyennes sur la grille | 47,9 | **1 / 1** | 13 / 13 | **15 / 14** |
| … puis recale les moyennes sur des blocs de 4 px | 21,1 | 0 / 0 | 0 / 0 | **11 / 11** |
| … puis recale moyenne et écart-type sur des blocs de 4 px | 17,7 | 0 / 0 | 0 / 0 | 3 / 1 |
| … puis recale moyenne et écart-type sur des blocs de 2 px | 10,3 | 0 / 0 | 0 / 0 | 0 / 0 |

(écart visuel = écart quadratique moyen en niveaux de gris 0-255 entre falsifiée et originale dans la zone.
3 canaux = produits distincts par canal ; le tableau complet, avec la variante « même produit pour les
3 canaux », est dans `resultats/fines_recalage.txt`, et la version sans recalage dans `resultats/fines.txt`.)

**Lecture :**
- Les canaux fins rattrapent le faussaire « blocs de 4 px » : 0 → 11 détections sur 15.
- **Sans recalage, les produits distincts par canal sont nettement meilleurs que le même produit pour les
  3 canaux** (15 contre 14 et 11 contre 7 détections). Les décalages d'image créent alors des erreurs moins
  corrélées d'un canal à l'autre. **Avec recalage, l'écart disparaît presque** : le recalage corrige
  justement ces décalages.
- Le recalage fait passer le Cantor secret à 1 canal de 6 à 13 détections contre le faussaire qui vise la grille.
- **Ce qui résiste encore** : le faussaire qui recale moyenne *et* écart-type sur des blocs plus petits que
  nos cellules fines (environ 6 px au niveau 4). C'est le prochain chantier : un niveau 5 pour les canaux
  texture et orientation, ou une structure interne à la cellule.

## Son v0.1 — le son vu comme une image

`python experience_son.py` (≈ 10 min ; enregistrements de test : `outils/voix_tts.ps1`, plus le module `soundfile`)

C'est l'axe A de la Partie II du cadre (« le spectrogramme vu comme une image »), en mode 4 : **rien n'est
inscrit dans le son**, donc rien d'audible. Le spectrogramme log-mel (16 kHz, 96 bandes, 50 dB de dynamique ;
le temps de gauche à droite, les aigus en haut) passe dans la même chaîne que les photos : mêmes trois canaux,
produits de Cantor secrets propres à la version `son-0.1`, recalage du grossier vers le fin. Les produits
F_y × F_x réalisent à la fois l'axe B (Cantor sur les fréquences) et l'axe C (Cantor sur le temps).
L'empreinte hiérarchique, avec son drapeau de fiabilité par bit, répond au constat 2 de la Partie II
(« l'empreinte de 15 bits n'est pas robuste ») : on ne cherche plus une égalité exacte, on mesure un accord.

**Une décision propre au son, le long du temps.** Un montage occupe un *intervalle de temps*, sur toutes les
fréquences ; un codec ou une ligne téléphonique abîment une *bande de fréquences* sur toute la durée. On compte
donc, seconde par seconde, les bits fiables en désaccord, et on mesure l'écart à ce que donnerait le hasard
(écart binomial). Les silences, pauvres en bits, ne peuvent plus crier au loup. Le recalage connaît le rognage
éventuel du début et de la fin : ces secondes absentes sont écartées et signalées, pas comptées comme un montage.

23 enregistrements (12 voix de synthèse fr/en, 10 sonneries, 1 enregistrement réel), une clé. Validation
croisée : le seuil est fixé sur les copies authentiques d'une moitié, et tout est compté sur l'autre moitié.

| copie authentique | accord N1/N2/N3/N4 |
|---|---|
| MP3 ~64 kbit/s | 1.00/1.00/1.00/0.99 |
| MP3 ~16 kbit/s | 1.00/0.97/0.91/0.84 |
| note vocale Opus ~19 kbit/s | 1.00/1.00/0.97/0.93 |
| téléphone (8 kHz) | 0.99/0.95/0.91/0.90 |
| volume −10 dB + souffle à 30 dB | 1.00/1.00/0.99/0.97 |
| rognage de 0,3 s au début et à la fin | 1.00/0.98/0.90/0.82 |

Retrouvé dans le registre sans identifiant : 136 fois sur 138. **Fausses alarmes : 1 sur 138.**

| falsification (au milieu de l'enregistrement) | détectée | puis note vocale Opus |
|---|---|---|
| 2 s remplacées par un autre son | 18 / 23 | 19 / 23 |
| 0,6 s remplacées par un passage du même son (même voix) | **22 / 23** | 18 / 23 |
| 1 s rendue muette | **22 / 23** | 20 / 23 |
| 1,5 s coupées | **0 / 23** | 0 / 23 |
| 1,5 s insérées | **0 / 23** | 0 / 23 |

Quand un montage est détecté, l'appli dit *où* : la zone indiquée recoupe la vraie zone dans toutes les détections.

**Lecture :**
- Les remplacements et effacements, même courts et dans la même voix, sont vus et situés dans le temps.
- **Les coupes et insertions ne sont pas vues par ce détecteur** (elles le sont depuis le test de
  continuité, section suivante). Elles décalent tout ce qui suit, et le recalage actuel
  ne cherche qu'un seul décalage pour tout l'enregistrement. Prochaine étape : un recalage *par morceaux*.
  Un saut du décalage d'un morceau au suivant signalerait la coupe et dirait où elle est. C'est le
  « test de continuité » de la Partie II, transposé au registre.
- Une première version, qui comparait des *taux* d'erreur par fenêtre au lieu de *comptes*, donnait
  8 fausses alarmes sur 138 et manquait la moitié des mots remplacés. Le passage à l'écart binomial fait
  toute la différence.
- Le seuil « son jamais labellisé » a une marge nulle sur ce jeu : un son inconnu atteint 0,84 d'accord
  grossier, une copie téléphonique authentique 0,85. Les deux sons qui se ressemblent le plus sont deux
  sonneries de Windows. Il faudra un critère plus fin.

## Coupes et insertions dans le son — test de continuité

`python experience_coupes.py` (≈ 20 min ; `bilan` relit les données sans recalculer)

Le son est ramené à 512 colonnes quelle que soit sa durée : une coupe crée un **saut**, mais aussi un
**étirement** de tout le reste. `cantor_label/continuite.py` compare deux explications de la copie : un
alignement unique, ou deux morceaux de même étirement séparés par un saut. Un saut vers l'avant est une
insertion, vers l'arrière une coupe. L'empreinte ne change pas : **les certificats existants restent valables**.

22 sons × 3 clés, montage placé entre 30 % et 70 % du son, validation croisée sur deux moitiés des sons,
en supposant le bon certificat connu (avant : 0 sur 22 coupes et 0 sur 22 insertions, mesuré avec une clé,
sur des montages de 1,5 s placés au milieu) :

| montage | détecté | puis note vocale Opus |
|---|---|---|
| 1,5 s coupée | **65 / 66** | 65 / 66 |
| 0,5 s coupée | **63 / 66** | 63 / 66 |
| 1,5 s insérée | **66 / 66** | 66 / 66 |
| 0,5 s insérée | **66 / 66** | 66 / 66 |

Fausses alarmes de ce test : 1 sur 396 copies authentiques, et 3 sur 198 comparaisons avec des sons jamais
labellisés. L'appli utilise des limites fixes plus prudentes : 0 sur 396 et 0 sur 198, 60 à 63 coupes sur
66 et 66 insertions sur 66. Elles ont été choisies sur ces mêmes sons : ce n'est pas une mesure indépendante.

**Lecture :** avec les limites de l'appli, les montages manqués sont tous des coupes dans des sonneries.
Sans identifiant, un montage de 1,5 s fait souvent perdre la première place au bon certificat (46 à 48 cas
sur 66) : pour un son non reconnu, l'appli essaie donc les 3 plus proches (60 à 63 sur 66 pour ces montages).
Un seul montage est modélisé. **Le détecteur précédent dépend beaucoup de la clé** : sur un son et 6 clés,
une copie authentique rognée a déclenché une fausse alarme avec 2 clés. Son taux de 1 sur 138, mesuré avec
une seule clé, est donc sans doute trop optimiste. Détails : `research/PASSATION_2026-11-30.md`.

## Limites, énoncées franchement

Les mesures portent sur 15 images de test, avec un seul tirage de clé par expérience. Les seuils
« zéro fausse alarme » sont calibrés sur seulement 60 cas authentiques, et sur les mêmes images que
celles qui sont ensuite falsifiées : un vrai taux de fausses alarmes demandera un jeu séparé et bien plus grand. Il n'y a pas encore
de vraies photos de téléphone, de recadrage arbitraire avec recalage, ni d'analyse formelle de sécurité.
La recherche dans le registre est linéaire. Le hachage perceptuel hiérarchique existe déjà (pHash,
PhotoDNA ; voir aussi C2PA et TrustMark) ; ce qui est propre ici, c'est l'adressage de Cantor à partition
secrète comme clé, et sa mesure face à un faussaire adaptatif.

## Place dans le cadre

C'est le mode 4 du cadre v1.0 (§5.1, « métadonnées contextuelles externes ») avec la propriété (a), les
fractales comme système d'adressage, et la propriété (b), l'auto-similarité comme résistance à la compression.
Les modules correspondent à la somme directe du §3 : `cantor` (adressage), `empreinte` (détecteur technique),
`registre` (codeur et signature), `verif` (détecteur abstrait et localisation). Le *reconstituteur de partition
monochrome* (retrouver U à partir d'une fractale perturbée) et le *tatoueur* (inscrire dans l'image l'identifiant
de son enregistrement) sont les deux prochains modules.

© 2026 Jean Camille d'Ornano — code sous PolyForm Noncommercial 1.0.0, texte sous CC BY-NC 4.0.
