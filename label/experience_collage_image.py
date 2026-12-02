"""Exécuter depuis la racine : python3 -m label.experience_collage_image."""
from io import BytesIO
from pathlib import Path
import sys

import matplotlib
import numpy as np
from PIL import Image, ImageOps

from maths.evaluateur_partition.collage import ajuster, residus

TAILLE = 96
N = 8
QUALITES = (90, 75, 50)


def photo(path):
    with Image.open(path) as originale:
        return np.asarray(ImageOps.fit(ImageOps.exif_transpose(originale).convert("L"),
                                       (TAILLE, TAILLE)), dtype=float)


def synthese():
    y, x = np.indices((TAILLE, TAILLE))
    rng = np.random.default_rng(20261202)
    return np.clip(np.rint(115 + 55*np.sin(x/5) + 35*np.cos((x+y)/9)
                           + 33*(x > y) + rng.normal(0, 7, x.shape)), 0, 255)


def jpeg(image, qualite):
    flux = BytesIO()
    Image.fromarray(image.astype("uint8")).save(flux, format="JPEG", quality=qualite)
    flux.seek(0)
    with Image.open(flux) as decodee:
        return np.asarray(decodee, dtype=float)


def rmse(image, liens):
    return np.sqrt(np.mean(residus(image, liens, N)**2, axis=(1, 2)))


def rapport(nom, image):
    liens = ajuster(image, N)
    reference = rmse(image, liens)
    max_jpeg = max(np.max(rmse(jpeg(image, q), liens)-reference) for q in QUALITES)
    decalage = np.pad(image[:, :-1], ((0, 0), (1, 0)), mode="edge")
    print(f"\n{nom} : RMSE de référence médiane {np.median(reference):.2f}, "
          f"hausse maximale JPEG {max_jpeg:.2f}, décalage {np.max(rmse(decalage, liens)-reference):.2f}")
    for y, x in [(16, 16), (39, 43), (64, 64)]:
        retouche = image.copy()
        retouche[y:y+16, x:x+16] = image[4:20, 72:88]
        touches = np.array([
            np.any(retouche[r:r+N, c:c+N] != image[r:r+N, c:c+N])
            for r, c in (lien.cible for lien in liens)
        ])
        if not touches.any():
            print(f"  ({y:2},{x:2}) : copie identique, essai non informatif")
            continue
        for qualite in (None, *QUALITES):
            variante = retouche if qualite is None else jpeg(retouche, qualite)
            delta = rmse(variante, liens)-reference
            rang = int(np.sum(delta > np.max(delta[touches]))) + 1
            dessus = delta > max_jpeg
            print(f"  ({y:2},{x:2}) Q={str(qualite):>4} : meilleur rang {rang:3}/{len(liens)}, "
                  f"touchés > max JPEG {sum(dessus & touches)}/{sum(touches)}, "
                  f"hors retouche > max JPEG {sum(dessus & ~touches)}")


if __name__ == "__main__":
    print(f"NumPy {np.__version__}, image {TAILLE}×{TAILLE}, cible {N}×{N}, JPEG {QUALITES}")
    rapport("Grace Hopper", photo(Path(matplotlib.get_data_path())/"sample_data/grace_hopper.jpg"))
    rapport("Synthèse", synthese())
    for i, chemin in enumerate(sys.argv[1:], 1):
        rapport(f"Photo fournie {i}", photo(chemin))
