#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Point 1 : caractéristiques fines + produits de Cantor indépendants par canal.

Registres comparés (aucun ne modifie l'image : tout se passe à la lecture) :
  G   grille publique, canal moyenne
  C1  Cantor secret, canal moyenne
  C3= Cantor secret, 3 canaux (moyenne, texture, orientation) sur la MÊME partition
  C3x Cantor secret, 3 canaux, chacun lu à travers SON produit F_y x F_x
      (6 partitions secrètes indépendantes : les canaux visent des zones différentes)

Faussaires : connaissent tout (méthode, mesures, image originale) sauf les partitions.
Décision : on fait glisser une fenêtre de 128 px sur la carte des désaccords ;
le seuil est le plus haut score observé sur les images AUTHENTIQUES attaquées
(JPEG 30, flou, décalage 1 %, réduction) => 0 fausse alarme sur ce jeu, par construction.
"""
import io
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
from cantor_label import CantorAddressing, Canal, Schema, fingerprint, normalize, carte_pixels
from cantor_label.verif import scores_par_canal, aligner
import sys
ALIGN = "--sans-recalage" not in sys.argv
from cantor_label.empreinte import N_CANON
from experiences import load_images, ATTACKS, tamper
from experience_faussaire import random_U

DEPTH = 4
W = 128  # fenêtre de décision (= taille de la retouche)


def schemas(rng):
    g = CantorAddressing([], DEPTH, name="grille")
    sec = lambda: CantorAddressing(random_U(rng, 0.005), DEPTH, Ux=random_U(rng, 0.005))
    p = sec()
    S = {
        "G   grille publique, moyenne": Schema([Canal("moyenne", "moyenne", g)]),
        "C1  Cantor secret, moyenne": Schema([Canal("moyenne", "moyenne", p)]),
        "C3= 3 canaux, même produit": Schema([Canal("moyenne", "moyenne", p),
                                              Canal("texture", "texture", p),
                                              Canal("orientation", "orientation", p)]),
        "C3x 3 canaux, produits distincts": Schema([Canal("moyenne", "moyenne", sec()),
                                                    Canal("texture", "texture", sec()),
                                                    Canal("orientation", "orientation", sec())]),
    }
    return S, g


def blocks(n):
    e = np.arange(0, N_CANON + 1, n)
    return e[:-1], e[1:]


def recale(y, x0, lo, hi, lox=None, hix=None, std=False):
    lox = lo if lox is None else lox; hix = hi if hix is None else hix
    y = y.copy()
    for i in range(len(lo)):
        for j in range(len(lox)):
            sl = (slice(lo[i], hi[i]), slice(lox[j], hix[j]))
            a, b = y[sl], x0[sl]
            if std:
                a = (a - a.mean()) / (a.std() + 1e-6) * b.std() + a.mean()
            y[sl] = a + b.mean() - a.mean()
    return y


def score_max(carte):
    """Score d'une image = pire fenêtre de W px, MOINS le niveau médian des fenêtres.
    Une dégradation globale (compression, décalage) monte partout et s'annule ;
    une retouche est locale et ressort."""
    w = uniform_filter(carte, W, mode="nearest")[W // 2:-W // 2:16, W // 2:-W // 2:16]
    return float(w.max() - np.median(w))


def jpeg_arr(y, q=70):
    b = io.BytesIO(); Image.fromarray(np.clip(y, 0, 255).astype(np.uint8)).save(b, "JPEG", quality=q)
    b.seek(0); return np.asarray(Image.open(b).convert("L"), dtype=np.float64)


def main():
    rng = np.random.default_rng(7)
    imgs = load_images(); names = list(imgs)
    S, g = schemas(rng)
    glo, ghi = g.pixel_bounds(DEPTH, N_CANON)
    forgers = {
        "brute": lambda y, x0: y,
        "moyennes / grille publique": lambda y, x0: recale(y, x0, glo, ghi),
        "moyennes / blocs 4 px": lambda y, x0: recale(y, x0, *blocks(4)),
        "moy.+écart-type / blocs 4 px": lambda y, x0: recale(y, x0, *blocks(4), std=True),
        "moy.+écart-type / blocs 2 px": lambda y, x0: recale(y, x0, *blocks(2), std=True),
    }
    auth_attacks = ["jpeg30", "flou_r2", "decalage1%", "reduction25%"]

    refs = {s: {n: fingerprint(imgs[n], sch) for n in names} for s, sch in S.items()}

    # 1) seuils PAR CANAL : pire score sur images authentiques attaquées
    seuil = {}
    al = (lambda im, s, n, sch: aligner(im, refs[s][n], sch)[0]) if ALIGN else (lambda im, *_: im)
    for s, sch in S.items():
        sc = [scores_par_canal(refs[s][n], fingerprint(al(ATTACKS[a](imgs[n]), s, n, sch), sch), sch)
              for n in names for a in auth_attacks]
        seuil[s] = {c: max(d[c] for d in sc) for c in sc[0]}
    print("Seuils par canal (pire score sur 15 images authentiques x 4 attaques) :")
    for s in S: print(f"  {s:34} " + ", ".join(f"{c} {v:.3f}" for c, v in seuil[s].items()))

    def detecte(s, sch, n, img):
        img = aligner(img, refs[s][n], sch)[0] if ALIGN else img
        d = scores_par_canal(refs[s][n], fingerprint(img, sch), sch)
        return any(d[c] > seuil[s][c] for c in d)

    # 2) faussaires
    print("\nTaux de détection de la retouche (15 images), sans / avec JPEG 70 après falsification")
    print(f"{'faussaire':30} {'écart visuel':>12} | " + " | ".join(f"{s[:3]:>9}" for s in S))
    table = {}
    for fname, f in forgers.items():
        det = {s: [0, 0] for s in S}; vis = []
        for k, n in enumerate(names):
            forged, box = tamper(imgs[n], imgs[names[(k + 3) % len(names)]])
            x0, x1 = normalize(imgs[n]), normalize(forged)
            y = np.clip(f(x1, x0), 0, 255)
            r0, r1 = int(box[1] * N_CANON), int(box[3] * N_CANON)
            c0, c1 = int(box[0] * N_CANON), int(box[2] * N_CANON)
            vis.append(np.sqrt(np.mean((y - x0)[r0:r1, c0:c1] ** 2)))
            for j, yy in enumerate((y, jpeg_arr(y))):
                for s, sch in S.items():
                    det[s][j] += detecte(s, sch, n, yy)
        table[fname] = (det, float(np.mean(vis)))
        print(f"{fname:30} {np.mean(vis):12.1f} | " +
              " | ".join(f"{det[s][0]:>2}/15 {det[s][1]:>2}/15" for s in S))
    print("\n(écart visuel = RMS en niveaux de gris 0-255 entre falsifiée et originale dans la zone ;"
          " ~0 = la retouche n'a plus rien changé)")
    tailles = {s: sum(((sch.canaux[0].addr.b ** l) ** 2) * 2 for c in sch.canaux for l in c.niveaux) // 8
               for s, sch in S.items()}
    print("Taille de l'empreinte : " + ", ".join(f"{s[:3]} {v} o" for s, v in tailles.items()))
    return table, seuil


if __name__ == "__main__":
    main()
