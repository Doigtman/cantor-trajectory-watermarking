#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Deux questions :

A. Robustesse en fonction de la taille des trous (gap), pour une partition
   monochrome SECRÈTE et irrégulière tirée au hasard (= clé), contre la grille.

B. Faussaire adaptatif. Il retouche une zone, puis « corrige » sa retouche pour
   que les moyennes de cellules redeviennent celles de l'original, sur le
   découpage qu'il CROIT être celui du registre. Si le découpage est public
   (grille), la retouche devient invisible pour le registre. Si le découpage est
   une partition de Cantor secrète, il doit deviner.
"""
import numpy as np
from pathlib import Path
from cantor_label import CantorAddressing, fingerprint, normalize, taux_par_niveau, carte_alteration
from cantor_label.empreinte import N_CANON
from experiences import load_images, ATTACKS, tamper

OUT = Path("resultats"); OUT.mkdir(exist_ok=True)
DEPTH = 4


def random_U(rng, gap, b=3):
    """Partition monochrome secrète : b-1 trous de largeur ~gap, positions irrégulières."""
    while True:
        cuts = np.sort(rng.uniform(0.15, 0.85, b - 1))
        if np.all(np.diff(cuts) > 0.15):
            break
    widths = gap * rng.uniform(0.7, 1.3, b - 1)
    return [(float(c - w / 2), float(c + w / 2)) for c, w in zip(cuts, widths)]


def score_depth(addr, imgs, attacks):
    out = []
    for im in imgs.values():
        ref = fingerprint(im, addr)
        for a in attacks:
            t = taux_par_niveau(ref, fingerprint(ATTACKS[a](im), addr))
            out.append(np.mean([t[l][0] for l in t]))
    return float(np.mean(out))


def correct_means(x_forged, x_orig, lo, hi):
    """Ajoute à chaque rectangle la différence de moyenne (original - falsifié)."""
    y = x_forged.copy()
    for i in range(len(lo)):
        for j in range(len(lo)):
            sl = (slice(lo[i], hi[i]), slice(lo[j], hi[j]))
            y[sl] += x_orig[sl].mean() - y[sl].mean()
    return y


def blocks(n_px):
    e = np.arange(0, N_CANON + 1, n_px)
    return e[:-1], e[1:]


def main():
    imgs = load_images()
    rng = np.random.default_rng(2026)
    hard = ["jpeg15", "jpeg5", "flou_r2", "decalage2%", "rotation1deg", "recadrage1%"]

    print("== A. accord moyen (niveaux 1-4) sous attaques dures, selon la largeur des trous ==")
    grid = CantorAddressing([], DEPTH, name="grille")
    print(f"grille publique                 : {score_depth(grid, imgs, hard):.3f}")
    for gap in (0.005, 0.02, 0.05, 0.10):
        s = [score_depth(CantorAddressing(random_U(rng, gap), DEPTH), imgs, hard) for _ in range(3)]
        print(f"Cantor secret, trous ~{gap:<5}    : {np.mean(s):.3f}  (3 clés : {', '.join(f'{v:.3f}' for v in s)})")

    print("\n== B. faussaire adaptatif (retouche d'une zone de 25% x 25%) ==")
    secret = CantorAddressing(random_U(rng, 0.02), DEPTH, name="cantor_secret")
    secret_fin = CantorAddressing(random_U(rng, 0.005), DEPTH, name="cantor_secret_fin")
    print(f"partition secrète U (trous 0.02)  = {[(round(a,3), round(b,3)) for a, b in secret.U]}")
    print(f"partition secrète U' (trous 0.005) = {[(round(a,3), round(b,3)) for a, b in secret_fin.U]}")
    REGS = (("grille", grid), ("cantor", secret), ("cantor_fin", secret_fin))
    names = list(imgs)
    lo_g, hi_g = grid.pixel_bounds(DEPTH, N_CANON)
    strategies = {
        "retouche brute": None,
        "corrige sur la grille publique": (lo_g, hi_g),
        "corrige sur un Cantor deviné": "guess",
        "corrige sur blocs de 8 px": blocks(8),
        "corrige sur blocs de 4 px": blocks(4),
    }
    print(f"{'stratégie du faussaire':34} | {'registre = grille publique':>26} | {'Cantor secret (trous .02)':>26} | {'Cantor secret (trous .005)':>26}")
    print(f"{'':34} | " + " | ".join([f"{'accord N4 / zone / hors':>26}"] * 3))
    rows = {}
    for sname, how in strategies.items():
        res = {k: [] for k, _ in REGS}
        for k, n in enumerate(names):
            im = imgs[n]
            other = imgs[names[(k + 3) % len(names)]]
            forged_im, box = tamper(im, other)
            x0, x1 = normalize(im), normalize(forged_im)
            if how is None:
                y = x1
            elif how == "guess":
                g = CantorAddressing(random_U(rng, 0.02), DEPTH)
                y = correct_means(x1, x0, *g.pixel_bounds(DEPTH, N_CANON))
            else:
                y = correct_means(x1, x0, *how)
            y = np.clip(y, 0, 255)
            for key, addr in REGS:
                ref, q = fingerprint(x0, addr), fingerprint(y, addr)
                t = taux_par_niveau(ref, q)
                carte = carte_alteration(ref, q, addr, niveau_carte=2)
                # cellules de niveau 2 (9x9) dont le centre est dans la zone retouchée
                iv = np.array(addr.intervals[2]); c = iv.mean(axis=1)
                inside = (c >= box[1]) & (c <= box[3]), (c >= box[0]) & (c <= box[2])
                mask = np.outer(inside[0], inside[1])
                res[key].append((t[DEPTH][0], carte[mask].mean(), carte[~mask].mean()))
        rows[sname] = res
        f = lambda r: "{:.2f} / {:.2f} / {:.2f}".format(*np.mean(r, axis=0))
        print(f"{sname:34} | " + " | ".join(f"{f(res[k]):>26}" for k, _ in REGS))
    print("\n(« zone » / « hors zone » = taux de bits fins en désaccord dans les cellules "
          "de niveau 2 qui couvrent / ne couvrent pas la retouche ; ~0.5 = détecté, ~0 = invisible)")
    return rows


if __name__ == "__main__":
    main()
