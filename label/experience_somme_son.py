#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Son : H_fenêtres ⊕ H_continuité (br.somme-verdict-son, dep.fenetres-continuite).

Pour les mêmes copies authentiques et les mêmes clés que experience_cles_son.py, on calcule le score du
test de continuité et on le compare au score « total » du détecteur par fenêtres (relu dans
resultats/cles_son.json). Les deux facteurs sont calculés séparément, puis recombinés comme dans l'appli.
Le bon certificat est supposé connu. Les sons sont les mêmes que pour les réglages précédents.

Usage : python experience_somme_son.py [nombre de clés, 20 par défaut]   (écrit resultats/somme_son.json)
        python experience_somme_son.py bilan
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from cantor_label import fingerprint
from cantor_label.continuite import analyser, montage
from cantor_label.son import spectrogramme
from dependances import tester
from experience_son import ATTAQUES, charger
from experience_cles_son import SEUIL, connu, schema, SORTIE as FENETRES

SORTIE = "resultats/somme_son.json"


def tache(args):
    cle, nom = args
    sch, (x, sr) = schema(cle), charger()[nom]
    ref = fingerprint(spectrogramme(x, sr)[0], sch)
    out = []
    for variante, f in ATTAQUES.items():
        img, duree = spectrogramme(*f(x, sr))
        r = analyser(img, ref, sch, duree)
        out.append({"cle": cle, "nom": nom, "variante": variante, "score": r["score"],
                    "accord2": r["accord2"], "montage": montage(r)})
    return out


def bilan(C):
    F = {(r["cle"], r["nom"], r["variante"]): r
         for r in json.load(open(FENETRES, encoding="utf-8")) if r["genre"] == "authentique"}
    C = [c for c in C if (c["cle"], c["nom"], c["variante"]) in F]
    n = len(C)
    f = np.array([connu(F[c["cle"], c["nom"], c["variante"]]) and
                  F[c["cle"], c["nom"], c["variante"]]["total"] > SEUIL for c in C])
    c = np.array([r["montage"] for r in C])
    print(f"{n} copies authentiques ({len({r['cle'] for r in C})} clés × {len({r['nom'] for r in C})} sons × {len(ATTAQUES)} copies)\n")
    print("1) Fausses alertes, limites actuelles de l'appli, bon certificat connu")
    print(f"   H_fenêtres seul                              {f.sum()} / {n}")
    print(f"   H_continuité seul (appliqué à toutes les copies) {c.sum()} / {n}")
    print(f"   les deux sur la même copie                   {(f & c).sum()} / {n} "
          f"(attendu si indépendants : {f.mean() * c.mean() * n:.2f})")
    print(f"   recombinés (au moins une alerte)             {(f | c).sum()} / {n}")
    if min(f.sum(), c.sum()) < 10:
        print("   Trop peu d'alertes d'un côté pour juger la dépendance des ALERTES : on regarde les SCORES.")
    cles = sorted({r["cle"] for r in C})
    print("\n2) Dépendance des scores selon la clé, à son et copie fixés (permutation de clés entières)")
    for titre, variantes in [("toutes les copies", list(ATTAQUES))] + [(v, [v]) for v in ATTAQUES]:
        D = {}
        for r in C:
            if r["variante"] in variantes:
                D.setdefault((r["nom"], r["variante"]), {})[r["cle"]] = r["score"]
        strates = [s for s in sorted(D) if len(D[s]) == len(cles)]
        a = [[F[k, s[0], s[1]]["total"] for s in strates] for k in cles]
        b = [[D[s][k] for s in strates] for k in cles]
        (stat, p), = tester({"fenêtres": a, "continuité": b}).values()
        print(f"   {titre:34} corrélation des rangs {stat:+.3f}, p = {p:.4f} ({len(strates)} strates)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "bilan":
        return bilan(json.load(open(SORTIE, encoding="utf-8")))
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    t0 = time.time()
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 4)) as ex:
        C = [r for lot in ex.map(tache, [(k, nom) for k in range(n) for nom in charger()], chunksize=2) for r in lot]
    with open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(C, f, ensure_ascii=False, separators=(",", ":"))
    print(f"durée {(time.time() - t0) / 60:.1f} min")
    bilan(C)


if __name__ == "__main__":
    main()
