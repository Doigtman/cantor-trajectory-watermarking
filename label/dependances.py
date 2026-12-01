# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Tests de dépendance entre scores, à deux et à trois (pas seulement deux à deux).

Données : pour chaque facteur, un tableau (clés × strates). Une strate = un couple (son, copie).
Dans chaque strate, les scores deviennent des rangs entre les clés, centrés et réduits : les différences
entre sons faciles et difficiles ne peuvent donc pas créer de dépendance. On ne mesure que ce qui varie
AVEC LA CLÉ.

- deux à deux : moyenne de r1·r2 (corrélation des rangs) ;
- à trois : moyenne de r1·r2·r3. Elle vaut 0 en moyenne si les trois facteurs sont indépendants, mais
  elle peut aussi valoir 0 pour des facteurs dépendants. Un écart à 0 ne dit pas à lui seul si la
  dépendance à trois s'ajoute à des dépendances deux à deux.

Hypothèse testée (p) : les facteurs sont tous indépendants entre les clés. On permute les CLÉS ENTIÈRES
(même permutation pour toutes les strates d'un facteur, permutation différente par facteur), car les
strates partagent les mêmes clés et les mêmes sons : elles ne sont pas des essais indépendants.
p = (1 + nombre de permutations au moins aussi extrêmes) / (1 + nombre de permutations), bilatéral.
Aucune correction pour le nombre de tests : des p proches de 0,05 sont fragiles."""
from __future__ import annotations
from itertools import combinations
import numpy as np
from scipy.stats import rankdata


def rangs(M):
    """Rangs par strate (colonne), centrés et réduits. Les strates constantes deviennent 0."""
    R = rankdata(M, axis=0)
    R -= R.mean(0)
    s = R.std(0)
    return np.where(s > 0, R / np.where(s > 0, s, 1), 0.0)


def tester(facteurs, n_perm=2000, graine=0):
    """facteurs : dict nom -> tableau (clés, strates). Renvoie {groupe: (statistique, p)}."""
    R = {k: rangs(np.asarray(v, float)) for k, v in facteurs.items()}
    noms = list(R)
    n = next(iter(R.values())).shape[0]
    rng = np.random.default_rng(graine)
    out = {}
    for taille in (2, 3):
        for grp in combinations(noms, taille):
            stat = lambda X: float(np.mean(np.prod(X, axis=0)))
            obs = stat([R[g] for g in grp])
            pire = sum(abs(stat([R[grp[0]]] + [R[g][rng.permutation(n)] for g in grp[1:]])) >= abs(obs) - 1e-12
                       for _ in range(n_perm))
            out[grp] = (obs, (1 + pire) / (1 + n_perm))
    return out


def temoins(n=20, strates=60, graine=1):
    """Témoins synthétiques : le test doit réagir au XOR (indépendants deux à deux, dépendants à trois)."""
    rng = np.random.default_rng(graine)
    indep = {k: rng.normal(size=(n, strates)) for k in "ABC"}
    x, y = rng.normal(size=(n, strates)), rng.normal(size=(n, strates))
    z = np.abs(rng.normal(size=(n, strates))) * np.sign(x) * np.sign(y)
    return {"indépendants": tester(indep, 500), "signe(C) = signe(A)·signe(B)": tester({"A": x, "B": y, "C": z}, 500)}


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for nom, res in temoins().items():
        print(nom)
        for grp, (s, p) in res.items():
            print(f"   {' × '.join(grp):10} statistique {s:+.3f}, p = {p:.3f}")
