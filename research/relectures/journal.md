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

## Relecture 2 — 2026-12-02T02:24:07

- Graine : 15998812363698065363 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `0b516736d097:label/hyperprompt/graphe.json`, sha256 b4238b523679 ; 38 sommets accessibles sur 46
- Rythme : 4 prompts depuis la dernière relecture, seuil 4 ; prochain seuil : 4
- Parcours (en cours) : base 5, intervalles gardés [0, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 3 (n° 15) à la 4 (n° 18)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `br.canaux-son` : label/experience_cles_son.py (sha256 eec7e719f971), lignes 139–139 (contexte lu 133–145) ; 712 unités, 6 fichier(s) cité(s), profondeur 4, cellule gardée n° 378 sur 625
- Passage 2 (après le trou, saut) : `dep.canaux-son` : sommet (dans label/hyperprompt/graphe.json), lignes 2–3 (contexte lu 1–9) ; 65 unités, 1 fichier(s) cité(s), profondeur 2, cellule gardée n° 0 sur 25

**Constats (relecture 2) :** Passage 1 : même passage qu'à la relecture 1 (experience_cles_son.py, ligne 139) ; coïncidence possible (environ 1 chance sur 16 avec 16 cellules gardées), mais elle montre que peu de cellules gardées font relire souvent les mêmes lignes. Proposition, non appliquée sans accord de l'auteur : donner la priorité aux cellules jamais lues (ROADMAP, br.lecture). Passage 2 : texte de dep.canaux-son dépassé (« dépendance éventuelle » alors que le statut est « dépendance observée ») ; corrigé, car c'est le travail en cours.

## Relecture 3 — 2026-12-02T13:09:16

- Graine : 2040430197284796129 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `6f74f2fa48aa:label/hyperprompt/graphe.json`, sha256 d7f3fe897d25 ; 38 sommets accessibles sur 46
- Rythme : 4 prompts depuis la dernière relecture, seuil 4 ; prochain seuil : 4
- Parcours (nouveau tirage) : base 5, intervalles gardés [0, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 2 (n° 3) à la 3 (n° 15)
- Trou franchi : taille 2 → distance voulue 2, distance réelle 2 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `dep.canaux-son` : label/experience_canaux_son.py (sha256 54ce912dc056), lignes 16–17 (contexte lu 10–23) ; 65 unités, 1 fichier(s) cité(s), profondeur 2, cellule gardée n° 15 sur 25
- Passage 2 (après le trou, saut) : `mod.empreinte` : sommet (dans label/hyperprompt/graphe.json), lignes 5–5 (contexte lu 1–6) ; 133 unités, 1 fichier(s) cité(s), profondeur 3, cellule gardée n° 3 sur 125

**Constats (relecture 3) :** Passage 1 : rien a corriger ; le docstring rappelle que la dependance des canaux peut venir du recalage commun, coherent avec la piste 1 de la passation. Passage 2 : mod.empreinte est au degre mesure-confirme sans dire sur quelles donnees ; proposition (non appliquee) : preciser 'sons de synthese' et renvoyer a br.voix-reelles, ou les copies rognees de vraies voix sont accusees a tort (8 %).

## Relecture 4 — 2026-12-02T14:40:56

- Graine : 12919385057677291322 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `0f5eacc86aa5:label/hyperprompt/graphe.json`, sha256 d7f3fe897d25 ; 38 sommets accessibles sur 46
- Rythme : 4 prompts depuis la dernière relecture, seuil 4 ; prochain seuil : 5
- Parcours (en cours) : base 5, intervalles gardés [0, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 3 (n° 15) à la 4 (n° 18)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `mod.empreinte` : label/cantor_label/empreinte.py (sha256 c5f0c45b1f76), lignes 119–120 (contexte lu 113–126) ; 133 unités, 1 fichier(s) cité(s), profondeur 3, cellule gardée n° 93 sur 125
- Passage 2 (après le trou, saut) : `br.canaux-son` : label/experience_cles_son.py (sha256 eec7e719f971), lignes 139–139 (contexte lu 133–145) ; 712 unités, 6 fichier(s) cité(s), profondeur 4, cellule gardée n° 378 sur 625

**Constats (relecture 4) :** Aucun constat. Passage 1 : calcul des bits 'cellule vs soeurs' (ecart a la moyenne du bloc b x b), conforme au texte de mod.empreinte. Passage 2 : nombre de processus = coeurs - 4, coherent avec la note de passation sur la charge du processeur.

## Relecture 5 — 2026-12-02T15:46:45

- Graine : 11581343116482617204 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `e462577f30bd:label/hyperprompt/graphe.json`, sha256 60ea2c9fa0e6 ; 38 sommets accessibles sur 46
- Rythme : 5 prompts depuis la dernière relecture, seuil 5 ; prochain seuil : 4
- Parcours (nouveau tirage) : base 5, intervalles gardés [0, 4], profondeur 2, 4 cellules gardées ; de la cellule gardée 2 (n° 4) à la 3 (n° 20)
- Trou franchi : taille 2 → distance voulue 2, distance réelle 2 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `br.canaux-son` : label/README.md (sha256 0753066d333e), lignes 93–93 (contexte lu 87–99) ; 712 unités, 6 fichier(s) cité(s), profondeur 4, cellule gardée n° 520 sur 625
- Passage 2 (après le trou, saut) : `mod.registre` : label/app/moteur.py (sha256 4ebd7809142e), lignes 7–9 (contexte lu 1–15) ; 307 unités, 1 fichier(s) cité(s), profondeur 3, cellule gardée n° 4 sur 125

**Constats (relecture 5) :** Pas d'erreur. Passage 2 (moteur.py) : les partitions sont derivees de la cle maitresse et de la VERSION, pas du fichier : reveler une partition exposerait tous les certificats de cette version. Utile pour l'idee de l'auteur (se passer de confiance) : une partition par fichier, engagee a l'avance et revelee a la verification, limiterait l'exposition. Passage 1 (README v0.2) : coherent avec br.canaux-son (6 partitions independantes, canaux visant des zones differentes).

## Relecture 6 — 2026-12-02T16:16:34

- Graine : 948358148462533586 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `15006a42d06b:label/hyperprompt/graphe.json`, sha256 0dd002958218 ; 44 sommets accessibles sur 50
- Rythme : 4 prompts depuis la dernière relecture, seuil 4 ; prochain seuil : 5
- Parcours (en cours) : base 5, intervalles gardés [0, 4], profondeur 2, 4 cellules gardées ; de la cellule gardée 3 (n° 20) à la 4 (n° 24)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `mod.registre` : label/app/moteur.py (sha256 4ebd7809142e), lignes 7–9 (contexte lu 1–15) ; 307 unités, 1 fichier(s) cité(s), profondeur 3, cellule gardée n° 4 sur 125
- Passage 2 (après le trou, saut) : `mod.tatoueur` : fractal_wm.py (sha256 883e8b040ce6), lignes 271–273 (contexte lu 265–279) ; 296 unités, 1 fichier(s) cité(s), profondeur 3, cellule gardée n° 100 sur 125

**Constats (relecture 6) :** Passage 1 : meme passage que la relecture 5 (moteur.py l. 7-9) ; deuxieme repetition, argument de plus pour la proposition 'favoriser les passages jamais lus'. Passage 2 : fractal_wm.py est un prototype de TATOUAGE audio (v0.2, trajectoires de Cantor, 3 processus x 3 fractales, detection par Stouffer). Correction de l'agent : il a dit a l'auteur que le tatoueur 'n'existe pas encore' ; exact pour l'appli label/, faux pour le depot (prototype present, non branche sur l'appli, SNR seul teste).

## Relecture 7 — 2026-12-02T16:41:24

- Graine : 12737068176621708640 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `a667484f0ddc:label/hyperprompt/graphe.json`, sha256 6cd6c94a509f ; 46 sommets accessibles sur 52
- Rythme : 5 prompts depuis la dernière relecture, seuil 5 ; prochain seuil : 4
- Parcours (nouveau tirage) : base 5, intervalles gardés [1, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 1 (n° 6) à la 2 (n° 8)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `mod.tatoueur` : fractal_wm.py (sha256 883e8b040ce6), lignes 246–247 (contexte lu 240–253) ; 296 unités, 1 fichier(s) cité(s), profondeur 3, cellule gardée n° 91 sur 125
- Passage 2 (après le trou, saut) : `mod.registre` : label/app/moteur.py (sha256 4ebd7809142e), lignes 261–262 (contexte lu 255–268) ; 307 unités, 1 fichier(s) cité(s), profondeur 3, cellule gardée n° 91 sur 125

**Constats (relecture 7) :** Passage 1 (fractal_wm.py) : le prototype de tatouage est essaye sur un signal de test synthetique (bruit rose + harmoniques), coherent avec 'SNR seul teste, signaux synthetiques'. Passage 2 (moteur.py) : l'appli a deja 4 verdicts : identique, authentique, retouche, inconnu. Proposition : br.zone-garantie doit partir de cette liste (le verdict 'impossible de conclure' est proche de 'inconnu', mais 'inconnu' veut aussi dire 'aucun certificat') ; a preciser dans p2 de br.zone-garantie.

## Relecture 8 — 2026-12-02T18:05:57

- Graine : 3308025489187096179 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `370a1fa9153d:label/hyperprompt/graphe.json`, sha256 c147ae429382 ; 47 sommets accessibles sur 53
- Rythme : 4 prompts depuis la dernière relecture, seuil 4 ; prochain seuil : 5
- Parcours (en cours) : base 5, intervalles gardés [1, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 2 (n° 8) à la 3 (n° 16)
- Trou franchi : taille 2 → distance voulue 2, distance réelle 2 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `mod.registre` : label/app/moteur.py (sha256 4ebd7809142e), lignes 92–93 (contexte lu 86–99) ; 307 unités, 1 fichier(s) cité(s), profondeur 3, cellule gardée n° 33 sur 125
- Passage 2 (après le trou, saut) : `terme.client` : sommet (dans label/hyperprompt/graphe.json), lignes 2–5 (contexte lu 1–6) ; 4 unités, 0 fichier(s) cité(s), profondeur 0, cellule gardée n° 0 sur 1

**Constats (relecture 8) :** Passage 1 (moteur.py l. 86-93) : le principe ecrit 'on prefere manquer un montage qu'accuser a tort' est celui de br.zone-garantie, mais le seuil 30 a ete fixe sur les sons de synthese ; sur vraies voix il accuse a tort 19/230 copies rognees : le principe n'est pas tenu en pratique. Le commentaire l. 90 note aussi une marge nulle pour le seuil 'inconnu' (0,845). Proposition : citer ces deux lignes dans br.zone-garantie. Passage 2 (terme.client) : rien a corriger.

## Relecture 9 — 2026-12-02T18:42:50

- Graine : 15712085631411953441 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `734bd93eedc3:label/hyperprompt/graphe.json`, sha256 15e50703767e ; 51 sommets accessibles sur 57
- Rythme : 5 prompts depuis la dernière relecture, seuil 5 ; prochain seuil : 4
- Parcours (en cours) : base 5, intervalles gardés [1, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 3 (n° 16) à la 4 (n° 18)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `terme.client` : sommet (dans label/hyperprompt/graphe.json), lignes 2–5 (contexte lu 1–6) ; 4 unités, 0 fichier(s) cité(s), profondeur 0, cellule gardée n° 0 sur 1
- Passage 2 (après le trou, saut) : `br.zone-garantie` : label/app/moteur.py (sha256 4ebd7809142e), lignes 191–196 (contexte lu 185–202) ; 533 unités, 3 fichier(s) cité(s), profondeur 3, cellule gardée n° 91 sur 125

**Constats (relecture 9) :** Passage 1 (terme.client) : rien. Passage 2 (moteur.py l. 191-196) : pour un son monte, l'appli essaie les 3 premiers certificats candidats (CANDIDATS_SON = 3). Les mesures sur vraies voix (coupes 230/230) supposent le bon certificat connu ; la recherche sans identifiant n'a ete mesuree que sur les copies authentiques (273/276). Proposition pour br.zone-garantie : mesurer aussi les montages sans identifiant (le bon certificat est-il dans les 3 premiers ?).

## Relecture 10 — 2026-12-02T18:56:45

- Graine : 2366270991573178714 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `fe3b2b28d3e0:label/hyperprompt/graphe.json`, sha256 15e50703767e ; 51 sommets accessibles sur 57
- Rythme : 5 prompts depuis la dernière relecture, seuil 4 ; prochain seuil : 5
- Parcours (nouveau tirage) : base 5, intervalles gardés [1, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 3 (n° 16) à la 4 (n° 18)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `br.zone-garantie` : label/app/moteur.py (sha256 4ebd7809142e), lignes 148–154 (contexte lu 142–160) ; 533 unités, 3 fichier(s) cité(s), profondeur 3, cellule gardée n° 83 sur 125
- Passage 2 (après le trou, saut) : `terme.client` : sommet (dans label/hyperprompt/graphe.json), lignes 2–5 (contexte lu 1–6) ; 4 unités, 0 fichier(s) cité(s), profondeur 0, cellule gardée n° 0 sur 1

**Constats (relecture 10) :** moteur.py ajoute media et duree_s après signature et insertion ; préciser au besoin dans le contrat de zone de garantie quelles données sont authentifiées. Le passage terme.client est cohérent. Le journal cite un instantané Git local partiel ; graphe et fichiers cités proviennent du commit GitHub 3813f3450870.

## Relecture 11 — 2026-12-02T20:46:50

- Graine : 18197796925694242122 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `859cdf5f12c6:label/hyperprompt/graphe.json`, sha256 9f1d33181481 ; 51 sommets accessibles sur 57
- Rythme : 5 prompts depuis la dernière relecture, seuil 5 ; prochain seuil : 4
- Parcours (nouveau tirage) : base 5, intervalles gardés [0, 2], profondeur 2, 4 cellules gardées ; de la cellule gardée 3 (n° 10) à la 4 (n° 12)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `terme.client` : sommet (dans label/hyperprompt/graphe.json), lignes 2–5 (contexte lu 1–6) ; 4 unités, 0 fichier(s) cité(s), profondeur 0, cellule gardée n° 0 sur 1
- Passage 2 (après le trou, saut) : `br.zone-garantie` : sommet (dans label/hyperprompt/graphe.json), lignes 61–64 (contexte lu 55–67) ; 533 unités, 3 fichier(s) cité(s), profondeur 3, cellule gardée n° 10 sur 125

**Constats (relecture 11) :** Le passage sur le rognage doit se lire dans le périmètre des essais voix déjà rapportés ; aucun constat nouveau sur terme.client. Le journal cite un instantané partiel du graphe GitHub d4fbccf40be2.

## Relecture 12 — 2026-12-02T21:21:30

- Graine : 15510012724049340880 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `9f41e8f17455:label/hyperprompt/graphe.json`, sha256 9c184935672c ; 51 sommets accessibles sur 57
- Rythme : 4 prompts depuis la dernière relecture, seuil 4 ; prochain seuil : 4
- Parcours (nouveau tirage) : base 5, intervalles gardés [0, 4], profondeur 2, 4 cellules gardées ; de la cellule gardée 2 (n° 4) à la 3 (n° 20)
- Trou franchi : taille 2 → distance voulue 2, distance réelle 2 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `br.zone-garantie` : label/app/moteur.py (sha256 4ebd7809142e), lignes 323–326 (contexte lu 317–332) ; 533 unités, 3 fichier(s) cité(s), profondeur 3, cellule gardée n° 120 sur 125
- Passage 2 (après le trou, saut) : `br.sans-confiance` : label/README.md (sha256 0753066d333e), lignes 128–131 (contexte lu 122–137) ; 540 unités, 2 fichier(s) cité(s), profondeur 3, cellule gardée n° 104 sur 125

**Constats (relecture 12) :** Le message Contenu authentique conclut davantage que la mesure aucune retouche locale détectée et devrait refléter la zone de garantie. Le README fournit un précédent témoin à texture fine, utile pour le prochain protocole. Instantané Git local du graphe publié à 9f0eb368fa08.

## Relecture 13 — 2026-12-02T21:29:51

- Graine : 14055745173797060016 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `fb70d13b4572:label/hyperprompt/graphe.json`, sha256 cf046ced8f46 ; 51 sommets accessibles sur 57
- Rythme : 4 prompts depuis la dernière relecture, seuil 4 ; prochain seuil : 5
- Parcours (en cours) : base 5, intervalles gardés [0, 4], profondeur 2, 4 cellules gardées ; de la cellule gardée 3 (n° 20) à la 4 (n° 24)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `br.sans-confiance` : sommet (dans label/hyperprompt/graphe.json), lignes 24–30 (contexte lu 18–36) ; 548 unités, 2 fichier(s) cité(s), profondeur 3, cellule gardée n° 4 sur 125
- Passage 2 (après le trou, saut) : `eco.partenariats` : sommet (dans label/hyperprompt/graphe.json), lignes 2–5 (contexte lu 1–6) ; 4 unités, 0 fichier(s) cité(s), profondeur 0, cellule gardée n° 0 sur 1

**Constats (relecture 13) :** Aucune incohérence dans les deux passages. Le graphe du tirage est un instantané local partiel du graphe publié à bfc00442e1c9.

## Relecture 14 — 2026-12-02T21:47:03

- Graine : 6758038807422479857 (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)
- Graphe : `1f3a786fb87a:label/hyperprompt/graphe.json`, sha256 8d37d363a276 ; 51 sommets accessibles sur 57
- Rythme : 5 prompts depuis la dernière relecture, seuil 5 ; prochain seuil : 4
- Parcours (nouveau tirage) : base 5, intervalles gardés [1, 3], profondeur 2, 4 cellules gardées ; de la cellule gardée 1 (n° 6) à la 2 (n° 8)
- Trou franchi : taille 1 → distance voulue 1, distance réelle 1 ; écart : aucun
- Passage 1 (intervalle gardé, non-saut) : `eco.partenariats` : sommet (dans label/hyperprompt/graphe.json), lignes 2–5 (contexte lu 1–6) ; 4 unités, 0 fichier(s) cité(s), profondeur 0, cellule gardée n° 0 sur 1
- Passage 2 (après le trou, saut) : `br.sans-confiance` : label/README.md (sha256 7fff47a0cabc), lignes 24–29 (contexte lu 18–35) ; 548 unités, 2 fichier(s) cité(s), profondeur 3, cellule gardée n° 83 sur 125

**Constats (relecture 14) :** Le README distingue déjà l’alerte et la vérification avec l’original ; le lancement CMD reste à confirmer sous Windows. Aucun changement lié au sommet partenariats. Instantané de graphe correspondant à d4c8cc925787.

