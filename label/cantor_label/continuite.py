# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Test de continuité : coupes et insertions dans un son (recalage par morceaux).

L'empreinte lit le spectrogramme ramené à N = 512 colonnes, quelle que soit la durée.
Une coupe ou une insertion a donc DEUX effets sur la copie :
- un étirement uniforme s = durée de l'original / durée de la copie (inconnu : le
  certificat ne contient pas la durée) ;
- un saut du décalage à l'endroit du montage.

On compare deux explications, où x est une colonne de l'original et x' sa place dans la copie :
  H1 (continue)   x' = s x + o
  H2 (un montage) x' = s x + o1 avant le point c, puis x' = s x + o2 après.
     o2 > o1 : insertion.  o2 < o1 : coupe ; les (o1 - o2)/s colonnes de l'original
     retirées n'existent pas dans la copie, elles ne comptent ni pour ni contre.

Accord d'une colonne = bits fiables d'accord - bits fiables en désaccord : il vaut 0 en
moyenne pour un contenu sans rapport. Score = (accord H2 - accord H1) / racine(nombre de bits).
Les bits sont relus directement aux positions x' (sommes cumulées), sans rééchantillonner
l'image : l'empreinte et les certificats existants ne changent pas."""
from __future__ import annotations
import numpy as np
from .empreinte import N_CANON, Schema, normalize, _base_maps

N = N_CANON
S_MIN, S_MAX = 0.62, 1.62                # étirements essayés (progression géométrique)
S_GROS, S_FIN = 1.02, 1.005              # pas de l'étirement : recherche rapide, puis fine
O_GROS, O_FIN = 4.0, 2.0                 # pas des décalages, en colonnes
PISTES = 3                               # étirements affinés, pour CHACUNE des deux explications
ROGNE, AJOUT = 48.0, 16.0                # rognage / ajout toléré à chaque bout, en colonnes
SAUT_MIN = 8.0                           # plus petit saut considéré (colonnes ; ≈ 1,6 % de la copie)
SEG_MIN = 64                             # chaque morceau couvre au moins 1/8 de l'original
NIVEAUX = (3, 4)
# Limites de décision de l'appli, choisies APRÈS une première série de experience_coupes.py
# (copies authentiques : score <= 0,42 ; sons inconnus : accord2 <= 0,26), avec marge :
# on préfère manquer un montage qu'accuser à tort. À RECALIBRER sur un jeu séparé.
SEUIL_SCORE, SEUIL_ACCORD = 1.5, 0.30

_CARTES = {"moyenne": ("lum",), "texture": ("hp2",), "orientation": ("ex", "ey")}


class _Lecteur:
    """Relit les bits fins de la copie pour un étirement et plusieurs décalages."""

    def __init__(self, maps, ref, canaux):
        self.blocs, self.total = [], 0
        for c in canaux:
            for l in c.niveaux:
                if l not in NIVEAUX or (c.nom, l) not in ref:
                    continue
                bits, _, rel = ref[(c.nom, l)]
                lo, hi = c.addr.pixel_bounds(l, N, "y")
                cumuls = []
                for nom in _CARTES[c.mesure]:
                    Sy = np.vstack([np.zeros((1, N)), maps[nom].cumsum(0)])
                    lignes = (Sy[hi] - Sy[lo]) / (hi - lo)[:, None]
                    cumuls.append(np.hstack([np.zeros((lignes.shape[0], 1)), lignes.cumsum(1)]))
                lox, hix = c.addr.pixel_bounds(l, N, "x")
                ix = c.addr.index_map(l, N, "x")
                larg = np.bincount(ix[ix >= 0], minlength=lox.size).astype(float)
                self.blocs.append((c.mesure, c.addr.b, bits, rel, cumuls, lox, hix, ix, larg))
                self.total += int(rel.sum())

    @staticmethod
    def _interp(C, pos):
        i = np.minimum(pos.astype(int), N - 1)
        f = pos - i
        return C[:, i] * (1 - f) + C[:, i + 1] * f

    def accords(self, s, decalages):
        """-> tableau (nombre de décalages, N) : accord par colonne de l'original."""
        o = np.asarray(decalages, float)[:, None]
        W = np.zeros((o.size, N))
        for mesure, b, bits, rel, cumuls, lox, hix, ix, larg in self.blocs:
            a, z = s * lox[None] + o, s * hix[None] + o
            dedans = (a >= 0) & (z <= N)
            a, z = np.clip(a, 0, N), np.clip(z, 0, N)
            m = [(self._interp(C, z) - self._interp(C, a)) / np.maximum(z - a, 1e-6) for C in cumuls]
            if mesure == "moyenne":
                M = m[0]
            elif mesure == "texture":
                M = np.log(np.maximum(m[0], 0) + 1.0)
            else:
                M = np.log(np.maximum(m[0], 0) + 1.0) - np.log(np.maximum(m[1], 0) + 1.0)
            ny, K, nx = M.shape
            blocs = M.transpose(1, 0, 2).reshape(K, ny // b, b, nx // b, b)
            d = (blocs - blocs.mean(axis=(2, 4), keepdims=True)).reshape(K, ny, nx)
            accord = np.where((d > 0) == bits[None], 1.0, -1.0) * rel[None]
            # un bit compare une cellule à ses sœurs : toutes doivent exister dans la copie
            ok = np.repeat(dedans.reshape(K, nx // b, b).all(axis=2), b, axis=1)
            par_cellule = accord.sum(axis=1) * ok
            col = ix >= 0
            W[:, col] += par_cellule[:, ix[col]] / larg[ix[col]]
        return W


def _grille_s():
    k = int(np.floor(np.log(S_MAX) / np.log(S_GROS)))
    k0 = int(np.ceil(np.log(S_MIN) / np.log(S_GROS)))
    return S_GROS ** np.arange(k0, k + 1)


def _essayer(L, s, pas):
    """Pour un étirement s : (accord de H1, accord de H2, paramètres de H2)."""
    fin = N * (1 - s)                           # décalage qui fait coïncider les fins
    bas, haut = min(-ROGNE, fin - AJOUT), max(AJOUT, fin + ROGNE)
    o = np.arange(np.floor(bas / pas), np.ceil(haut / pas) + 1) * pas
    P = np.hstack([np.zeros((o.size, 1)), L.accords(s, o).cumsum(1)])
    h1, h2, par = float(P[:, N].max()), -np.inf, None
    cs = np.arange(SEG_MIN, N - SEG_MIN + 1)
    i1 = np.flatnonzero((o >= -ROGNE) & (o <= AJOUT))
    for k2 in np.flatnonzero((o >= fin - AJOUT) & (o <= fin + ROGNE)):
        for k1 in i1:
            j = o[k2] - o[k1]
            if abs(j) < SAUT_MIN:
                continue
            trou = int(round(max(0.0, -j) / s))
            c = cs[:max(0, cs.size - trou)]     # c + trou <= N - SEG_MIN
            if c.size == 0:
                continue
            v = P[k1, c] + P[k2, N] - P[k2, c + trou]
            m = int(v.argmax())
            if v[m] > h2:
                h2, par = float(v[m]), (float(s), float(o[k1]), float(o[k2]), int(c[m]))
    return h1, h2, par


def montage(r):
    """Le résultat de analyser() révèle-t-il une coupe ou une insertion ?"""
    return bool(r["type"] and r["score"] > SEUIL_SCORE and r["accord2"] > SEUIL_ACCORD)


def analyser(image, ref, schema, duree):
    """-> dict(score, type, saut_s, instant_s, fin_s, accord1, accord2, etirement).
    Les instants sont en secondes DANS LA COPIE. Pour une coupe, instant_s == fin_s."""
    canaux = Schema.of(schema).canaux
    maps = _base_maps(normalize(image))
    # 1) recherche rapide, sur le seul canal d'index
    L = _Lecteur(maps, ref, canaux[:1])
    gros = [(s, *_essayer(L, s, O_GROS)[:2]) for s in _grille_s()]
    # 2) recherche fine, sur tous les canaux, autour des meilleures pistes de H1 ET de H2 ;
    #    chaque étirement essayé sert aux deux (un H1 mal cherché gonflerait le score)
    pistes = {1.0}
    for col in (1, 2):
        pistes |= {float(g[0]) for g in sorted(gros, key=lambda g: -g[col])[:PISTES]}
    fins = sorted({round(s * S_FIN ** k, 6) for s in pistes for k in (-2, -1, 0, 1, 2)})
    L = _Lecteur(maps, ref, canaux)
    h1, h2, par = -np.inf, -np.inf, None
    for s in fins:
        a, b, p = _essayer(L, s, O_FIN)
        h1 = max(h1, a)
        if b > h2:
            h2, par = b, p
    T = max(L.total, 1)
    out = {"accord1": h1 / T, "accord2": h2 / T, "score": float((h2 - h1) / np.sqrt(T)), "type": None}
    if par is not None:
        s, o1, o2, c = par
        t0 = float(np.clip((s * c + o1) / N * duree, 0, duree))
        j = float((o2 - o1) / N * duree)
        out.update(type="insertion" if j > 0 else "coupe", saut_s=abs(j), instant_s=t0,
                   fin_s=min(duree, t0 + j) if j > 0 else t0, etirement=s)
    return out
