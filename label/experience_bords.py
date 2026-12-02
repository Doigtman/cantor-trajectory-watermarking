#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""br.montages-bords : coupes et insertions de 1,5 s selon leur position, et deux coupes dans un même son.

Limites de l'appli inchangées (continuite.SEUIL_SCORE et SEUIL_ACCORD) ; bon certificat connu ; test de
continuité seul, sans le détecteur par fenêtres. Témoins légitimes : copie rognée de 1,5 s au début ou à
la fin, qui ne doit PAS être signalée. Clés : graines 2000 et 2001 (experience_cles_son.schema). Mêmes
22 sons que pour les réglages précédents : ce n'est pas un jeu indépendant.
« type juste » : la bonne nature (coupe ou insertion) ET l'instant à 0,5 s près, parmi les détections.

Usage : python experience_bords.py [nombre de processus]   (écrit resultats/bords.json)
        python experience_bords.py bilan
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from cantor_label import fingerprint
from cantor_label.continuite import analyser, montage
from cantor_label.son import spectrogramme
from experience_coupes import couper, inserer
from experience_son import charger
from experience_cles_son import schema

SORTIE, D, CLES = "resultats/bords.json", 1.5, (0, 1)
POSITIONS = (0.05, 0.10, 0.15, 0.20, 0.30, 0.50, 0.70, 0.80, 0.85, 0.90, 0.95)


def tache(args):
    cle, nom = args
    sons = charger()
    sch, (x, sr) = schema(cle), sons[nom]
    noms = list(sons)
    autre, sa = sons[noms[(noms.index(nom) + 7) % len(noms)]]
    if sa != sr:
        from scipy.signal import resample_poly
        autre = resample_poly(autre, sr, sa)
    ref = fingerprint(spectrogramme(x, sr)[0], sch)
    k = int(D * sr)
    cas = [("rognage légitime", "début", None, x[k:]), ("rognage légitime", "fin", None, x[:-k])]
    for pos in POSITIONS:
        y, t = couper(x, sr, D, pos)
        cas.append(("coupe", pos, t, y))
        y, t = inserer(x, sr, D, pos, autre)
        cas.append(("insertion", pos, t, y))
    y, t = couper(x, sr, D, 0.6)               # deux coupes : à 60 %, puis à 25 % de ce qui reste
    y, _ = couper(y, sr, D, 0.25)
    cas.append(("deux coupes", "25 % et 60 %", None, y))
    out = []
    for genre, pos, vrai, y in cas:
        img, duree = spectrogramme(y, sr)
        r = analyser(img, ref, sch, duree)
        out.append({"cle": cle, "nom": nom, "genre": genre, "pos": pos, "vrai": vrai, "duree": duree,
                    "score": r["score"], "accord2": r["accord2"], "type": r["type"],
                    "instant_s": r.get("instant_s"), "vu": montage(r)})
    return out


def bilan(R):
    print(f"{len({r['nom'] for r in R})} sons × {len({r['cle'] for r in R})} clés\n")
    vu = lambda L: f"{sum(r['vu'] for r in L):>3} / {len(L)}"
    juste = lambda L, g: sum(r["vu"] and r["type"] == g and abs(r["instant_s"] - r["vrai"]) <= 0.5 for r in L)
    print("position   coupe vue (juste)     insertion vue (juste)")
    for p in POSITIONS:
        C, I = ([r for r in R if r["genre"] == g and r["pos"] == p] for g in ("coupe", "insertion"))
        print(f"  {100 * p:3.0f} %     {vu(C)} ({juste(C, 'coupe')})          {vu(I)} ({juste(I, 'insertion')})")
    print()
    for g, p in (("rognage légitime", "début"), ("rognage légitime", "fin"), ("deux coupes", "25 % et 60 %")):
        L = [r for r in R if r["genre"] == g and r["pos"] == p]
        fautes = sorted({r["nom"] for r in L if r["vu"]})
        print(f"{g}, {p} : signalé {vu(L)}" + (f" ({', '.join(fautes)})" if g.startswith("rognage") and fautes else ""))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "bilan":
        return bilan(json.load(open(SORTIE, encoding="utf-8")))
    t0 = time.time()
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as ex:
        R = [r for lot in ex.map(tache, [(c, n) for c in CLES for n in charger()]) for r in lot]
    with open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(R, f, ensure_ascii=False, separators=(",", ":"))
    print(f"durée {(time.time() - t0) / 60:.1f} min")
    bilan(R)


if __name__ == "__main__":
    main()
