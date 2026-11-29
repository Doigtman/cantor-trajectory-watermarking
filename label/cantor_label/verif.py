# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Vérification : profondeur d'authenticité + localisation par adresses."""
from __future__ import annotations
import numpy as np
from .empreinte import fingerprint


def taux_par_niveau(ref, q):
    """Taux d'accord des bits fiables, et z-score contre le hasard (p=1/2)."""
    out = {}
    for l in sorted(ref):
        bits, _, rel = ref[l]
        n = int(rel.sum())
        k = int((q[l][0][rel] == bits[rel]).sum())
        out[l] = (k / n, (k - n / 2) / np.sqrt(n / 4), n)
    return out


def profondeur_authenticite(taux, seuil=0.80):
    """Plus grand niveau L tel que tous les niveaux <= L dépassent le seuil."""
    L = 0
    for l in sorted(taux):
        if taux[l][0] >= seuil:
            L = l
        else:
            break
    return L


def carte_alteration(ref, q, addr, niveau_carte=2):
    """Taux de désaccord, par cellule de niveau `niveau_carte`, des bits fiables
    de ses descendants (niveaux plus fins). Renvoie un tableau (b^n, b^n)."""
    b = addr.b
    n = b ** niveau_carte
    err = np.zeros((n, n)); cnt = np.zeros((n, n))
    for l in sorted(ref):
        if l <= niveau_carte:
            continue
        bits, _, rel = ref[l]
        bad = (q[l][0] != bits) & rel
        f = b ** (l - niveau_carte)
        err += bad.reshape(n, f, n, f).sum(axis=(1, 3))
        cnt += rel.reshape(n, f, n, f).sum(axis=(1, 3))
    return err / np.maximum(cnt, 1)


def carte_pixels(ref, q, schema, niveau_min=3, N=None):
    """Carte des désaccords dans l'espace des pixels, tous canaux confondus :
    chaque bit fin fiable en désaccord « colore » sa cellule (le produit
    F_y x F_x de son canal). Renvoie (taux par pixel, nombre de bits par pixel)."""
    from .empreinte import N_CANON, Schema
    N = N or N_CANON
    schema = Schema.of(schema)
    err = np.zeros((N, N)); cnt = np.zeros((N, N))
    for c in schema.canaux:
        for l in c.niveaux:
            if l < niveau_min:
                continue
            key = (c.nom, l) if (c.nom, l) in ref else l
            bits, _, rel = ref[key]
            bad = ((q[key][0] != bits) & rel).astype(float)
            iy, ix = c.addr.index_map(l, N, "y"), c.addr.index_map(l, N, "x")
            ok = (iy[:, None] >= 0) & (ix[None, :] >= 0)
            sub = np.ix_(np.maximum(iy, 0), np.maximum(ix, 0))
            err += np.where(ok, bad[sub], 0.0)
            cnt += np.where(ok, rel.astype(float)[sub], 0.0)
    return err / np.maximum(cnt, 1), cnt


def _warp(x, p):
    """Rééchantillonne x : p = (dx, dy, sx, sy, angle_deg), autour du centre."""
    from scipy.ndimage import affine_transform
    dx, dy, sx, sy, a = p
    N = x.shape[0]; c = (N - 1) / 2
    t = np.deg2rad(a)
    R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    A = R @ np.diag([sy, sx])
    off = np.array([c + dy, c + dx]) - A @ np.array([c, c])
    return affine_transform(x, A, offset=off, order=1, mode="nearest")


def aligner(image, ref, schema, niveaux=(2, 3)):
    """Recalage du grossier vers le fin : on cherche la petite transformation
    (translation, échelle par axe, rotation) qui maximise l'accord des niveaux
    grossiers du canal d'index, qui survivent aux dégradations. Les niveaux fins
    sont ensuite lus sur l'image recalée. Recherche locale gloutonne."""
    from .empreinte import Schema, Canal, normalize
    schema = Schema.of(schema)
    c0 = schema.canaux[0]
    probe = Schema([Canal(c0.nom, c0.mesure, c0.addr, niveaux)])
    x = normalize(image)

    def acc(p):
        q = fingerprint(_warp(x, p), probe)
        return np.mean([np.mean(q[k][0][ref[k][2]] == ref[k][0][ref[k][2]]) for k in q])

    p = np.array([0, 0, 1, 1, 0], float)
    best = acc(p)
    for step in ([4, 4, .02, .02, 1.0], [2, 2, .01, .01, .5], [1, 1, .005, .005, .25]):
        improved = True
        while improved:
            improved = False
            for i in range(5):
                for sgn in (-1, 1):
                    cand = p.copy(); cand[i] += sgn * step[i]
                    v = acc(cand)
                    if v > best + 1e-9:
                        p, best, improved = cand, v, True
    return _warp(x, p), p, best


def score_contraste(carte, W=128, pas=16):
    """Pire fenêtre de W px moins la médiane des fenêtres : une dégradation
    globale (compression, décalage) s'annule, une retouche locale ressort.
    Renvoie (score, (ligne, colonne) du centre de la pire fenêtre)."""
    from scipy.ndimage import uniform_filter
    w = uniform_filter(carte, W, mode="nearest")[W // 2:-W // 2:pas, W // 2:-W // 2:pas]
    i, j = np.unravel_index(w.argmax(), w.shape)
    return float(w.max() - np.median(w)), (W // 2 + i * pas, W // 2 + j * pas)


def scores_par_canal(ref, q, schema, niveau_min=3):
    """Un score de contraste par canal : chaque canal décide pour lui-même,
    pour qu'un canal neutralisé par le faussaire ne dilue pas les autres."""
    from .empreinte import Schema
    schema = Schema.of(schema)
    out = {}
    for c in schema.canaux:
        one = Schema([c])
        sub = {k: v for k, v in ref.items() if k[0] == c.nom}
        subq = {k: v for k, v in q.items() if k[0] == c.nom}
        out[c.nom] = score_contraste(carte_pixels(sub, subq, one, niveau_min)[0])[0]
    return out


def verifier(registre, image, rec=None, seuil=0.80):
    q = fingerprint(image, registre.schema_or_addr)
    if rec is None:
        rec, _ = registre.rechercher(image)
    ref = registre.empreinte(rec)
    taux = taux_par_niveau(ref, q)
    out = {"id": rec["id"], "signature_ok": registre.signature_valide(rec), "taux": taux}
    if registre.legacy:
        out["profondeur"] = profondeur_authenticite(taux, seuil)
        out["carte"] = carte_alteration(ref, q, registre.addr)
    else:
        # profondeur sur le canal d'index (moyenne) ; carte en pixels sur tous les canaux
        c0 = registre.schema.canaux[0].nom
        out["profondeur"] = profondeur_authenticite({l: v for (c, l), v in taux.items() if c == c0}, seuil)
        out["carte"] = carte_pixels(ref, q, registre.schema)[0]
    return out
