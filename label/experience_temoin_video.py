#!/usr/bin/env python3
"""Vidéo : le témoin signé simple (4 moyennes 4x4 par bloc 8x8, gagnant de experience_code_fractal.py) sous un
VRAI réencodage H.264 (jumelle Claude, cycle 3, 2 décembre 2026).

Décision éclairée (écrite AVANT l'essai) : si, à un seuil sans fausse alerte sur un réencodage courant
(H.264 CRF 23, calibré sur UNE vidéo), l'autre vidéo réencodée en CRF 30 donne déjà des fausses alertes
nombreuses, ou si une retouche locale de 24x24 pixels réencodée en CRF 23 n'est pas vue dans la plupart des
images où elle est présente, alors un « résumé signé par bloc » n'est pas utilisable tel quel pour la vidéo
(il faudrait des blocs plus grands ou un seuil adapté au débit). Sinon, il devient le candidat de référence
de br.code-fractal-signe (forme simple), avant tout code fractal.

Matériel : deux vidéos de l'auteur (webcam 1280x720, 15 im/s), ramenées en gris 640x360 : c'est « l'original »
signé. Les vidéos ne sont pas dans le dépôt ; seuls les chiffres y vont.
Ajout (écrit avant de le lancer, après le premier passage) : critère de PERSISTANCE. Un bloc n'est en alerte
que s'il dépasse le seuil pendant au moins 8 images de suite (une retouche dure ici 15 images, le bruit de
compression change d'une image à l'autre). Décision : si ce critère supprime les fausses alertes de CRF 30 en
gardant copie-déplacement et éclaircissement, le témoin vidéo est viable avec persistance (à confirmer sur
d'autres vidéos : le réglage 8 est choisi sans essai, mais vu sur ces mêmes données, d'où un risque de biais).

Usage : python experience_temoin_video.py VIDEO1 VIDEO2
"""
import json, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter

W, H, B = 640, 360, 8


def lire(src, args_in=()):
    cmd = ["ffmpeg", "-v", "error", *args_in, "-i", src, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W)


def reencoder(frames, crf):
    enc = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "15",
                          "-i", "-", "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", "-f", "mp4",
                          "-movflags", "frag_keyframe+empty_moov", "-"], input=frames.tobytes(), capture_output=True, check=True).stdout
    dec = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         input=enc, capture_output=True, check=True).stdout
    y = np.frombuffer(dec, np.uint8).reshape(-1, H, W)
    assert len(y) == len(frames), (len(y), len(frames))
    return y, len(enc)


