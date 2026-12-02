"""Reconstituer une partition fermée dans une famille finie de modèles de Cantor."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import combinations, product

import numpy as np


Partition = tuple[int, tuple[int, ...]]
IDENTITE = ((0.0, 1.0),)


def famille_entieres():
    return tuple((b, d) for b in (3, 4, 5) for k in range(2, b)
                 for d in combinations(range(b), k))


def masque(x, partition, profondeur, decalage=0.0, echelle=1.0):
    """Appartenance à la troncature après transport par t ↦ decalage + echelle*t."""
    base, chiffres = partition
    t = (np.asarray(x) - decalage) / echelle
    conserve = (t >= 0) & (t < 1)
    t = np.where(conserve, t, 0)
    for _ in range(profondeur):
        t *= base
        d = np.minimum(t.astype(int), base - 1)
        conserve &= np.isin(d, chiffres)
        t -= d
    return conserve


@lru_cache(maxsize=4)
def _gabarits(famille, profondeurs, geometries, coordonnees):
    x = np.frombuffer(coordonnees, dtype=np.float64)
    return np.array([
        masque(x, part, p, a, s)
        for part, p, (a, s) in product(famille, profondeurs, geometries)
    ])


@dataclass(frozen=True)
class Observation:
    x: np.ndarray
    y: np.ndarray  # 0 ou 1 ; NaN pour un point absent


@dataclass(frozen=True)
class Verdict:
    statut: str
    candidats: tuple[tuple[Partition, float], ...]


@dataclass(frozen=True)
class Trad:
    famille: tuple[Partition, ...]
    profondeurs: tuple[int, ...] = (1, 2, 3)
    geometries: tuple[tuple[float, float], ...] = IDENTITE
    seuil: float = 1.0
    marge: float = 0.02
    minimum: int = 64
    version: int = 0

    def __post_init__(self):
        if not self.famille or len(set(self.famille)) != len(self.famille):
            raise ValueError("Famille non vide de partitions distinctes requise")
        if not self.profondeurs or min(self.profondeurs) < 1:
            raise ValueError("Profondeurs positives requises")
        if not self.geometries or any(not np.isfinite((a, s)).all() or s <= 0
                                      for a, s in self.geometries):
            raise ValueError("Géométries finies à échelle positive requises")
        if self.minimum < 2 or not (0 <= self.marge <= 2 and -1 <= self.seuil <= 1):
            raise ValueError("Minimum, marge ou seuil hors domaine")

    def restreindre(self, admissible: Callable[[Partition], bool]) -> "Trad":
        """Appliquer une contrainte dure aux chiffres conservés, avant classement."""
        famille = tuple(partition for partition in self.famille if admissible(partition))
        if not famille:
            raise ValueError("Aucune partition de la famille ne satisfait la contrainte")
        if famille == self.famille:
            return self
        return replace(self, famille=famille)

    def classer(self, observation):
        x, y = np.asarray(observation.x, dtype=np.float64), np.asarray(observation.y, dtype=float)
        if x.ndim != 1 or x.shape != y.shape or not np.isfinite(x).all():
            raise ValueError("Coordonnées finies et observations de même longueur, sur un axe")
        connus = ~np.isnan(y)
        y = y[connus]
        if not np.isin(y, (0, 1)).all():
            raise ValueError("Observations binaires ou absentes")
        if len(y) < self.minimum or np.unique(x[connus]).size < self.minimum or np.ptp(y) == 0:
            return ()
        centre = y - y.mean()
        masques = _gabarits(self.famille, self.profondeurs, self.geometries, x.tobytes())[:, connus]
        effectifs = masques.sum(axis=1)
        denom = np.sqrt(effectifs*(1-effectifs/len(y))) * np.linalg.norm(centre)
        scores = np.divide(masques @ centre, denom, out=np.full(len(masques), -1.0), where=denom > 0)
        meilleurs = scores.reshape(len(self.famille), -1).max(axis=1)
        return tuple(sorted(zip(self.famille, map(float, meilleurs)), key=lambda paire: -paire[1]))

    def predire(self, observation):
        classes = self.classer(observation)
        if not classes or classes[0][1] <= self.seuil:
            return Verdict("rien", classes)
        if len(classes) > 1 and classes[0][1] - classes[1][1] <= self.marge:
            return Verdict("ambigu", classes)
        return Verdict("identifie", classes)

    def calibrer(self, bruits):
        """Fixer le seuil au maximum d'un lot nul distinct de la validation."""
        scores = [classes[0][1] for o in bruits if (classes := self.classer(o))]
        if not scores:
            raise ValueError("Il faut au moins un contrôle nul exploitable")
        return replace(self, seuil=float(np.clip(max(scores), -1, 1)))

    def proposer(self, pas):
        """Étendre le voisinage affine en une étape ; taille bornée."""
        if not np.isfinite(pas) or not 0 < pas < 0.25:
            raise ValueError("Le pas doit être strictement compris entre 0 et 0,25")
        if len(self.geometries) > 9:
            return self
        voisines = (
            (round(a+da, 12), round(s+ds, 12))
            for (a, s), (da, ds) in product(self.geometries, product((-pas, 0, pas), repeat=2))
        )
        grille = tuple(dict.fromkeys((*self.geometries, *(g for g in voisines if g[1] > 0))))
        if grille == self.geometries or len(grille) > 25:
            return self
        return replace(self, geometries=grille, version=self.version+1)


def evoluer(actif, pas, bruits_calibration, validation, bruits_validation):
    """Retourner l'ancienne version si la proposition échoue aux contrôles.

    Les exemples de validation sont des couples (observation, partition vraie).
    L'appelant réserve un autre lot pour mesurer le résultat final.
    """
    proposition = actif.proposer(pas)
    if proposition is actif:
        return actif, False
    proposition = proposition.calibrer(bruits_calibration)
    validation, bruits_validation = tuple(validation), tuple(bruits_validation)
    if not validation or not bruits_validation:
        raise ValueError("Validation positive et nulle requises")

    def bilan(modele):
        vrais = []
        erreurs = 0
        for obs, partition in validation:
            v = modele.predire(obs)
            vrais.append(v.statut == "identifie" and v.candidats[0][0] == partition)
            erreurs += v.statut == "identifie" and not vrais[-1]
        nulles = sum(modele.predire(obs).statut != "rien" for obs in bruits_validation)
        return vrais, erreurs, nulles

    avant, erreurs_avant, nulles_avant = bilan(actif)
    apres, erreurs_apres, nulles_apres = bilan(proposition)
    accepte = (sum(apres) > sum(avant) and all(not a or b for a, b in zip(avant, apres))
               and erreurs_apres <= erreurs_avant and nulles_apres <= nulles_avant)
    return (proposition, True) if accepte else (actif, False)
