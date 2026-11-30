# Passation de session — 30 novembre 2026

Suite de `PASSATION_2026-11-29.md` (inchangée). Objet : action 1, **coupes et insertions audio**.
Faits, hypothèses, mesures et décisions restent séparés ; les résultats négatifs restent.

## 1. Constat

L'empreinte ramène tout son à 512 colonnes et le certificat ne contient pas la durée d'origine. Une
coupe ou une insertion produit donc **deux** effets : un saut du décalage, *et* un étirement uniforme
(durée d'origine / durée de la copie). Chercher seulement un décalage par morceaux ne suffit pas.

## 2. Ce qui a été ajouté

| Élément | Fichier | Statut |
|---|---|---|
| Test de continuité (étirement commun + un saut) | `label/cantor_label/continuite.py` | mesuré-confirmé (jeu limité) |
| Expérience (3 clés, positions variées, inconnus) | `label/experience_coupes.py` | reproductible |
| Verdict avec type, durée et instant du montage | `label/app/moteur.py` | implémenté, testé |
| Essai des 3 certificats les plus proches si un son n'est pas reconnu | `label/app/moteur.py` | implémenté |
| 3 cas de test de bout en bout | `label/tests/test_son.py` | passent (clé de test fixe, voir § 5) |

**Méthode.** On compare deux explications : H1, un seul alignement `x' = s x + o` ; H2, le même étirement
`s` et deux décalages, avec un saut en un point. Pour une coupe, la partie de l'original qui a été retirée
ne compte ni pour ni contre. Score = (accord H2 − accord H1) / √(nombre de bits fiables).
H1 et H2 ont chacune leurs pistes dans la recherche fine : mal chercher H1 gonflerait le score.

**Compatibilité.** Tout se passe à la vérification : l'empreinte, `son-0.1` et les certificats déjà
délivrés ne changent pas. Les anciens seuils ne changent pas non plus.

## 3. Mesures (`label/resultats/coupes.txt`, données par cas dans `coupes.json`)

22 sons (12 voix de synthèse, 10 sonneries ; l'enregistrement personnel des 23 d'origine n'a pas été
repris), 3 clés. Situation de départ remesurée sur ces 22 sons avec le code inchangé (une clé, montages de
1,5 s au milieu) : coupes 0/22, insertions 0/22, 1 fausse alarme sur 132.

Validation croisée (limites fixées sur une moitié des sons, comptage sur l'autre), **en supposant le bon
certificat connu** ; chaque total de 66 = 22 sons × 3 clés :

| montage | direct | puis note vocale Opus |
|---|---|---|
| 1,5 s coupée | 65/66 | 65/66 |
| 0,5 s coupée | 63/66 | 63/66 |
| 1,5 s insérée | 66/66 | 66/66 |
| 0,5 s insérée | 66/66 | 66/66 |

Dans toutes ces détections sauf une (coupe de 1,5 s puis Opus), le type est le bon et l'instant est
juste à 0,5 s près. Fausses alarmes du test de continuité : 1/396 copies authentiques ; sons jamais
labellisés pris pour un montage : 3/198 comparaisons (3 candidats par son).

**Limites fixes de l'appli** (score > 1,5 et accord > 0,30) : 0/396 fausse alarme et 0/198 inconnu ;
coupes de 1,5 s 63/66 (Opus 61/66), de 0,5 s 61/66 (Opus 60/66), insertions 66/66 partout.
Ces limites ont été choisies **après** une première série sur ces mêmes sons : ce n'est **pas** une mesure
indépendante.

## 4. Résultats négatifs et limites

- Avec les limites de l'appli, les 19 montages manqués sont tous des coupes dans des sonneries
  (Ring01, 02, 06, 07). Explications plausibles, non testées : motifs répétés ; sons très courts dont
  la coupe enlève une grande part.
- 6/66 remplacements de 2 s et 1/66 passages rendus muets, tous dans des sonneries, ressemblent aussi à
  une petite insertion. L'appli garde donc l'explication de l'ancien détecteur quand il a déjà donné
  l'alerte ; si lui ne voit rien, le montage peut être signalé avec le mauvais type.
- **Sans identifiant**, le bon certificat n'est classé premier que dans 46 à 48 cas sur 66 pour les
  montages de 1,5 s (65 à 66 sur 66 pour 0,5 s) ; il est dans les 3 premiers dans 60 à 66 cas sur 66.
  Les 3 essais n'ont lieu que si le son n'est pas reconnu. Mesuré sur un registre de 22 sons seulement :
  avec un grand registre, ce sera moins bon. La chaîne complète sans identifiant n'a pas été mesurée
  à grande échelle (trois cas dans `test_son.py`).
- Un seul montage est modélisé. Non mesurés : plusieurs coupes, coupe + insertion, montages de moins de
  0,5 s ou proches des bords, changement de vitesse, vraies voix, faussaire qui vise ce test. Chaque
  morceau doit couvrir au moins 1/8 de l'original, et l'étirement est cherché entre 0,62 et 1,62.
- Sons et clés sont croisés : les 66 cas ne sont pas indépendants. Voix de synthèse et sonneries seulement.
- Temps : 2 à 6 s de plus par certificat essayé ; environ 15 s pour un son non reconnu (3 essais).

## 5. Découverte : l'ancien détecteur dépend beaucoup de la clé

`test_son.py` tirait une clé au hasard à chaque lancement et pouvait donc échouer sans changement de code.
Comparaison de l'ancien et du nouveau code avec 6 clés identiques (A–F), sur **un seul son** (`fr4`) :
verdicts identiques dans les 24 comparaisons (6 clés × 4 copies), donc pas de régression visible. Mais :

- 4 s remplacées par de la musique (avec ou sans Opus) : « inconnu » pour 2 clés sur 6 (A, E) ;
- **copie authentique rognée de 0,3 s au début et à la fin : fausse alarme pour 2 clés sur 6 (C, D).**

Le 1/138 mesuré avec une seule clé est donc sans doute **trop optimiste**. Six clés sur un son ne suffisent
pas à estimer le vrai taux. Aucun seuil n'a été modifié pour masquer ce problème. `test_son.py` utilise
maintenant une clé de test fixe et publique (B), **choisie parce que tous les cas y passent** : il vérifie
la chaîne de l'appli, pas sa fiabilité.

## 6. Prochaines actions conseillées

1. **Recalibrer les seuils du son avec plusieurs clés et un jeu séparé** (action 3 du 29 novembre), en
   commençant par les copies rognées : c'est le risque d'accuser à tort. Inclure de vraies voix.
2. Recherche sans identifiant robuste aux montages, sur un grand registre.
3. Piste pour une future version `son-0.2` : inscrire la durée dans le certificat signé. L'étirement serait
   alors presque connu, et une différence de durée deviendrait un indice. Non testé.
4. Plusieurs montages dans un même son ; montages près des bords.
5. Reprendre ensuite la liste du 29 novembre (mise en ligne pilote, faille 4 px, etc.).

## 7. Reproduire

Depuis `label/`, avec l'environnement et les sons de test décrits au § 5 de la passation du 29 novembre
(le module `soundfile` est nécessaire) :

```powershell
.venv\Scripts\python experience_coupes.py 3         # ≈ 20 min ; écrit resultats/coupes.json
.venv\Scripts\python experience_coupes.py bilan     # relit coupes.json et affiche le tableau
.venv\Scripts\python tests\test_son.py
```

Les clés (`donnees/`), les codes d'accès et les sonneries Microsoft ne doivent jamais être publiés.
