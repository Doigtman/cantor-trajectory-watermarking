#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Le son vu comme une image : même registre que pour les photos (v0.2), appliqué
au spectrogramme log-mel. Rien n'est inscrit dans le son.

Matériel : sons_test/ (voix de synthèse fr/en générées par outils/voix_tts.ps1,
sonneries de Windows, éventuellement un enregistrement personnel). Nécessite soundfile
(encodeurs MP3 et Opus) en plus des dépendances habituelles.

Protocole honnête (validation croisée en 2 moitiés) : les seuils de chaque canal
sont fixés sur les copies authentiques d'une moitié des enregistrements ; fausses
alarmes et détections sont comptées sur l'AUTRE moitié, puis on échange.
"""
import glob, io, os, sys, time
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from cantor_label import CantorAddressing, Canal, Schema, fingerprint
from cantor_label.verif import aligner, taux_par_niveau
from cantor_label.son import spectrogramme, scores_temporels, zone_temporelle, colonnes_valides
from experience_faussaire import random_U

DEPTH = 4


def charger():
    sons = {}
    for f in sorted(glob.glob("sons_test/*.wav")):
        x, sr = sf.read(f, always_2d=True)
        sons[os.path.basename(f)[:-4]] = (x.mean(1), sr)
    return sons


# ---------- attaques « authentiques » (le contenu ne change pas) ----------
def codec(x, sr, fmt, niveau):
    if fmt == "OPUS":
        x48 = resample_poly(x, 48000, sr) if sr != 48000 else x
        b = io.BytesIO(); sf.write(b, x48, 48000, format="OGG", subtype="OPUS", compression_level=niveau)
    else:
        b = io.BytesIO(); sf.write(b, x, sr, format="MP3", subtype="MPEG_LAYER_III",
                                   bitrate_mode="CONSTANT", compression_level=niveau)
    b.seek(0); y, s2 = sf.read(b, always_2d=True)
    return y.mean(1), s2


def bruit(x, sr, snr_db=30, rng=np.random.default_rng(0)):
    p = np.mean(x ** 2)
    return 0.3 * (x + rng.normal(0, np.sqrt(p / 10 ** (snr_db / 10)), x.size)), sr


ATTAQUES = {
    "MP3 ~64 kbit/s": lambda x, sr: codec(x, sr, "MP3", 0.6),
    "MP3 ~16 kbit/s": lambda x, sr: codec(x, sr, "MP3", 0.95),
    "Opus ~19 kbit/s (note vocale)": lambda x, sr: codec(x, sr, "OPUS", 0.95),
    "téléphone (8 kHz)": lambda x, sr: (resample_poly(resample_poly(x, 8000, sr), sr, 8000), sr),
    "volume -10 dB + souffle 30 dB": bruit,
    "rognage 0,3 s début et fin": lambda x, sr: (x[int(.3 * sr):-int(.3 * sr)], sr),
}


# ---------- falsifications (au milieu de l'enregistrement) ----------
def _seg(x, sr, t0, d):
    return int(t0 * sr), int((t0 + d) * sr)


def remplacer(x, sr, autre, d=2.0):
    a, b = _seg(x, sr, x.size / sr / 2 - d / 2, d)
    o = autre[: b - a]
    o = o / (np.sqrt(np.mean(o ** 2)) + 1e-9) * np.sqrt(np.mean(x[a:b] ** 2) + 1e-12)  # même niveau
    y = x.copy(); y[a:a + o.size] = o
    return y, (a / sr, b / sr)


def couper(x, sr, autre, d=1.5):
    a, b = _seg(x, sr, x.size / sr / 2 - d / 2, d)
    return np.concatenate([x[:a], x[b:]]), (a / sr, a / sr)


def inserer(x, sr, autre, d=1.5):
    a = x.size // 2; o = autre[: int(d * sr)]
    o = o / (np.sqrt(np.mean(o ** 2)) + 1e-9) * np.sqrt(np.mean(x ** 2))
    return np.concatenate([x[:a], o, x[a:]]), (a / sr, a / sr + d)


def deplacer_mot(x, sr, autre, d=0.6):
    """Un passage de 0,6 s est remplacé par un autre passage du MÊME enregistrement
    (même voix, même niveau) : le montage classique."""
    a, b = _seg(x, sr, x.size / sr / 2 - d / 2, d)
    c = int(0.15 * x.size)
    y = x.copy(); y[a:b] = x[c:c + (b - a)]
    return y, (a / sr, b / sr)


def taire(x, sr, autre, d=1.0):
    a, b = _seg(x, sr, x.size / sr / 2 - d / 2, d)
    y = x.copy(); y[a:b] *= 0.003
    return y, (a / sr, b / sr)


FALSIFS = {"2 s remplacées par un autre son": remplacer, "1,5 s coupées": couper,
           "1,5 s insérées": inserer, "0,6 s remplacées par un passage du même son": deplacer_mot,
           "1 s rendue muette": taire}


def main():
    t_start = time.time()
    rng = np.random.default_rng(11)
    sec = lambda: CantorAddressing(random_U(rng, 0.005), DEPTH, Ux=random_U(rng, 0.005))
    sch = Schema([Canal("moyenne", "moyenne", sec()), Canal("texture", "texture", sec()),
                  Canal("orientation", "orientation", sec())])
    sons = charger(); noms = list(sons)
    print(f"{len(noms)} enregistrements : " + ", ".join(noms))
    spec = {n: spectrogramme(*sons[n]) for n in noms}
    ref = {n: fingerprint(spec[n][0], sch) for n in noms}

    def lire(n, x, sr):
        img, duree = spectrogramme(x, sr)
        xa, p, acc_g = aligner(img, ref[n], sch)
        q = fingerprint(xa, sch)
        taux = taux_par_niveau(ref[n], q)
        valides, _, _ = colonnes_valides(p)
        sc = scores_temporels(ref[n], q, sch, valides)
        zone = zone_temporelle(ref[n], q, sch, duree, p, valides)
        acc_f = np.mean([taux[("moyenne", 3)][0], taux[("moyenne", 4)][0]])
        return dict(sc=sc, acc_g=acc_g, acc_f=acc_f, zone_vue=zone, duree=duree,
                    taux={l: taux[("moyenne", l)][0] for l in (1, 2, 3, 4)})

    # 1) copies authentiques
    auth = {}
    print("\nAccord N1/N2/N3/N4 (canal moyenne), moyenne sur les enregistrements :")
    for a, f in ATTAQUES.items():
        auth[a] = {n: lire(n, *f(*sons[n])) for n in noms}
        t = np.mean([[r["taux"][l] for l in (1, 2, 3, 4)] for r in auth[a].values()], 0)
        print(f"  {a:32} " + "/".join(f"{v:.2f}" for v in t) +
              f"   accord grossier min {min(r['acc_g'] for r in auth[a].values()):.2f}")

    def cherche(img, parmi=None):
        q = fingerprint(img, sch)
        ks = [("moyenne", 1), ("moyenne", 2)]
        s = {n: np.mean([np.mean(q[k][0][ref[n][k][2]] == ref[n][k][0][ref[n][k][2]]) for k in ks])
             for n in (parmi or noms)}
        return max(s, key=s.get)

    # 2) son jamais labellisé : l'appli le compare au certificat le PLUS PROCHE du registre
    #    (ici : tous les autres enregistrements, dont ceux de la même voix)
    autres = []
    for n in noms:
        m = cherche(spec[n][0], [o for o in noms if o != n])
        xa, _, acc_g = aligner(spec[n][0], ref[m], sch)
        t = taux_par_niveau(ref[m], fingerprint(xa, sch))
        autres.append((acc_g, np.mean([t[("moyenne", 3)][0], t[("moyenne", 4)][0]]), n, m))
    ag = np.array([a[:2] for a in autres])
    pire = max(autres, key=lambda a: a[1])
    print(f"\nJamais labellisés (contre le plus proche) : accord grossier max {ag[:, 0].max():.2f} "
          f"(moyenne {ag[:, 0].mean():.2f}), fin max {ag[:, 1].max():.2f} (moyenne {ag[:, 1].mean():.2f}) "
          f"— pire cas {pire[2]} contre {pire[3]}")
    a_min = min(r["acc_g"] for d in auth.values() for r in d.values())
    f_min = min(r["acc_f"] for d in auth.values() for r in d.values())
    print(f"Copies authentiques : accord grossier min {a_min:.2f}, fin min {f_min:.2f}")
    ok = sum(cherche(spectrogramme(*ATTAQUES[a](*sons[n]))[0]) == n for a in ATTAQUES for n in noms)
    print(f"Retrouvé dans le registre sans identifiant : {ok}/{len(noms) * len(ATTAQUES)}")

    # 4) falsifications, puis la même suivie d'une note vocale Opus
    fals = {}
    for fname, f in FALSIFS.items():
        fals[fname] = []
        for k, n in enumerate(noms):
            x, sr = sons[n]
            autre = sons[noms[(k + 7) % len(noms)]]
            o = resample_poly(autre[0], sr, autre[1]) if autre[1] != sr else autre[0]
            y, zone = f(x, sr, o)
            for j, yy in enumerate((y, ATTAQUES["Opus ~19 kbit/s (note vocale)"](y, sr)[0])):
                r = lire(n, yy, sr if j == 0 else 48000)
                r["zone"] = zone; r["recomp"] = j
                fals[fname].append((n, r))

    print("\nAccord fin minimal des falsifications (doit rester au-dessus du seuil « inconnu ») : " +
          ", ".join(f"{f[:22]} {min(r['acc_f'] for _, r in L):.2f}" for f, L in fals.items()))

    # 5) validation croisée : seuils sur une moitié, comptage sur l'autre
    moities = [noms[0::2], noms[1::2]]
    canaux = ["total"]   # décision sur la somme des trois canaux
    fa = 0; n_auth = 0; det = {f: [0, 0] for f in FALSIFS}; loc = {f: [0, 0] for f in FALSIFS}; n_f = {f: 0 for f in FALSIFS}
    seuils_vus = []
    for i in (0, 1):
        A, B = moities[i], moities[1 - i]
        seuil = {c: max(auth[a][n]["sc"][c] for a in ATTAQUES for n in A) for c in canaux}
        seuils_vus.append(seuil)
        for a in ATTAQUES:
            for n in B:
                n_auth += 1; fa += any(auth[a][n]["sc"][c] > seuil[c] for c in canaux)
        for fname, L in fals.items():
            for n, r in L:
                if n not in B:
                    continue
                if r["recomp"] == 0: n_f[fname] += 1
                d = any(r["sc"][c] > seuil[c] for c in canaux)
                det[fname][r["recomp"]] += d
                if d:
                    t0, t1 = r["zone_vue"]
                    z0, z1 = r["zone"]
                    loc[fname][r["recomp"]] += (t0 <= z1 + 0.5) and (t1 >= z0 - 0.5)
    print("\nSeuils par canal (moitié 1 / moitié 2) : " +
          " | ".join(", ".join(f"{c} {v:.2f}" for c, v in s.items()) for s in seuils_vus))
    print(f"Fausses alarmes sur les copies authentiques de l'autre moitié : {fa}/{n_auth}")
    tot = sorted(auth[a][n]["sc"]["total"] for a in ATTAQUES for n in noms)
    print(f"Score « total » des copies authentiques (tous) : max {tot[-1]:.3f}, 2e {tot[-2]:.3f}, "
          f"95e centile {np.percentile(tot, 95):.3f}  (seuil de l'appli = max, arrondi)")
    for fname, L in fals.items():
        s = sorted(r["sc"]["total"] for _, r in L if r["recomp"] == 0)
        print(f"  {fname[:30]:30} total médian {np.median(s):.2f} ; au-dessus du max authentique : "
              f"{sum(v > tot[-1] for v in s)}/{len(s)}")
    print(f"\n{'falsification':46} {'détectée':>9} {'puis Opus':>10} | {'bien située':>11}")
    for fname in FALSIFS:
        N = n_f[fname]
        print(f"{fname:46} {det[fname][0]:>4}/{N:<4} {det[fname][1]:>5}/{N:<4} | "
              f"{loc[fname][0]:>4} / {loc[fname][1]}")
    print("(bien située : la zone indiquée par l'appli recoupe la vraie zone, à 0,5 s près ;"
          " comptée parmi les détections)")
    print(f"\nTaille de l'empreinte : {len(__import__('cantor_label.empreinte', fromlist=['pack']).pack(ref[noms[0]]))} octets ;"
          f" durée de l'expérience {(time.time() - t_start) / 60:.1f} min")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
