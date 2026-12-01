# Journal des relectures selon Cantor

Ajouts seulement. Méthode et réglages : `outils/relecture.py`.
Les lectures sans constat sont notées aussi ; elles ne prouvent pas que tout est cohérent.

Premier seuil : 5 prompts (graine 2949413192630275053).

## Relecture 1 — 2026-12-02T00:45:31

- Graine : 14299291342502674032 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `bf0a49bf03f0:label/hyperprompt/graphe.json`, sha256 10362f2bc5b9 ; 35 sommets accessibles sur 44
- Rythme : 5 prompts depuis la dernière relecture, seuil 5 ; prochain seuil : 4
- Parcours (nouveau tirage) : base 5, intervalles gardés [0, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 2 (n° 3) à la 3 (n° 15)
- Trou franchi : taille 2 → distance voulue 2, distance réelle 2 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `br.vote-cles` : sommet (dans label/hyperprompt/graphe.json), lignes 49–50 (contexte lu 43–56) ; 271 unités, 3 fichier(s) cité(s), profondeur 3, cellule gardée n° 15 sur 125
- Passage 2 (après le trou, saut) : `br.canaux-son` : label/experience_cles_son.py (sha256 eec7e719f971), lignes 139–139 (contexte lu 133–145) ; 712 unités, 6 fichier(s) cité(s), profondeur 4, cellule gardée n° 378 sur 625

**Constats (relecture 1) :** Passage 1 (br.vote-cles) : formulation trop affirmative. « non, les mêmes sons sont difficiles » présentait comme certaine une cause que dep.trois-cles dit non établie. Corrigé, car cela fait partie du travail en cours. Passage 2 (experience_cles_son.py) : pas de contradiction. Point pratique : 16 processus ont pris tout le processeur, avec 1,7 Go de mémoire libre sur 15,6 ; proposition : permettre de choisir le nombre de processus. Hors tirage (donc pas un résultat de la relecture) : dans la même fiche, « 3 falsifications au plus par son » était faux (2 types mesurés) et un risque de faussaire n'avait pas de source ; les deux sont corrigés.

