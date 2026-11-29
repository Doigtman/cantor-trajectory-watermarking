# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Empreinte hiérarchique indexée par adresses de Cantor.

Pour chaque cellule parente de niveau l-1, ses b^2 enfants de niveau l
reçoivent un bit : « la luminance moyenne de l'enfant dépasse la moyenne
des enfants ». Ce bit est invariant aux changements globaux de luminosité
et de contraste. Les bits des niveaux grossiers ne dépendent que de grandes
régions : c'est l'auto-similarité qui les rend résistants à la compression.

Le registre garde aussi, pour chaque bit, un drapeau « fiable » (marge
au-dessus du quantile q du niveau) : la vérification ne compte que ces bits.
"""
from __future__ import annotations
import numpy as np
from PIL import Image

N_CANON = 512


def normalize(img) -> np.ndarray:
    """Image (PIL, chemin ou tableau) -> luminance float N_CANON x N_CANON."""
    if isinstance(img, np.ndarray):
        a = img.astype(np.float64)
        if a.ndim == 3:
            a = a[..., :3] @ np.array([0.299, 0.587, 0.114])
        if a.max() <= 1.0:
            a = a * 255
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    elif not isinstance(img, Image.Image):
        img = Image.open(img)
    g = img.convert("L").resize((N_CANON, N_CANON), Image.BILINEAR)
    return np.asarray(g, dtype=np.float64)


def _cell_means(img, lo, hi, lo_x=None, hi_x=None):
    """Moyennes des rectangles [lo_i,hi_i) x [lox_j,hix_j) via image intégrale."""
    lo_x = lo if lo_x is None else lo_x
    hi_x = hi if hi_x is None else hi_x
    S = np.zeros((img.shape[0] + 1, img.shape[1] + 1))
    S[1:, 1:] = img.cumsum(0).cumsum(1)
    r0, r1 = lo[:, None], hi[:, None]
    c0, c1 = lo_x[None, :], hi_x[None, :]
    tot = S[r1, c1] - S[r0, c1] - S[r1, c0] + S[r0, c0]
    area = (r1 - r0) * (c1 - c0)
    return tot / area


# ---------- canaux de mesure ----------
# Chaque canal lit l'image à travers SON produit de Cantor F_y x F_x.
# Un canal = (nom, mesure, adressage, niveaux). La mesure transforme les
# cartes de base en une valeur par cellule ; le bit compare la cellule à la
# moyenne de ses b^2 sœurs (même règle pour tous les canaux).

def _base_maps(x):
    from scipy.ndimage import gaussian_filter
    s = gaussian_filter(x, 1.0)                  # lissage : robustesse JPEG
    gy, gx = np.gradient(s)
    hp = s - gaussian_filter(s, 3.0)             # détail local (passe-haut)
    return {"lum": x, "ex": gx * gx, "ey": gy * gy, "hp2": hp * hp}


def _measure(kind, maps, lo, hi, lox, hix):
    m = lambda k: _cell_means(maps[k], lo, hi, lox, hix)
    if kind == "moyenne":
        return m("lum")
    if kind == "texture":                        # énergie de détail (log)
        return np.log(m("hp2") + 1.0)
    if kind == "orientation":                    # contours plutôt horizontaux ou verticaux
        ex, ey = m("ex"), m("ey")
        return np.log(ex + 1.0) - np.log(ey + 1.0)
    raise ValueError(kind)


class Canal:
    def __init__(self, nom, mesure, addr, niveaux=None):
        self.nom, self.mesure, self.addr = nom, mesure, addr
        self.niveaux = list(niveaux or range(1, addr.depth + 1))

    def params(self):
        return {"nom": self.nom, "mesure": self.mesure, "niveaux": self.niveaux,
                "adressage": self.addr.params()}


class Schema:
    """Ensemble de canaux. Une clé d'empreinte est (nom_canal, niveau)."""

    def __init__(self, canaux):
        self.canaux = canaux
        self.addr = canaux[0].addr           # canal d'index (recherche dans le registre)
        self.name = "+".join(c.nom for c in canaux)

    @staticmethod
    def of(x):
        if isinstance(x, Schema):
            return x
        return Schema([Canal("moyenne", "moyenne", x)])

    def params(self):
        return [c.params() for c in self.canaux]

    def keys(self):
        return [(c.nom, l) for c in self.canaux for l in c.niveaux]

    def canal(self, nom):
        return next(c for c in self.canaux if c.nom == nom)


def fingerprint(img, schema, q=0.25):
    """Renvoie {(canal, niveau): (bits, marges, fiables)} ; tableaux (b^l, b^l).
    Avec un CantorAddressing seul (ancien usage), les clés sont les niveaux."""
    legacy = not isinstance(schema, Schema)
    schema = Schema.of(schema)
    x = normalize(img)
    N = x.shape[0]
    maps = _base_maps(x)
    out = {}
    for c in schema.canaux:
        b = c.addr.b
        for l in c.niveaux:
            lo, hi = c.addr.pixel_bounds(l, N, "y")
            lox, hix = c.addr.pixel_bounds(l, N, "x")
            M = _measure(c.mesure, maps, lo, hi, lox, hix)
            n = b ** (l - 1)
            blocks = M.reshape(n, b, n, b)
            d = (blocks - blocks.mean(axis=(1, 3), keepdims=True)).reshape(b ** l, b ** l)
            marg = np.abs(d)
            out[l if legacy else (c.nom, l)] = (d > 0, marg, marg > np.quantile(marg, q))
    return out


def pack(fp):
    """Sérialise bits + drapeaux de fiabilité (2 bits par cellule), dans l'ordre des clés."""
    chunks = []
    for k in fp:
        bits, _, rel = fp[k]
        chunks.append(np.packbits(bits.ravel()))
        chunks.append(np.packbits(rel.ravel()))
    return b"".join(c.tobytes() for c in chunks)


def unpack(blob, schema):
    legacy = not isinstance(schema, Schema)
    schema = Schema.of(schema)
    fp, off = {}, 0
    for c in schema.canaux:
        b = c.addr.b
        for l in c.niveaux:
            n = (b ** l) ** 2
            nb = (n + 7) // 8
            bits = np.unpackbits(np.frombuffer(blob[off:off + nb], np.uint8))[:n].astype(bool)
            off += nb
            rel = np.unpackbits(np.frombuffer(blob[off:off + nb], np.uint8))[:n].astype(bool)
            off += nb
            shape = (b ** l, b ** l)
            fp[l if legacy else (c.nom, l)] = (bits.reshape(shape), None, rel.reshape(shape))
    return fp
