#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""br.canaux-son / dep.canaux-son : les scores des trois canaux du son varient-ils ensemble avec la clé ?

Relit resultats/cles_son.json (experience_cles_son.py), sans recalcul. Copies authentiques seulement,
strates = (son, copie), tests de dependances.py (deux à deux ET à trois, permutation de clés entières).

Ce que les données ne peuvent PAS séparer : les trois canaux sont lus sur une image recalée avec le seul
canal « moyenne » (verif.aligner). Une dépendance observée peut donc venir du recalage commun autant que
des canaux eux-mêmes. « Sans rognage » retire les copies où ce recalage compte le plus.

Usage : python experience_canaux_son.py   (≈ 1 min)
"""
import json, sys
import numpy as np
from dependances import tester
from experience_cles_son import CANAUX, SORTIE
from experience_son import ATTAQUES

ROGNAGE = "rognage 0,3 s début et fin"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    R = [r for r in json.load(open(SORTIE, encoding="utf-8")) if r["genre"] == "authentique"]
    cles = sorted({r["cle"] for r in R})
    D = {(r["cle"], r["nom"], r["variante"]): r for r in R}
    noms = sorted({r["nom"] for r in R})
    print(f"{len(cles)} clés, {len(noms)} sons ; statistique = moyenne du produit des rangs (par son et copie)")
    lots = [("toutes les copies", list(ATTAQUES)), ("sans rognage", [v for v in ATTAQUES if v != ROGNAGE])]
    lots += [(v, [v]) for v in ATTAQUES]
    n_tests = 0
    for titre, variantes in lots:
        strates = [(n, v) for n in noms for v in variantes]
        M = {c: [[D[(k, n, v)][c] for n, v in strates] for k in cles] for c in CANAUX}
        print(f"\n{titre} ({len(strates)} strates)")
        for grp, (s, p) in tester(M).items():
            n_tests += 1
            print(f"   {' × '.join(grp):32} {s:+.3f}   p = {p:.4f}")
    print(f"\n{n_tests} tests, sans correction : environ {0.05 * n_tests:.0f} p ≤ 0,05 attendus par hasard. "
          f"Avec la correction de Bonferroni, seuil de {0.05 / n_tests:.4f}.")


if __name__ == "__main__":
    main()
