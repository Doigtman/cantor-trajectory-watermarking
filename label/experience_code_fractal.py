"""br.code-fractal-signe, étape p1 (jumelle Claude, 2 décembre 2026).

Décision éclairée (écrite AVANT l'essai) : si, sous un code fractal signé (Jacquin : bloc 8x8 ← bloc 16x16
réduit, 8 isométries, contraste, luminosité), la retouche locale ne ressort PAS nettement au-dessus de la
compression JPEG, ou ne fait pas mieux qu'un témoin simple de même taille (4 moyennes signées par bloc),
alors la branche ne mérite pas p2 (propagation) sous cette forme : il faudrait changer de mesure.
« Nettement » : à un seuil qui ne donne aucune fausse alerte de bloc sur JPEG q=75 (calibré sur la moitié
des images, testé sur l'autre), au moins la moitié des blocs retouchés sont détectés.

Score par bloc :
- fractal : erreur de collage de l'image vérifiée moins l'erreur de collage de l'original (signée aussi) ;
- fractal_abs : valeur absolue de cet écart (variante ajoutée après le premier passage : un flou BAISSE l'erreur) ;
- témoin : écart RMS des 4 moyennes 4x4 du bloc (signées) — même nombre de valeurs par bloc.

Images : scikit-image (data) en niveaux de gris, et, si on passe --videos DOSSIER, des images extraites des
vidéos de l'auteur (jamais copiées dans le dépôt ; seuls les chiffres sortent).
"""
import argparse, io, json, sys, time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from skimage import data, color, transform

B = 8  # taille des blocs image (range)


def gris(img):
    if img.ndim == 3:
        img = color.rgb2gray(img[..., :3])
        return img * 255.0
    return img.astype(float) * (255.0 / max(1, img.max())) if img.max() > 255 else img.astype(float)


def charger(videos):
    imgs = {}
    for nom in ["camera", "astronaut", "coffee", "chelsea", "brick", "grass", "gravel", "moon"]:
        im = gris(getattr(data, nom)())
        imgs[nom] = transform.resize(im, (256, 256), anti_aliasing=True, preserve_range=True)
    if videos:
        for p in sorted(Path(videos).glob("*.png")):
            im = np.asarray(Image.open(p).convert("L"), float)
            imgs["video_" + p.stem] = transform.resize(im, (216, 384), anti_aliasing=True, preserve_range=True)
    return imgs


def isometries(blocs):  # blocs (n, 8, 8) -> (n*8, 8, 8)
    out = []
    for k in range(4):
        r = np.rot90(blocs, k, axes=(1, 2))
        out += [r, r[:, :, ::-1]]
    return np.stack(out, 1).reshape(-1, B, B)


def domaines(x):
    H, W = x.shape
    pos = [(i, j) for i in range(0, H - 2 * B + 1, B) for j in range(0, W - 2 * B + 1, B)]
    d = np.stack([x[i:i + 2 * B, j:j + 2 * B].reshape(B, 2, B, 2).mean((1, 3)) for i, j in pos])
    return isometries(d).reshape(len(pos) * 8, B * B)