def temoin(frames):
    f = frames.astype(float).reshape(len(frames), H // B, 2, 4, W // B, 2, 4)
    return f.mean((3, 6))  # (n, 45, 2, 80, 2)


def score(t, t0):
    return np.sqrt(((t - t0) ** 2).mean((2, 4)))  # (n, 45, 80)


def persistant(a, k=8):
    """a : (n, ...) booléen ; vrai là où le bloc est vrai pendant >= k images de suite (marque toute la suite)."""
    run = np.zeros(a.shape[1:], int); out = np.zeros_like(a)
    for t in range(len(a)):
        run = np.where(a[t], run + 1, 0)
        out[t] = run >= k
    for t in range(len(a) - 2, -1, -1):  # propager vers l'arrière dans une suite déjà validée
        out[t] |= a[t] & out[t + 1]
    return out


def retoucher(frames, genre, rng):
    """Retouche de 24x24 px à une position fixe, sur la seconde du milieu (15 images)."""
    y = frames.astype(float).copy()
    n = len(y); a = n // 2 - 7; t = 24
    i, j = rng.integers(40, H - 40 - t), rng.integers(40, W - 40 - t)
    for k in range(a, a + 15):
        if genre == "eclaircir":
            y[k, i:i + t, j:j + t] += 12
        elif genre == "flou":
            y[k, i:i + t, j:j + t] = gaussian_filter(y[k], 2)[i:i + t, j:j + t]
        else:  # copie-deplacement depuis une zone décalée de 60 px
            y[k, i:i + t, j:j + t] = frames[k, i:i + t, (j + 60) % (W - t):(j + 60) % (W - t) + t]
    m = np.zeros((n, H // B, W // B), bool)
    m[a:a + 15, i // B:(i + t - 1) // B + 1, j // B:(j + t - 1) // B + 1] = True
    y = np.clip(y, 0, 255).round().astype(np.uint8)
    m &= np.abs(temoin(y) - temoin(frames)).max((2, 4)) > 0.5  # blocs vraiment changés
    return y, m


def main():
    rng = np.random.default_rng(20261202)
    vids = [lire(p) for p in sys.argv[1:3]]
    res, txt = {}, [__doc__.strip().splitlines()[0], ""]
    S = {}
    for v, x in enumerate(vids):
        t0 = temoin(x)
        for crf in (18, 23, 30, 38):
            y, nb = reencoder(x, crf)
            S[(v, f"crf{crf}")] = (score(temoin(y), t0), None, nb)
        for g in ("copie-deplacement", "eclaircir", "flou"):
            yr, m = retoucher(x, g, rng)
            for crf in (23, 30):
                y, nb = reencoder(yr, crf)
                S[(v, f"{g}+crf{crf}")] = (score(temoin(y), t0), m, nb)
    txt.append(f"Images par vidéo : {[len(x) for x in vids]} ; blocs par image : {(H // B) * (W // B)}")
    for cal in (0, 1):
        test = 1 - cal
        seuil = S[(cal, "crf23")][0].max()
        txt += ["", f"Seuil = max des blocs de la vidéo {cal + 1} réencodée CRF 23 = {seuil:.2f} ; test sur la vidéo {test + 1}"]
        for (v, c), (s, m, nb) in S.items():
            if v != test:
                continue
            sain = s if m is None else s[~m]
            ligne = f"   {c:24s} ({nb // 1024} Kio)  fausses alertes {100 * (sain > seuil).mean():6.3f} % des blocs, " \
                    f"{int((s if m is None else np.where(m, 0, s)).reshape(len(s), -1).max(1).__gt__(seuil).sum())}/{len(s)} images"
            r = {"seuil": float(seuil), "fausses_alertes_blocs": float((sain > seuil).mean()), "octets": nb}
            if m is not None:
                det = (s[m] > seuil).mean()
                imgs = m.reshape(len(s), -1).any(1)
                vues = ((s > seuil) & m).reshape(len(s), -1).any(1)
                ligne += f" | retouche : {100 * det:5.1f} % des {m.sum()} blocs, vue dans {vues[imgs].sum()}/{imgs.sum()} images"
                r.update(detection_blocs=float(det), images_vues=int(vues[imgs].sum()), images_retouchees=int(imgs.sum()))
            P = persistant(s > seuil)
            pa = P if m is None else P & ~m
            ligne += f"\n   {'':24s} avec persistance >= 8 : fausses alertes {100 * pa.mean():6.3f} % des blocs, " \
                     f"{int(pa.reshape(len(s), -1).any(1).sum())}/{len(s)} images"
            r["persistance_fausses_alertes_blocs"] = float(pa.mean())
            if m is not None:
                imgs = m.reshape(len(s), -1).any(1)
                vp = (P & m).reshape(len(s), -1).any(1)
                ligne += f" | retouche : {100 * (P[m]).mean():5.1f} % des blocs, vue dans {vp[imgs].sum()}/{imgs.sum()} images"
                r["persistance_detection_blocs"] = float(P[m].mean())
            res[f"cal{cal + 1}_test{test + 1}_{c}"] = r
            txt.append(ligne)
    open("label/resultats/temoin_video.txt", "w", encoding="utf8").write("\n".join(txt) + "\n")
    json.dump(res, open("label/resultats/temoin_video.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    print("\n".join(txt))


if __name__ == "__main__":
    main()
