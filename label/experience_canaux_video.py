"""Comparer les scores par canal sur deux pistes WAV, à seuil fixe."""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path

from label.cantor_label.empreinte import fingerprint
from label.cantor_label.son import colonnes_valides, lire_wav, scores_temporels, spectrogramme
from label.cantor_label.verif import aligner
from label.experience_audio_video import cas, rognages, schema

CANAUX = ("moyenne", "texture", "orientation")
SEUIL = 30.0  # seuil existant pour le total, simple repère descriptif pour les canaux


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", nargs=2, type=Path)
    args = parser.parse_args()
    pistes = [lire_wav(p.read_bytes()) for p in args.wav]
    if pistes[0][1] != pistes[1][1] or pistes[0][1] % 3 or min(len(x)/sr for x, sr in pistes) < 3:
        parser.error("Deux pistes d’au moins 3 s, à la même fréquence divisible par 3")
    motifs = {"copie": Counter(), "montage": Counter()}
    print(f"Seuil descriptif strict > {SEUIL:g}. Colonnes : {', '.join(CANAUX)}, total.")
    for graine in (1000, 1001):
        sch = schema(graine)
        for i, (x, sr) in enumerate(pistes):
            original, _ = spectrogramme(x, sr)
            ref = fingerprint(original, sch)
            autre = pistes[1-i][0]
            variantes = [*cas(x, sr, autre), *rognages(x, sr, autre)]
            for nom, attendu, y, frequence in variantes:
                im, _ = spectrogramme(y, frequence)
                recalee, parametres, _ = aligner(im, ref, sch)
                scores = scores_temporels(ref, fingerprint(recalee, sch), sch, colonnes_valides(parametres)[0])
                valeurs = tuple(scores[k] for k in (*CANAUX, "total"))
                motif = tuple(v > SEUIL for v in valeurs)
                motifs["montage" if attendu else "copie"][motif] += 1
                print(f"{graine} piste {i+1} {nom} : " + " ".join(f"{v:6.2f}" for v in valeurs))
    for nom, compte in motifs.items():
        print(f"{nom} : {sum(compte.values())} essais, motifs (3 canaux, total)")
        for motif, n in sorted(compte.items()):
            print(f"  {''.join(str(int(v)) for v in motif)} : {n}")
        for i, j in combinations(range(len(CANAUX)), 2):
            ensemble = sum(n for m, n in compte.items() if m[i] and m[j])
            desaccord = sum(n for m, n in compte.items() if m[i] != m[j])
            print(f"  {CANAUX[i]} × {CANAUX[j]} : {ensemble} conjoint(s), {desaccord} désaccord(s)")
        print(f"  Trois conjoints : {sum(n for m, n in compte.items() if all(m[:3]))}")


if __name__ == "__main__":
    main()
