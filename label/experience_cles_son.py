#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Son : le détecteur par fenêtres dépend-il de la clé ? (br.cle-son, question.cle-son)

Décision mesurée : celle de app/moteur.py pour son-0.1 AVANT le test de continuité, en supposant
le bon certificat connu :
  inconnu  si accord grossier < 0,845 ou accord fin < 0,55 ;
  alerte   sinon, si le score « total » dépasse 30.
Le test de continuité (coupes et insertions) et la recherche du certificat ne sont PAS mesurés ici.

Les clés (graines 2000 et suivantes) sont nouvelles par rapport à experience_son.py (11) et
experience_coupes.py (1000 à 1002). Les SONS sont les mêmes que pour les réglages précédents
(22 sons : 12 voix de synthèse et 10 sonneries) : ce n'est pas un jeu de sons indépendant. Chaque son
sert avec toutes les clés, et chaque clé avec tous les sons : les essais ne sont pas indépendants.

Seuil refait (« calibré ») : validation croisée à deux facteurs. Le seuil est le plus grand score
« total » des copies authentiques d'une moitié des clés ET d'une moitié des sons ; tout est compté
sur l'autre moitié des clés ET l'autre moitié des sons, puis on tourne (4 combinaisons).

Usage : python experience_cles_son.py [nombre de clés, 20 par défaut]   (écrit resultats/cles_son.json)
        python experience_cles_son.py bilan
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from cantor_label import CantorAddressing, Canal, Schema, fingerprint
from cantor_label.verif import aligner, taux_par_niveau
from cantor_label.son import spectrogramme, scores_temporels, colonnes_valides
from experience_faussaire import random_U
from experience_son import ATTAQUES, FALSIFS, charger

SORTIE = "resultats/cles_son.json"
SEUIL, S_GROS, S_FIN = 30.0, 0.845, 0.55           # app/moteur.py, son-0.1
CHOISIES = ("0,6 s remplacées par un passage du même son", "1 s rendue muette")
CANAUX = ("moyenne", "texture", "orientation")


def schema(cle):
    rng = np.random.default_rng(2000 + cle)
    sec = lambda: CantorAddressing(random_U(rng, 0.005), 4, Ux=random_U(rng, 0.005))
    return Schema([Canal(m, m, sec()) for m in CANAUX])


def tache(args):
    cle, nom = args
    sch, sons = schema(cle), charger()
    x, sr = sons[nom]
    noms = list(sons)
    autre = sons[noms[(noms.index(nom) + 7) % len(noms)]]
    if autre[1] != sr:
        from experience_son import resample_poly
        autre = (resample_poly(autre[0], sr, autre[1]), sr)
    ref = fingerprint(spectrogramme(x, sr)[0], sch)
    out = []
    cas = [("authentique", a, f(x, sr)) for a, f in ATTAQUES.items()]
    cas += [("falsification", f, (FALSIFS[f](x, sr, autre[0])[0], sr)) for f in CHOISIES]
    for genre, variante, (y, s2) in cas:
        img, _ = spectrogramme(y, s2)
        xa, p, acc_g = aligner(img, ref, sch)
        q = fingerprint(xa, sch)
        t = taux_par_niveau(ref, q)
        sc = scores_temporels(ref, q, sch, colonnes_valides(p)[0])
        out.append({"cle": cle, "nom": nom, "genre": genre, "variante": variante,
                    "acc_g": float(acc_g), "acc_f": float(np.mean([t[("moyenne", 3)][0], t[("moyenne", 4)][0]])),
                    **{k: float(v) for k, v in sc.items()}})
    return out


def connu(r):
    return r["acc_g"] >= S_GROS and r["acc_f"] >= S_FIN


