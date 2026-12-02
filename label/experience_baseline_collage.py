"""Comparer le score de collage à une signature grossière de moyennes par bloc."""
from pathlib import Path

import matplotlib
import numpy as np

from label.experience_collage_image import N, QUALITES, jpeg, photo, synthese
from maths.evaluateur_partition.collage import ajuster, residus


def comparaison(nom, image):
    h, w = image.shape

    def moyennes(z):
        return z.reshape(h//N, N, w//N, N).mean(axis=(1, 3)).ravel()

    liens = ajuster(image, N)

    def erreur(z):
        return np.sqrt(np.mean(residus(z, liens, N)**2, axis=(1, 2)))

    moy_ref, err_ref = moyennes(image), erreur(image)

    def scores(z):
        return np.array([np.abs(moyennes(z)-moy_ref), erreur(z)-err_ref])

    seuils = np.max([scores(jpeg(image, q)).max(axis=1) for q in QUALITES], axis=0)
    print(f"{nom} : maxima JPEG, moyenne {seuils[0]:.2f}, collage {seuils[1]:.2f}")
    for y, x in [(16, 16), (39, 43), (64, 64)]:
        copie = image.copy()
        copie[y:y+16, x:x+16] = image[4:20, 72:88]
        touche = (copie != image).reshape(h//N, N, w//N, N).any(axis=(1, 3)).ravel()
        for q in QUALITES:
            val = scores(jpeg(copie, q))
            alerte = val > seuils[:, None]
            print(f"  ({y:2},{x:2}) Q={q} : "
                  f"moyenne {sum(alerte[0]&touche)}/{sum(touche)} + {sum(alerte[0]&~touche)} hors cible, "
                  f"collage {sum(alerte[1]&touche)}/{sum(touche)} + {sum(alerte[1]&~touche)} hors cible")


if __name__ == "__main__":
    comparaison("Grace Hopper", photo(Path(matplotlib.get_data_path())/"sample_data/grace_hopper.jpg"))
    comparaison("Synthèse", synthese())
