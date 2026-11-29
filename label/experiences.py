#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Expériences : adressage de Cantor (avec trous = bandes de garde) contre
grille régulière (mêmes base, profondeur et nombre de bits), sous compression
JPEG, désalignements, flou et retouche locale ; plus images non apparentées.

Lancer :  python experiences.py      (sorties dans resultats/)
"""
import io, json, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from skimage import data

from cantor_label import CantorAddressing, Registre, verifier, fingerprint, taux_par_niveau

OUT = Path("resultats"); OUT.mkdir(exist_ok=True)
DEPTH = 4
# partition monochrome : deux trous centrés aux tiers, 3 composantes conservées
GAP = 0.10
U_CANTOR = [(1/3 - GAP/2, 1/3 + GAP/2), (2/3 - GAP/2, 2/3 + GAP/2)]
SCHEMES = {"cantor": CantorAddressing(U_CANTOR, DEPTH, name="cantor"),
           "grille": CantorAddressing([], DEPTH, b_regular=3, name="grille")}

NAMES = ["astronaut", "camera", "chelsea", "coffee", "rocket", "moon", "brick",
         "grass", "gravel", "hubble_deep_field", "immunohistochemistry", "page",
         "retina", "logo", "colorwheel"]


def load_images():
    imgs = {}
    for n in NAMES:
        try:
            a = getattr(data, n)()
        except Exception:
            continue
        if a.ndim == 3 and a.shape[2] == 4:
            a = a[..., :3]
        if a.dtype != np.uint8:
            a = (255 * (a - a.min()) / (np.ptp(a) + 1e-9)).astype(np.uint8)
        im = Image.fromarray(a).convert("RGB")
        imgs[n] = im
    return imgs


# ---------- attaques ----------
def jpeg(im, q):
    b = io.BytesIO(); im.save(b, "JPEG", quality=q); b.seek(0)
    return Image.open(b).convert("RGB")


def crop_border(im, frac):
    w, h = im.size; dx, dy = int(w * frac), int(h * frac)
    return im.crop((dx, dy, w - dx, h - dy)).resize((w, h), Image.BICUBIC)


def shift(im, frac):
    w, h = im.size; dx = int(w * frac)
    return im.crop((dx, 0, w, h)).resize((w, h), Image.BICUBIC)


def rotate(im, deg):
    return im.rotate(deg, Image.BICUBIC)


def downup(im, s):
    w, h = im.size
    return im.resize((int(w * s), int(h * s)), Image.BILINEAR).resize((w, h), Image.BICUBIC)


ATTACKS = {
    "original": lambda im: im,
    "jpeg90": lambda im: jpeg(im, 90), "jpeg70": lambda im: jpeg(im, 70),
    "jpeg50": lambda im: jpeg(im, 50), "jpeg30": lambda im: jpeg(im, 30),
    "jpeg15": lambda im: jpeg(im, 15), "jpeg5": lambda im: jpeg(im, 5),
    "reduction25%": lambda im: jpeg(downup(im, 0.25), 70),
    "flou_r2": lambda im: im.filter(ImageFilter.GaussianBlur(2)),
    "recadrage1%": lambda im: crop_border(im, 0.01), "recadrage3%": lambda im: crop_border(im, 0.03),
    "decalage1%": lambda im: shift(im, 0.01), "decalage2%": lambda im: shift(im, 0.02),
    "rotation1deg": lambda im: rotate(im, 1), "rotation3deg": lambda im: rotate(im, 3),
}


def tamper(im, other, box=(0.55, 0.20, 0.80, 0.45)):
    """Remplace une zone (fractions x0,y0,x1,y1) par la même zone d'une autre image."""
    w, h = im.size
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    out = im.copy()
    patch = other.resize((w, h)).crop((x0, y0, x1, y1))
    out.paste(patch, (x0, y0))
    return out, box


def main():
    imgs = load_images()
    print(f"{len(imgs)} images : {', '.join(imgs)}")
    names = list(imgs)
    results = {s: {a: [] for a in ATTACKS} for s in SCHEMES}
    negatives = {s: [] for s in SCHEMES}
    lookup_ok = {s: {a: 0 for a in ATTACKS} for s in SCHEMES}

    for sname, addr in SCHEMES.items():
        root = OUT / f"registre_{sname}"
        shutil.rmtree(root, ignore_errors=True)
        reg = Registre(root, addr)
        recs = {}
        for n, im in imgs.items():
            b = io.BytesIO(); im.save(b, "PNG")
            recs[n] = reg.enregistrer(im, b.getvalue(), label=n)
        size = len(json.loads((root / f"{recs[names[0]]['id']}.json").read_text())["empreinte"]) * 3 // 4
        print(f"\n[{sname}] empreinte : {size} octets / image ; fraction de pixels utilisée au niveau {DEPTH} : "
              f"{addr.used_fraction():.2f}")

        for n, im in imgs.items():
            for an, f in ATTACKS.items():
                att = f(im)
                v = verifier(reg, att, recs[n])
                results[sname][an].append({l: v["taux"][l][0] for l in v["taux"]} | {"prof": v["profondeur"]})
                found, _ = reg.rechercher(att)
                lookup_ok[sname][an] += int(found["id"] == recs[n]["id"])
            # négatifs : chaque image contre l'enregistrement des autres
            for m in names:
                if m == n:
                    continue
                v = verifier(reg, im, recs[m])
                negatives[sname].append({l: v["taux"][l][0] for l in v["taux"]} | {"prof": v["profondeur"]})

    # ---------- tableau ----------
    lines = []
    def row(*c): lines.append("| " + " | ".join(map(str, c)) + " |")
    row("attaque", *[f"{s} : accord N1/N2/N3/N4 (prof. moy.)" for s in SCHEMES], *[f"{s} : retrouvée" for s in SCHEMES])
    row(*["---"] * (1 + 2 * len(SCHEMES)))
    for an in ATTACKS:
        cells = []
        for s in SCHEMES:
            R = results[s][an]
            acc = "/".join(f"{np.mean([r[l] for r in R]):.2f}" for l in range(1, DEPTH + 1))
            cells.append(f"{acc} ({np.mean([r['prof'] for r in R]):.1f})")
        found = [f"{lookup_ok[s][an]}/{len(imgs)}" for s in SCHEMES]
        row(an, *cells, *found)
    cells = []
    for s in SCHEMES:
        R = negatives[s]
        acc = "/".join(f"{np.mean([r[l] for r in R]):.2f}" for l in range(1, DEPTH + 1))
        cells.append(f"{acc} ({np.mean([r['prof'] for r in R]):.1f}, max {max(r['prof'] for r in R)})")
    row("**non apparentée**", *cells, "—", "—")
    table = "\n".join(lines)
    print("\n" + table)
    (OUT / "tableau.md").write_text(table, encoding="utf-8")
    json.dump({"results": results, "negatives": negatives, "lookup": lookup_ok},
              open(OUT / "resultats.json", "w"), default=float)
    return imgs, results, negatives


if __name__ == "__main__":
    main()
