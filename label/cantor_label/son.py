# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Le son vu comme une image (axe A du cadre v1.0, Partie II §3.2).

Un enregistrement devient un spectrogramme log-mel : lignes = fréquence (aigus en
haut), colonnes = temps. Cette image passe ensuite dans la même chaîne que les
photos (empreinte hiérarchique lue à travers des produits de Cantor secrets,
recalage, décision par canal). Les produits F_y x F_x distincts par canal
réalisent à la fois l'axe B (Cantor sur les fréquences) et l'axe C (Cantor sur
les fenêtres temporelles).

Rien n'est inscrit dans le son : aucune altération audible (mode 4 du cadre)."""
from __future__ import annotations
import io
import numpy as np

SR = 16000            # tout est ramené à 16 kHz mono (bande utile 60 Hz - 7,6 kHz)
N_FFT, HOP = 512, 160  # fenêtres de 32 ms, pas de 10 ms
N_MEL = 96
DYN_DB = 50.0          # dynamique gardée sous le maximum (le reste = plancher : souffle, silences)
DUREE_MIN, DUREE_MAX = 1.0, 600.0


def lire_wav(raw: bytes):
    """WAV (PCM entier ou flottant, mono ou multi-canal) -> (signal float mono, fréquence)."""
    from scipy.io import wavfile
    sr, x = wavfile.read(io.BytesIO(raw))
    x = np.asarray(x)
    if x.dtype.kind == "i":
        x = x.astype(np.float64) / float(np.iinfo(x.dtype).max)
    elif x.dtype.kind == "u":
        x = (x.astype(np.float64) - 128.0) / 128.0
    else:
        x = x.astype(np.float64)
    if x.ndim == 2:
        x = x.mean(axis=1)
    return x, int(sr)


def est_wav(raw: bytes) -> bool:
    return len(raw) > 12 and raw[:4] in (b"RIFF", b"RF64") and raw[8:12] == b"WAVE"


