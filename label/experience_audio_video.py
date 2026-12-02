"""Essai du détecteur de continuité sur deux WAV extraits de vidéos.

Usage : python3 -m label.experience_audio_video piste1.wav piste2.wav
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from label.cantor_label.cantor import CantorAddressing
from label.cantor_label.continuite import analyser, montage
from label.cantor_label.empreinte import Canal, Schema, fingerprint
from label.cantor_label.son import lire_wav, spectrogramme


def schema(graine):
    rng = np.random.default_rng(graine)

    def partition():
        centres = rng.uniform([0.22, 0.57], [0.43, 0.78])
        return [(c-0.0025, c+0.0025) for c in centres]

    return Schema([
        Canal(nom, nom, CantorAddressing(partition(), 4, Ux=partition()))
        for nom in ("moyenne", "texture", "orientation")
    ])


def cas(x, sr, autre):
    yield "original", None, x, sr
    yield "gain -6 dB", None, x * 10**(-6/20), sr
    yield "rééchantillonné", None, resample_poly(x, 1, 3), sr//3
    for duree in (0.5, 1.5):
        n = round(duree*sr)
        milieu = len(x)//2
        debut = milieu - n//2
        yield f"coupe {duree:g} s", "coupe", np.concatenate((x[:debut], x[debut+n:])), sr
        debut_autre = (len(autre)-n)//2
        ajout = autre[debut_autre:debut_autre+n]
        yield f"insertion {duree:g} s", "insertion", np.concatenate((x[:milieu], ajout, x[milieu:])), sr


def rognages(x, sr, autre):
    n = round(0.3*sr)
    yield "rognage début 0,3 s", None, x[n:], sr
    yield "rognage fin 0,3 s", None, x[:-n], sr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", nargs=2, type=Path)
    parser.add_argument("--rognage", action="store_true", help="tester uniquement les rognages de bord")
    args = parser.parse_args()
    variantes = rognages if args.rognage else cas
    pistes = [lire_wav(p.read_bytes()) for p in args.wav]
    if pistes[0][1] != pistes[1][1] or pistes[0][1] % 3 or min(len(x)/sr for x, sr in pistes) < 3:
        parser.error("Deux pistes d’au moins 3 s, à la même fréquence divisible par 3")
    for graine in (1000, 1001):
        sch = schema(graine)
        for i, (x, sr) in enumerate(pistes):
            ref = fingerprint(spectrogramme(x, sr)[0], sch)
            for nom, attendu, y, frequence in variantes(x, sr, pistes[1-i][0]):
                img, duree = spectrogramme(y, frequence)
                r = analyser(img, ref, sch, duree)
                verdict = r["type"] if montage(r) else "aucune alerte"
                print(f"{graine} piste {i+1} {nom} : attendu={attendu or 'copie'} ; "
                      f"verdict={verdict} ; score={r['score']:.3f} ; accord={r['accord2']:.3f}",
                      flush=True)


if __name__ == "__main__":
    main()
