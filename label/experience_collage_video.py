"""Tester des images inédites extraites de vidéos, avec seuils fixés sur p1.

Utilisation : python3 -m label.experience_collage_video image1.png ...
"""
import argparse
from pathlib import Path

import matplotlib
import numpy as np

from label.experience_collage_image import N, QUALITES, jpeg, photo, synthese
from maths.evaluateur_partition.collage import ajuster, residus


def scores(image):
    h, w = image.shape
    liens = ajuster(image, N)

    def cartes(z):
        return np.array([
            z.reshape(h//N, N, w//N, N).mean(axis=(1, 3)).ravel(),
            np.sqrt(np.mean(residus(z, liens, N)**2, axis=(1, 2))),
        ])

    reference = cartes(image)

    def variation(z):
        delta = cartes(z) - reference
        delta[0] = np.abs(delta[0])
        return delta

    return variation


def seuils_calibration():
    portrait = Path(matplotlib.get_data_path())/"sample_data/grace_hopper.jpg"
    maxima = []
    for image in (photo(portrait), synthese()):
        variation = scores(image)
        maxima.extend(variation(jpeg(image, q)).max(axis=1) for q in QUALITES)
    return np.max(maxima, axis=0)


def mesures(image, seuils):
    variation = scores(image)
    temoins = sum((variation(jpeg(image, q)) > seuils[:, None]).sum(axis=1)
                  for q in QUALITES)
    # Modifier seulement la texture : la réflexion reste dans le même bloc.
    y, x = 5*N, 5*N
    retouche = image.copy()
    retouche[y:y+N, x:x+N] = image[y:y+N, x:x+N][:, ::-1]
    ecart = np.sqrt(np.mean((retouche[y:y+N, x:x+N]-image[y:y+N, x:x+N])**2))
    index = (y//N)*(image.shape[1]//N)+x//N
    touches = np.zeros(2, dtype=int)
    hors = np.zeros(2, dtype=int)
    essais = 0
    if ecart:
        for q in QUALITES:
            alerte = variation(jpeg(retouche, q)) > seuils[:, None]
            touches += alerte[:, index]
            hors += alerte.sum(axis=1) - alerte[:, index]
            essais += 1
    return temoins, touches, hors, essais, ecart


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+")
    args = parser.parse_args()
    seuils = seuils_calibration()
    print(f"Seuils p1 (moyenne, collage) : {seuils[0]:.4f}, {seuils[1]:.4f}")
    print(f"Qualités JPEG : {QUALITES}. Comptages dans l’ordre moyenne, collage.")
    total = np.zeros((3, 2), dtype=int)
    n_essais = 0
    n_blocs_temoins = 0
    for i, chemin in enumerate(args.images, 1):
        image = photo(chemin)
        temoins, touches, hors, essais, ecart = mesures(image, seuils)
        total += [temoins, touches, hors]
        n_essais += essais
        n_blocs_temoins += len(QUALITES)*image.size//N**2
        print(f"Image {i} : RMSE de la retouche {ecart:.2f} ; JPEG seul {temoins.tolist()} ; "
              f"touchés {touches.tolist()}/{essais} ; hors zone {hors.tolist()}")
    print(f"Total : JPEG seul {total[0].tolist()}/{n_blocs_temoins} ; "
          f"touchés {total[1].tolist()}/{n_essais} ; hors zone {total[2].tolist()}")


if __name__ == "__main__":
    main()
