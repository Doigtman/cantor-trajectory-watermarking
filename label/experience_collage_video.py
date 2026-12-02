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
        demi = N//2
        quadrants = z.reshape(h//N, 2, demi, w//N, 2, demi).mean(axis=(2, 5))
        quadrants = quadrants.transpose(0, 2, 1, 3).reshape(-1, 4)
        moyenne = quadrants.mean(axis=1)
        texture = quadrants - moyenne[:, None]
        collage = np.sqrt(np.mean(residus(z, liens, N)**2, axis=(1, 2)))
        return moyenne, collage, texture

    m_ref, c_ref, t_ref = cartes(image)

    def variation(z):
        moyenne, collage, texture = cartes(z)
        return np.array([
            np.abs(moyenne - m_ref), collage - c_ref,
            np.sqrt(np.mean((texture - t_ref)**2, axis=1)),
        ])

    return variation


def seuils_calibration():
    portrait = Path(matplotlib.get_data_path())/"sample_data/grace_hopper.jpg"
    maxima = []
    for image in (photo(portrait), synthese()):
        variation = scores(image)
        maxima.extend(variation(jpeg(image, q)).max(axis=1) for q in QUALITES)
    return np.max(maxima, axis=0)


def mesures(image, seuils, conserver_quadrants):
    variation = scores(image)
    temoins = sum((variation(jpeg(image, q)) > seuils[:, None]).sum(axis=1)
                  for q in QUALITES)
    # Modifier seulement la texture : la réflexion reste dans le même bloc.
    y, x = 5*N, 5*N
    retouche = image.copy()
    bloc = retouche[y:y+N, x:x+N]
    if conserver_quadrants:
        demi = N//2
        bloc[:, :demi] = bloc[:, :demi][:, ::-1]
        bloc[:, demi:] = bloc[:, demi:][:, ::-1]
    else:
        bloc[:] = bloc[:, ::-1]
    ecart = np.sqrt(np.mean((retouche[y:y+N, x:x+N]-image[y:y+N, x:x+N])**2))
    index = (y//N)*(image.shape[1]//N)+x//N
    touches = np.zeros(len(seuils), dtype=int)
    hors = np.zeros(len(seuils), dtype=int)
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
    parser.add_argument("--conserver-quadrants", action="store_true",
                        help="réfléchir séparément les deux moitiés horizontales du bloc")
    args = parser.parse_args()
    print("Retouche : réflexion " + ("dans chaque demi-bloc" if args.conserver_quadrants else "du bloc entier"))
    seuils = seuils_calibration()
    print("Seuils p1 (moyenne, collage, texture locale) : " + ", ".join(f"{s:.4f}" for s in seuils))
    print(f"Qualités JPEG : {QUALITES}. Comptages dans l’ordre moyenne, collage, texture locale.")
    total = np.zeros((3, len(seuils)), dtype=int)
    n_essais = 0
    n_blocs_temoins = 0
    for i, chemin in enumerate(args.images, 1):
        image = photo(chemin)
        temoins, touches, hors, essais, ecart = mesures(image, seuils, args.conserver_quadrants)
        total += [temoins, touches, hors]
        n_essais += essais
        n_blocs_temoins += len(QUALITES)*image.size//N**2
        print(f"Image {i} : RMSE de la retouche {ecart:.2f} ; JPEG seul {temoins.tolist()} ; "
              f"touchés {touches.tolist()}/{essais} ; hors zone {hors.tolist()}")
    print(f"Total : JPEG seul {total[0].tolist()}/{n_blocs_temoins} ; "
          f"touchés {total[1].tolist()}/{n_essais} ; hors zone {total[2].tolist()}")


if __name__ == "__main__":
    main()
