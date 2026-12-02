"""Code affine par blocs carrés, sur des tableaux réels sans unité."""
from dataclasses import dataclass

import numpy as np


def reduire(bloc):
    n = bloc.shape[0] // 2
    return bloc.reshape(n, 2, n, 2).mean(axis=(1, 3))


def transformer(bloc, symetrie):
    if symetrie >= 4:
        bloc = np.fliplr(bloc)
    return np.rot90(bloc, symetrie % 4)


@dataclass(frozen=True)
class Lien:
    cible: tuple[int, int]
    source: tuple[int, int]
    symetrie: int
    contraste: float
    luminosite: float


def bloc(image, position, n):
    y, x = position
    return image[y:y+n, x:x+n]


def ajuster(image, n=8):
    """Sélectionner un domaine disjoint de chaque cible, avec |contraste| ≤ 0,95."""
    h, w = image.shape
    if n < 1 or min(h, w) < 3*n or h % n or w % n:
        raise ValueError("Dimensions multiples du bloc et au moins trois blocs par côté")
    positions = np.array([(y, x) for y in range(0, h-2*n+1, n)
                          for x in range(0, w-2*n+1, n)])
    domaines = np.array([
        transformer(reduire(bloc(image, tuple(position), 2*n)), s).ravel()
        for position in positions for s in range(8)
    ])
    moyennes = domaines.mean(axis=1)
    centres = domaines - moyennes[:, None]
    energie = np.sum(centres**2, axis=1)
    liens = []
    sy, sx = positions.T
    for y in range(0, h, n):
        for x in range(0, w, n):
            cible = bloc(image, (y, x), n).ravel()
            contraste = np.clip(np.divide(
                centres @ (cible-cible.mean()), energie,
                out=np.zeros_like(energie), where=energie > 0,
            ), -0.95, 0.95)
            erreurs = np.mean((cible-cible.mean()-contraste[:, None]*centres)**2, axis=1)
            disjoints = (sy+2*n <= y) | (y+n <= sy) | (sx+2*n <= x) | (x+n <= sx)
            erreurs[~np.repeat(disjoints, 8)] = np.inf
            i = int(np.argmin(erreurs))
            a = float(contraste[i])
            liens.append(Lien((y, x), tuple(map(int, positions[i//8])), i % 8,
                              a, float(cible.mean()-a*moyennes[i])))
    return liens


def residus(image, liens, n=8):
    """Résidus signés par bloc, dans l'ordre des liens."""
    return np.array([
        bloc(image, lien.cible, n) - (
            lien.contraste * transformer(reduire(bloc(image, lien.source, 2*n)), lien.symetrie)
            + lien.luminosite
        )
        for lien in liens
    ])