def ranges(x):
    H, W = x.shape
    return x[:H // B * B, :W // B * B].reshape(H // B, B, W // B, B).swapaxes(1, 2).reshape(-1, B * B)


def coder(x):
    D, R = domaines(x), ranges(x)
    Dc = D - D.mean(1, keepdims=True)
    Rc = R - R.mean(1, keepdims=True)
    n2 = (Dc ** 2).sum(1)
    best = np.zeros(len(R), int)
    for a in range(0, len(R), 256):
        P = Rc[a:a + 256] @ Dc.T
        s = np.clip(np.where(n2 > 1e-9, P / np.maximum(n2, 1e-9), 0), -1, 1)
        err = (Rc[a:a + 256] ** 2).sum(1, keepdims=True) - 2 * s * P + s * s * n2
        best[a:a + 256] = err.argmin(1)
    s = np.clip(np.where(n2[best] > 1e-9, (Rc * Dc[best]).sum(1) / np.maximum(n2[best], 1e-9), 0), -1, 1)
    o = R.mean(1) - s * D[best].mean(1)
    return best, s, o


def erreur_collage(x, code):
    best, s, o = code
    pred = s[:, None] * domaines(x)[best] + o[:, None]
    return np.sqrt(((ranges(x) - pred) ** 2).mean(1))


def temoin(x):
    r = ranges(x).reshape(-1, 2, 4, 2, 4)
    return r.mean((2, 4)).reshape(-1, 4)


def jpeg(x, q):
    buf = io.BytesIO()
    Image.fromarray(np.clip(x, 0, 255).round().astype(np.uint8)).save(buf, "JPEG", quality=q)
    return np.asarray(Image.open(buf), float)


def decaler(x, d=1):
    return np.pad(x, ((d, 0), (d, 0)), mode="edge")[:-d or None, :-d or None]


def retouches(x, rng):
    """Trois retouches locales, chacune seule. Rend (nom, image, masque des blocs touchés)."""
    H, W = x.shape
    out = []
    for nom in ["copie-deplacement", "flou", "eclaircir"]:
        t = 24 if nom != "flou" else 32
        i, j = rng.integers(0, H - t), rng.integers(0, W - t)
        y = x.copy()
        if nom == "copie-deplacement":
            a, b = rng.integers(0, H - t), rng.integers(0, W - t)
            y[i:i + t, j:j + t] = x[a:a + t, b:b + t]
        elif nom == "flou":
            y[i:i + t, j:j + t] = gaussian_filter(x, 2)[i:i + t, j:j + t]
        else:
            y[i:i + t, j:j + t] = np.clip(x[i:i + t, j:j + t] + 12, 0, 255)
        m = np.zeros((H // B, W // B), bool)
        m[i // B:(i + t - 1) // B + 1, j // B:(j + t - 1) // B + 1] = True
        # blocs vraiment modifiés (une copie d'une zone plate sur une zone plate peut ne rien changer)
        diff = np.abs(ranges(y) - ranges(x)).max(1).reshape(m.shape) > 0.5
        out.append((nom, y, (m & diff).ravel()))
    return out


def scores(y, ref):
    code, e0, t0 = ref
    sf = erreur_collage(y, code) - e0
    st = np.sqrt(((temoin(y) - t0) ** 2).mean(1))
    return sf, st, np.abs(sf)


def recaler(y, ref):
    """Le vérifieur essaie les décalages de -2 à 2 pixels et garde celui de plus petite médiane."""
    meilleur = None
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            z = np.roll(y, (dy, dx), (0, 1))
            sf, st, sa = scores(z, ref)
            if meilleur is None or np.median(sa) < meilleur[0]:
                meilleur = (np.median(sa), sf, st, sa)
    return meilleur[1:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--videos", default=None)
    ap.add_argument("--sortie", default="label/resultats/code_fractal")
    a = ap.parse_args()
    rng = np.random.default_rng(20261202)
    imgs = charger(a.videos)
    noms = list(imgs)
    lignes = []  # (image, condition, methode, score bloc, retouché?)
    t_code = []
    for nom in noms:
        x = imgs[nom]
        t = time.time()
        code = coder(x)
        t_code.append(time.time() - t)
        ref = (code, erreur_collage(x, code), temoin(x))
        conds = {f"jpeg{q}": (jpeg(x, q), None) for q in (90, 75, 50)}
        conds["decalage1"] = (decaler(x), None)
        for rnom, y, m in retouches(x, rng):
            conds[rnom] = (y, m)
            conds[rnom + "+jpeg75"] = (jpeg(y, 75), m)
        for c, (y, m) in conds.items():
            sf, st, sa = scores(y, ref)
            m = np.zeros(len(sf), bool) if m is None else m
            lignes.append((nom, c, sf, st, m, sa))
        sf, st, sa = recaler(decaler(x), ref)
        lignes.append((nom, "decalage1+recalage", sf, st, np.zeros(len(sf), bool), sa))

    # calibration du seuil sur la moitié des images (une sur deux), test sur l'autre
    calib = set(noms[0::2])
    res = {"images": noms, "calibration": sorted(calib), "secondes_codage": dict(zip(noms, np.round(t_code, 2).tolist())), "methodes": {}}
    txt = [__doc__.strip().splitlines()[0], "",
           "Note : pour une retouche, « autres blocs en alerte » = blocs non retouchés ; pour le code fractal, ce sont",
           "les blocs dont la SOURCE est retouchée (propagation, étape p2), pas des fausses alertes au sens strict.", "", f"Images : {len(noms)} (calibration : {', '.join(sorted(calib))})",
           f"Codage fractal : {np.mean(t_code):.1f} s par image en moyenne", ""]
    for cal, k, meth in [(cal, k, meth) for cal in ("jpeg75", "jpeg50")
                         for k, meth in ((2, "fractal"), (5, "fractal_abs"), (3, "temoin"))]:
        seuil = max(l[k].max() for l in lignes if l[0] in calib and l[1] == cal)
        R = {"seuil": float(seuil), "calibre_sur": cal}
        meth = f"{meth} (seuil {cal})"
        txt.append(f"== {meth} : seuil = max des blocs sur {cal} (images de calibration) = {seuil:.2f}")
        conds = list(dict.fromkeys(l[1] for l in lignes))
        for c in conds:
            L = [l for l in lignes if l[1] == c and l[0] not in calib]
            sains = np.concatenate([l[k][~l[4]] for l in L])
            touch = np.concatenate([l[k][l[4]] for l in L])
            fa = float((sains > seuil).mean())
            img_fa = sum(bool((l[k][~l[4]] > seuil).any()) for l in L)
            det = float((touch > seuil).mean()) if len(touch) else None
            img_det = sum(bool((l[k][l[4]] > seuil).any()) for l in L if l[4].any())
            R[c] = {"fausses_alertes_blocs": fa, "images_avec_fausse_alerte": img_fa, "images_test": len(L),
                    "blocs_retouches": int(len(touch)), "detection_blocs": det, "images_retouche_vue": img_det}
            lib = "autres blocs en alerte" if len(touch) else "fausses alertes"
            s = f"  {c:24s} {lib} {100 * fa:5.2f} % des blocs ({img_fa}/{len(L)} images)"
            if det is not None:
                s += f" | retouche : {100 * det:5.1f} % des {len(touch)} blocs ({img_det}/{len(L)} images)"
            txt.append(s)
        res["methodes"][meth] = R
        txt.append("")
    Path(a.sortie + ".json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf8")
    Path(a.sortie + ".txt").write_text("\n".join(txt) + "\n", encoding="utf8")
    print("\n".join(txt))


if __name__ == "__main__":
    main()
