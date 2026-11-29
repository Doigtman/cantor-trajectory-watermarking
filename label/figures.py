#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Figures du README. Les chiffres de la figure 2 sont ceux de
resultats/faussaire.txt (sortie de experience_faussaire.py, graine 2026)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from skimage import data
from PIL import Image

from cantor_label import CantorAddressing, fingerprint, normalize, taux_par_niveau, carte_alteration
from cantor_label.empreinte import N_CANON
from experience_faussaire import random_U, correct_means
from experiences import tamper

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, SURF = "#0b0b0b", "#52514e", "#fcfcfb"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": "#d6d5d0",
                     "figure.facecolor": SURF, "axes.facecolor": SURF,
                     "axes.spines.top": False, "axes.spines.right": False})
DEPTH = 4


def fig_demo():
    rng = np.random.default_rng(2026)
    random_U(rng, 0.02)                       # même tirage que l'expérience B
    secret = CantorAddressing(random_U(rng, 0.005), DEPTH)
    grid = CantorAddressing([], DEPTH)
    shown = CantorAddressing([(0.28, 0.38), (0.62, 0.72)], 2)   # trous visibles, pour l'illustration

    im = Image.fromarray(data.astronaut()); other = Image.fromarray(data.coffee())
    forged, box = tamper(im, other)
    x0, x1 = normalize(im), normalize(forged)
    y = np.clip(correct_means(x1, x0, *grid.pixel_bounds(DEPTH, N_CANON)), 0, 255)

    fig, ax = plt.subplots(1, 4, figsize=(14, 3.9))
    ax[0].imshow(x0, cmap="gray", vmin=0, vmax=255)
    lo, hi = shown.pixel_bounds(2, N_CANON)
    for i in range(len(lo)):
        for j in range(len(lo)):
            ax[0].add_patch(Rectangle((lo[j], lo[i]), hi[j] - lo[j], hi[i] - lo[i],
                                      fill=False, ec=ORANGE, lw=0.8))
    for (i, j) in [(0, 0), (4, 4), (8, 2)]:
        ax[0].text(lo[j] + 3, lo[i] + 14, shown.address(2, i, j), color="white", fontsize=8,
                   bbox=dict(fc=INK, ec="none", alpha=0.75, pad=1.5))
    ax[0].set_title("Adresses de Cantor (niveau 2)\nlignes.colonnes en base 3", fontsize=10)

    ax[1].imshow(y, cmap="gray", vmin=0, vmax=255)
    bx = [b * N_CANON for b in box]
    ax[1].add_patch(Rectangle((bx[0], bx[1]), bx[2] - bx[0], bx[3] - bx[1], fill=False, ec=ORANGE, lw=1.5, ls="--"))
    ax[1].set_title("Falsifiée : zone remplacée, puis moyennes\nrecalées sur la grille publique", fontsize=10)

    for k, (addr, name, col) in enumerate([(grid, "Registre à grille publique", BLUE),
                                           (secret, "Registre à partition de Cantor secrète", AQUA)]):
        ref, q = fingerprint(x0, addr), fingerprint(y, addr)
        carte = carte_alteration(ref, q, addr, niveau_carte=2)
        lo, hi = addr.pixel_bounds(2, N_CANON)
        heat = np.zeros((N_CANON, N_CANON))
        for i in range(len(lo)):
            for j in range(len(lo)):
                heat[lo[i]:hi[i], lo[j]:hi[j]] = carte[i, j]
        a = ax[2 + k]
        a.imshow(y, cmap="gray", vmin=0, vmax=255, alpha=0.55)
        h = a.imshow(np.ma.masked_less(heat, 0.08), cmap="Oranges", vmin=0, vmax=0.5, alpha=0.85)
        verdict = "retouche détectée" if carte.max() > 0.15 else "rien détecté"
        a.set_title(f"{name}\n→ {verdict} (max {carte.max():.2f})", fontsize=10)
    for a in ax:
        a.set_xticks([]); a.set_yticks([])
        for s in a.spines.values(): s.set_visible(False)
    cb = fig.colorbar(h, ax=ax[2:], fraction=0.025, pad=0.01)
    cb.set_label("bits fins en désaccord")
    fig.savefig("figures/fig_demo.png", dpi=130, bbox_inches="tight")


def fig_resultats():
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    gaps = [0.005, 0.02, 0.05, 0.10]
    acc = [0.948, 0.933, 0.926, 0.907]
    ax[0].axhline(0.953, color=BLUE, lw=2, ls="--")
    ax[0].text(0.1, 0.955, "grille régulière (sans trous)", color=INK2, ha="right", va="bottom", fontsize=9)
    ax[0].plot(gaps, acc, color=AQUA, lw=2, marker="o", ms=8, mec=SURF, mew=2)
    ax[0].text(0.052, 0.915, "partition de Cantor secrète", color=INK2, fontsize=9)
    ax[0].set_xlabel("largeur des trous de la partition monochrome")
    ax[0].set_ylabel("accord moyen des bits (niveaux 1 à 4)")
    ax[0].set_title("A. Les trous coûtent de la robustesse\n(JPEG 5 et 15, flou, décalage, rotation, recadrage)",
                    fontsize=10, loc="left")
    ax[0].set_ylim(0.89, 0.96); ax[0].grid(axis="y", color="#ecebe7")

    strat = ["retouche\nbrute", "recalée sur\nla grille", "recalée sur\nun Cantor deviné",
             "recalée sur\nblocs 8 px", "recalée sur\nblocs 4 px"]
    g = [0.50, 0.02, 0.40, 0.22, 0.09]
    c = [0.39, 0.23, 0.33, 0.19, 0.09]
    xx = np.arange(len(strat)); w = 0.36
    b1 = ax[1].bar(xx - w / 2 - 0.01, g, w, color=BLUE, label="registre : grille publique")
    b2 = ax[1].bar(xx + w / 2 + 0.01, c, w, color=AQUA, label="registre : Cantor secret (trous 0,005)")
    ax[1].bar_label(b1, labels=[f"{v:.2f}" if i == 1 else "" for i, v in enumerate(g)], fontsize=9, color=INK)
    ax[1].bar_label(b2, labels=[f"{v:.2f}" if i == 1 else "" for i, v in enumerate(c)], fontsize=9, color=INK)
    ax[1].axhline(0.01, color=INK2, lw=1, ls=":", label="niveau de fond (hors zone)")
    ax[1].set_xticks(xx, strat, fontsize=8.5)
    ax[1].set_ylabel("désaccord dans la zone retouchée")
    ax[1].set_title("B. Faussaire adaptatif : la partition secrète\nempêche de viser le découpage", fontsize=10, loc="left")
    ax[1].legend(frameon=False, fontsize=9); ax[1].grid(axis="y", color="#ecebe7")
    fig.tight_layout()
    fig.savefig("figures/fig_resultats.png", dpi=130, bbox_inches="tight")


if __name__ == "__main__":
    import os; os.makedirs("figures", exist_ok=True)
    fig_demo(); fig_resultats()
    print("figures/fig_demo.png, figures/fig_resultats.png")