def bilan(R):
    cles, noms = sorted({r["cle"] for r in R}), sorted({r["nom"] for r in R})
    A = [r for r in R if r["genre"] == "authentique"]
    F = [r for r in R if r["genre"] == "falsification"]
    print(f"{len(noms)} sons × {len(cles)} clés ; {len(A)} copies authentiques, {len(F)} falsifications\n")
    print(f"1) Règle actuelle de l'appli (seuil {SEUIL:.0f}), copies authentiques")
    print(f"   {'copie':34}{'fausse alerte':>14}{'« inconnu »':>13}")
    for v in ATTAQUES:
        L = [r for r in A if r["variante"] == v]
        print(f"   {v:34}{sum(connu(r) and r['total'] > SEUIL for r in L):>8} / {len(L)}"
              f"{sum(not connu(r) for r in L):>7} / {len(L)}")
    fa = [r for r in A if connu(r) and r["total"] > SEUIL]
    inc = [r for r in A if not connu(r)]
    print(f"   {'total':34}{len(fa):>8} / {len(A)}{len(inc):>7} / {len(A)}")
    par_cle = Counter(r["cle"] for r in fa)
    print("   fausses alertes par clé :", " ".join(str(par_cle[c]) for c in cles),
          f"(min {min(par_cle[c] for c in cles)}, médiane {np.median([par_cle[c] for c in cles]):.1f}, "
          f"max {max(par_cle[c] for c in cles)}, sur {len(A) // len(cles)} copies par clé)")
    print("   sons les plus touchés :", ", ".join(f"{n} {k}" for n, k in Counter(r["nom"] for r in fa).most_common(8)))
    print("   falsifications (alerte / « inconnu ») :")
    for v in CHOISIES:
        L = [r for r in F if r["variante"] == v]
        print(f"     {v:44}{sum(connu(r) and r['total'] > SEUIL for r in L)} / "
              f"{sum(not connu(r) for r in L)}  sur {len(L)}")

    print("\n2) Seuil refait, validation croisée à deux facteurs (clés ET sons séparés)")
    demi = lambda L: (set(L[::2]), set(L[1::2]))
    C, N = demi(cles), demi(noms)
    n_fa = n_a = n_d = n_f = 0
    for i in (0, 1):
        for j in (0, 1):
            s = max(r["total"] for r in A if connu(r) and r["cle"] in C[i] and r["nom"] in N[j])
            test = lambda L: [r for r in L if r["cle"] in C[1 - i] and r["nom"] in N[1 - j]]
            a, f = test(A), test(F)
            x, d = sum(connu(r) and r["total"] > s for r in a), sum(connu(r) and r["total"] > s for r in f)
            print(f"   seuil {s:6.1f} : fausses alertes {x}/{len(a)}, falsifications en alerte {d}/{len(f)}")
            n_fa, n_a, n_d, n_f = n_fa + x, n_a + len(a), n_d + d, n_f + len(f)
    print(f"   total : fausses alertes {n_fa}/{n_a}, falsifications en alerte {n_d}/{n_f}")

    print("\n3) Part de la clé et du son dans le score « total » (log, copies authentiques reconnues)")
    for v in ATTAQUES:
        L = [r for r in A if r["variante"] == v and connu(r)]
        y = np.log(np.maximum([r["total"] for r in L], 0.1))
        tot = y.var()
        part = {}
        for k in ("cle", "nom"):
            g = {}
            for r, t in zip(L, y):
                g.setdefault(r[k], []).append(t)
            part[k] = sum(len(z) * (np.mean(z) - y.mean()) ** 2 for z in g.values()) / len(y) / tot
        print(f"   {v:34} clé {part['cle']:.2f}, son {part['nom']:.2f}, reste (dont leur interaction) "
              f"{1 - part['cle'] - part['nom']:.2f}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "bilan":
        return bilan(json.load(open(SORTIE, encoding="utf-8")))
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    t0 = time.time()
    taches = [(c, nom) for c in range(n) for nom in charger()]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 4)) as ex:
        R = [r for lot in ex.map(tache, taches, chunksize=2) for r in lot]
    with open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(R, f, ensure_ascii=False, separators=(",", ":"))
    print(f"durée {(time.time() - t0) / 60:.1f} min")
    bilan(R)


if __name__ == "__main__":
    main()