def reechantillonner(x, sr, cible=SR):
    if sr == cible:
        return x
    from math import gcd
    from scipy.signal import resample_poly
    g = gcd(int(sr), cible)
    return resample_poly(x, cible // g, int(sr) // g)


def _banc_mel(n_fft=N_FFT, sr=SR, n_mel=N_MEL, fmin=60.0, fmax=7600.0):
    mel = lambda f: 2595.0 * np.log10(1.0 + f / 700.0)
    inv = lambda m: 700.0 * (10.0 ** (m / 2595.0) - 1.0)
    pts = inv(np.linspace(mel(fmin), mel(fmax), n_mel + 2))
    f = np.linspace(0, sr / 2, n_fft // 2 + 1)
    B = np.zeros((n_mel, f.size))
    for i in range(n_mel):
        a, c, b = pts[i], pts[i + 1], pts[i + 2]
        B[i] = np.clip(np.minimum((f - a) / (c - a), (b - f) / (b - c)), 0, None)
    return B


_MEL = _banc_mel()


def spectrogramme(x, sr):
    """Signal -> spectrogramme log-mel en niveaux 0-255 (float), aigus en haut.
    La normalisation par le maximum rend le résultat insensible au volume."""
    from scipy.signal import stft
    x = reechantillonner(np.asarray(x, float), sr)
    duree = x.size / SR
    if duree < DUREE_MIN:
        raise ValueError(f"enregistrement trop court ({duree:.1f} s ; minimum {DUREE_MIN:.0f} s)")
    if duree > DUREE_MAX:
        raise ValueError(f"enregistrement trop long ({duree / 60:.0f} min ; maximum {DUREE_MAX / 60:.0f} min)")
    _, _, Z = stft(x, SR, window="hann", nperseg=N_FFT, noverlap=N_FFT - HOP, boundary=None, padded=False)
    P = _MEL @ (np.abs(Z) ** 2)
    db = 10.0 * np.log10(P + 1e-12)
    db = np.clip(db, db.max() - DYN_DB, None)
    img = (db - db.min()) / max(db.max() - db.min(), 1e-9) * 255.0
    return img[::-1], duree   # aigus en haut


def image_du_son(raw: bytes):
    """Octets WAV -> (spectrogramme 0-255, durée en s)."""
    x, sr = lire_wav(raw)
    return spectrogramme(x, sr)


# ---------- décision propre au son : le long du temps ----------
# Un montage audio (coupe, insertion, remplacement, mot effacé) occupe un INTERVALLE DE
# TEMPS, sur toutes les fréquences. À l'inverse, un codec ou une ligne téléphonique
# abîment une BANDE DE FRÉQUENCES sur toute la durée. On projette donc la carte des
# désaccords sur l'axe du temps : la seconde dégradation devient uniforme et s'annule,
# le premier ressort. (C'est la « continuité dans le temps » de la Partie II du cadre.)
W_TEMPS = 32          # largeur de la fenêtre glissante, en colonnes (sur 512)
Q_FOND = 25           # niveau de fond = 25e centile du profil (robuste à une coupe)
RETRECI = 2.0         # poids du rétrécissement vers le taux global (en « fenêtres médianes »)
BORD = W_TEMPS        # colonnes ignorées à chaque bout (≈ 6 % de la durée) : un enregistrement
                      # simplement raccourci au début ou à la fin n'est pas compté comme montage


def _profil(ref, q, schema, niveau_min=3, W=W_TEMPS):
    from scipy.ndimage import uniform_filter1d
    from .verif import carte_pixels
    err, cnt = carte_pixels(ref, q, schema, niveau_min)
    e, n = (err * cnt).sum(axis=0), cnt.sum(axis=0)
    E, N = uniform_filter1d(e, W, mode="nearest"), uniform_filter1d(n, W, mode="nearest")
    # Les passages calmes (silences, fins de note) n'ont presque pas de bits fiables : leur taux
    # d'erreur saute au hasard entre 0 et 1. On les « rétrécit » vers le taux global, avec un
    # poids égal au nombre médian de bits par fenêtre : une fenêtre pauvre en bits ne peut plus
    # dominer le score, une fenêtre riche garde son propre taux.
    b = E.sum() / max(N.sum(), 1e-9)
    m = RETRECI * np.median(N)
    return (E + m * b) / (N + m)


def colonnes_valides(params, N=512, W=W_TEMPS):
    """Colonnes de l'image recalée qui proviennent vraiment de la copie. Si la copie a été
    raccourcie au début ou à la fin, le recalage le sait (translation et échelle en temps) :
    ces colonnes-là n'existent pas dans la copie, on les écarte (plus W/2 de marge pour
    le lissage) au lieu de les compter comme un montage. Renvoie (masque, rogné_début, rogné_fin)
    en fraction de la durée de référence."""
    dx, _, sx = params[0], params[1], params[2]
    c = (N - 1) / 2
    j = np.arange(N)
    src = sx * (j - c) + c + dx
    ok = (src >= 0) & (src <= N - 1)
    if not ok.any():
        return ok, 0.0, 0.0
    a, b = int(np.argmax(ok)), int(N - 1 - np.argmax(ok[::-1]))
    m = np.zeros(N, bool); m[min(N, a + W // 2 + BORD_MIN): max(0, b - W // 2 - BORD_MIN + 1)] = True
    return m, a / N, (N - 1 - b) / N


BORD_MIN = 4


def _comptes(ref, q, schema, niveau_min=3, N=512):
    """Par colonne de temps : nombre de bits fiables (n) et de bits fiables en désaccord (e),
    en VRAIS bits (chaque cellule répartit ses bits sur ses colonnes, sans double compte)."""
    from .empreinte import Schema
    e, n = np.zeros(N), np.zeros(N)
    for c in Schema.of(schema).canaux:
        for l in c.niveaux:
            k = (c.nom, l)
            if l < niveau_min or k not in ref:
                continue
            bits, _, rel = ref[k]
            eb = ((q[k][0] != bits) & rel).sum(axis=0).astype(float)
            nb = rel.sum(axis=0).astype(float)
            ix = c.addr.index_map(l, N, "x")
            ok = ix >= 0
            w = np.bincount(ix[ok], minlength=eb.size).astype(float)
            e[ok] += eb[ix[ok]] / w[ix[ok]]
            n[ok] += nb[ix[ok]] / w[ix[ok]]
    return e, n


def _valides(valides, N, W):
    if valides is None or valides.sum() <= W:
        valides = np.zeros(N, bool); valides[BORD:-BORD] = True
    return valides


def _z(e, n, valides, W=W_TEMPS):
    """Écart binomial par fenêtre de W colonnes : (erreurs - attendu) / écart-type attendu.
    Le taux attendu b est le taux médian des fenêtres (la dégradation globale d'une copie).
    Une fenêtre pauvre en bits (silence) a un grand écart-type : elle ne peut pas crier au loup."""
    from scipy.ndimage import uniform_filter1d
    E = uniform_filter1d(e, W, mode="nearest") * W
    Nn = uniform_filter1d(n, W, mode="nearest") * W
    r = E / np.maximum(Nn, 1e-9)
    b = float(np.clip(np.median(r[valides]), 0.02, 0.5))
    return (E - Nn * b) / np.sqrt(Nn * b * (1 - b) + 1.0)


def scores_temporels(ref, q, schema, valides=None, niveau_min=3, W=W_TEMPS):
    """Score par canal et « total » (les trois canaux mis en commun) : le plus grand écart
    binomial d'une fenêtre de temps. La décision porte sur « total »."""
    from .empreinte import Schema
    schema = Schema.of(schema)
    out, E, Nt = {}, 0.0, 0.0
    for c in schema.canaux:
        e, n = _comptes(ref, q, Schema([c]), niveau_min)
        v = _valides(valides, e.size, W)
        out[c.nom] = float(_z(e, n, v, W)[v].max())
        E, Nt = E + e, Nt + n
    v = _valides(valides, E.size, W)
    out["total"] = float(_z(E, Nt, v, W)[v].max())
    return out


def zone_temporelle(ref, q, schema, duree, params=None, valides=None, niveau_min=3, W=W_TEMPS):
    """(début_s, fin_s) de la fenêtre la plus en désaccord, tous canaux, en secondes
    DANS LA COPIE vérifiée (ce que l'utilisateur écoute)."""
    e, n = _comptes(ref, q, schema, niveau_min)
    N = e.size
    valides = _valides(valides, N, W)
    z = _z(e, n, valides, W)
    j = int(np.where(valides, z, -np.inf).argmax())
    # on étend la zone tant que l'écart reste au moins au tiers du pic (zone suspecte contiguë)
    a = b = j
    while a > 0 and valides[a - 1] and z[a - 1] > z[j] / 3:
        a -= 1
    while b < N - 1 and valides[b + 1] and z[b + 1] > z[j] / 3:
        b += 1
    dx, sx = (params[0], params[2]) if params is not None else (0.0, 1.0)
    c = (N - 1) / 2
    t = lambda col: float(np.clip((sx * (col - c) + c + dx) / N * duree, 0, duree))
    if b - a < W:                      # zone courte : la fenêtre du pic
        return t(j - W / 2), t(j + W / 2)
    return t(a), t(b)                  # zone longue : ses bords (les fenêtres débordent de W/2)
