"""Exécuter depuis la racine : python3 -m label.experience_propagation_collage."""
from pathlib import Path

import matplotlib
import numpy as np

from label.experience_collage_image import N, photo
from maths.evaluateur_partition.collage import ajuster, residus


def dependants(liens, positions):
    """Cibles dont le domaine source couvre une position du groupe."""
    return {
        lien.cible for lien in liens if lien.contraste != 0 and any(
            lien.source[0] <= y < lien.source[0] + 2*N
            and lien.source[1] <= x < lien.source[1] + 2*N
            for y, x in positions
        )
    }


def mesurer(image):
    liens = ajuster(image, N)
    avant = residus(image, liens, N)
    # Choisir le bloc avec le plus de dépendants à distance deux.
    def portee(position):
        directs = dependants(liens, {position})
        indirects = dependants(liens, directs) - directs - {position}
        return directs, indirects

    origine = max((lien.cible for lien in liens), key=lambda p: len(portee(p)[1]))
    directs, indirects = portee(origine)
    y, x = origine
    print(f"Bloc {origine} : {len(directs)} dépendants directs, "
          f"{len(indirects)} à distance exactement deux")
    motifs = {
        "constant": np.full((2, 2), 8),
        "à moyenne nulle": np.array([[8, -8], [-8, 8]]),
    }
    # Prendre une cellule 2×2 où les deux motifs évitent toute saturation.
    yy, xx = next((yy, xx) for yy in range(y, y+N, 2) for xx in range(x, x+N, 2)
                  if np.all((image[yy:yy+2, xx:xx+2] >= 8)
                            & (image[yy:yy+2, xx:xx+2] <= 247)))
    for nom, motif in motifs.items():
        retouche = image.copy()
        retouche[yy:yy+2, xx:xx+2] += motif
        apres = residus(retouche, liens, N)
        varies = {lien.cible for lien, delta in zip(liens, apres-avant)
                  if np.max(np.abs(delta)) > 1e-10}
        print(f"  Motif {nom} : cible {int(origine in varies)}, "
              f"directs {len(varies & directs)}, indirects {len(varies & indirects)}, "
              f"autres {len(varies - directs - indirects - {origine})}")
        assert varies == ({origine} | directs if nom == "constant" else {origine})


if __name__ == "__main__":
    mesurer(photo(Path(matplotlib.get_data_path())/"sample_data/grace_hopper.jpg"))
