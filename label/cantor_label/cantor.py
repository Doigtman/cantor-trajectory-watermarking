# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Adressage de Cantor : une partition monochrome U de [0,1] (union finie
d'intervalles ouverts disjoints) donne, par ablation itérée, une fractale
tronquée dont les composantes connexes au niveau p sont indexées par un
nombre en base b (b = nombre de composantes conservées), à p chiffres.

En 2D on prend le produit F x F : une cellule de niveau p a pour adresse
une paire de mots de p chiffres (ou un mot de p chiffres en base b^2).

`U = []` avec `b` sous-intervalles égaux donne la grille régulière
(sans trous) qui sert de témoin.
"""
from __future__ import annotations
import numpy as np


def kept_components(U, b_regular=3):
    """Composantes conservées [0,1] \\ U (fermés), triées. U vide -> b morceaux égaux."""
    if not U:
        e = np.linspace(0, 1, b_regular + 1)
        return [(float(e[i]), float(e[i + 1])) for i in range(b_regular)]
    out, cur = [], 0.0
    for a, b in sorted(U):
        if a > cur:
            out.append((cur, a))
        cur = max(cur, b)
    if cur < 1:
        out.append((cur, 1.0))
    return out


def _levels(K, depth):
    out = [[(0.0, 1.0)]]
    for _ in range(depth):
        nxt = []
        for a, c in out[-1]:
            L = c - a
            nxt.extend((a + L * x0, a + L * x1) for x0, x1 in K)
        out.append(nxt)
    return out


class CantorAddressing:
    """Arbre d'adresses d'une fractale de Cantor produit F_y x F_x, tronquée à `depth`.
    `U` définit F_y (lignes) ; `Ux` (facultatif) définit F_x (colonnes).
    Les deux facteurs doivent avoir le même nombre b de composantes."""

    def __init__(self, U, depth=4, b_regular=3, name=None, Ux=None):
        self.U = [tuple(map(float, u)) for u in U]
        self.Ux = None if Ux is None else [tuple(map(float, u)) for u in Ux]
        self.K = kept_components(self.U, b_regular)
        Kx = self.K if Ux is None else kept_components(self.Ux, b_regular)
        assert len(Kx) == len(self.K), "F_x et F_y doivent avoir la même base"
        self.b = len(self.K)
        self.depth = depth
        self.name = name or ("cantor" if U else "grille")
        # intervals[l] = liste des b^l intervalles de niveau l, ordonnés par adresse
        self.intervals = _levels(self.K, depth)          # axe des lignes (y)
        self.intervals_x = _levels(Kx, depth)            # axe des colonnes (x)

    def address(self, level, i, j):
        """Adresse lisible d'une cellule : paires de chiffres (ligne,colonne) en base b."""
        digs = []
        for _ in range(level):
            digs.append(f"{i % self.b}{j % self.b}")
            i //= self.b; j //= self.b
        return ".".join(reversed(digs)) or "∅"

    def pixel_bounds(self, level, N, axis="y"):
        """Bornes entières [lo, hi) des intervalles de niveau `level` sur N pixels."""
        iv = np.array((self.intervals if axis == "y" else self.intervals_x)[level])
        lo = np.floor(iv[:, 0] * N).astype(int)
        hi = np.maximum(np.ceil(iv[:, 1] * N).astype(int), lo + 1)
        # on arrondit vers l'intérieur pour garder les trous (bandes de garde)
        lo2 = np.ceil(iv[:, 0] * N).astype(int)
        hi2 = np.floor(iv[:, 1] * N).astype(int)
        ok = hi2 > lo2
        lo[ok], hi[ok] = lo2[ok], hi2[ok]
        return lo, np.minimum(hi, N)

    def index_map(self, level, N, axis="y"):
        """Pour chaque pixel de l'axe : indice de l'intervalle de niveau `level`
        qui le contient, ou -1 s'il tombe dans un trou."""
        lo, hi = self.pixel_bounds(level, N, axis)
        idx = -np.ones(N, dtype=int)
        for k, (a, c) in enumerate(zip(lo, hi)):
            idx[a:c] = k
        return idx

    def params(self):
        return {"U": self.U, "Ux": self.Ux, "depth": self.depth, "b": self.b, "nom": self.name}

    def used_fraction(self, level=None):
        level = self.depth if level is None else level
        sy = sum(c - a for a, c in self.intervals[level])
        sx = sum(c - a for a, c in self.intervals_x[level])
        return sx * sy
