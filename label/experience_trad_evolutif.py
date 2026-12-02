"""Démonstration reproductible : python3 -m label.experience_trad_evolutif."""
import numpy as np

from maths.trad.reconstitution import Observation, Trad, evoluer, famille_entieres, masque

X = (np.arange(512)+0.5)/512
PAS = 0.04


def trou(y, rng):
    debut = rng.integers(48, 350)
    y[debut:debut+96] = np.nan
    return y


def fonds(rng, n):
    for i in range(n):
        densite = rng.uniform(0.15, 0.85)
        y = rng.random(len(X)) < densite if i % 2 else np.repeat(rng.random(64) < densite, 8)
        yield Observation(X, trou(y.astype(float), rng))


def positives(rng, famille, n):
    for i in range(n):
        part = famille[rng.integers(len(famille))]
        a, s = (0, 1) if i % 3 == 0 else (rng.choice((-PAS, PAS)), rng.choice((1-PAS, 1+PAS)))
        y = masque(X, part, int(rng.integers(2, 4)), a, s)
        y ^= rng.random(len(X)) < 0.12
        debut = rng.integers(0, len(X)-24)
        y[debut:debut+24] ^= True
        yield Observation(X, trou(y.astype(float), rng)), part


def mesure(modele, positifs, negatifs):
    n = len(positifs)
    vs = [modele.predire(o) for o, _ in positifs]
    bonnes = sum(v.statut == "identifie" and v.candidats[0][0] == p
                 for v, (_, p) in zip(vs, positifs))
    ambigus = sum(v.statut == "ambigu" for v in vs)
    rien = sum(v.statut == "rien" for v in vs)
    faux = sum(modele.predire(o).statut != "rien" for o in negatifs)
    print(f"v{modele.version}, géométries={len(modele.geometries)}, seuil={modele.seuil:.3f} : "
          f"justes {bonnes}/{n}, erronées {n-bonnes-ambigus-rien}/{n}, "
          f"ambigu {ambigus}/{n}, rien {rien}/{n}, alertes sur bruit {faux}/{len(negatifs)}")


def verifier_contrainte():
    symetrique, autre = (4, (0, 3)), (4, (0, 2))
    modele = Trad((symetrique, autre), profondeurs=(1,), seuil=0.5)
    y = masque(X, symetrique, 1).astype(float)
    y[X >= 0.5] = np.nan
    observation = Observation(X, y)

    def symetrie(partition):
        base, chiffres = partition
        return set(chiffres) == {base - 1 - d for d in chiffres}

    restreint = modele.restreindre(symetrie)
    libre, contraint = modele.predire(observation), restreint.predire(observation)
    assert libre.statut == "ambigu"
    assert contraint.statut == "identifie" and contraint.candidats[0][0] == symetrique
    assert contraint.candidats[0][1] == dict(libre.candidats)[symetrique]
    assert restreint.seuil == modele.seuil
    assert restreint.predire(Observation(X, np.full(len(X), np.nan))).statut == "rien"
    assert len(modele.famille) == 2
    try:
        modele.restreindre(lambda partition: partition[0] == 5)
    except ValueError:
        pass
    else:
        raise AssertionError("Une contrainte incompatible doit être signalée")
    print(f"Contrainte de symétrie : {libre.statut} → {contraint.statut}, partition {symetrique}")


def main():
    verifier_contrainte()
    famille = famille_entieres()
    calibration = list(fonds(np.random.default_rng(413), 48))
    base = Trad(famille).calibrer(calibration)
    vpos = list(positives(np.random.default_rng(7), famille, 24))
    vneg = list(fonds(np.random.default_rng(8), 36))
    evolue, accepte = evoluer(base, PAS, calibration, vpos, vneg)
    conserve, accepte_bis = evoluer(evolue, PAS, calibration, vpos, vneg)
    sans_info = Observation(X, np.full(len(X), np.nan))
    assert base.predire(sans_info).statut == "rien"
    print(f"Promotion automatique : {accepte} ; deuxième proposition : {accepte_bis} ; "
          f"version active après deuxième proposition : {conserve.version}")
    for nom, pos, neg in (
        ("Validation de la promotion", vpos, vneg),
        ("Test séparé", list(positives(np.random.default_rng(9), famille, 48)),
         list(fonds(np.random.default_rng(10), 120))),
    ):
        print(nom)
        mesure(base, pos, neg)
        mesure(evolue, pos, neg)


if __name__ == "__main__":
    main()
