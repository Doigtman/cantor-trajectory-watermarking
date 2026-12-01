#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""br.trad : premier essai sur des fractals synthétiques, sans signal et sans clé.

Famille ENTIÈRE : base b de 3 à 5, sous-ensemble de chiffres CONSERVÉS (au moins 2, au plus b - 1),
le même à tous les niveaux : 38 partitions fermées. Observation : appartenance de N points au fractal
tronqué à la profondeur p, puis chaque point est inversé avec une probabilité q.
Estimateur témoin : corrélation avec chaque candidat, profondeur connue ou inconnue (1 à 4).
Une réponse est juste si la PARTITION est bonne ; pour la profondeur inconnue, la profondeur trouvée
n'est pas comptée. « Rien trouvé » : seuil fixé sur du bruit pur, mesuré sur un autre bruit pur.

Ce n'est pas une résolution du problème général : pas de décalage, d'échelle, de zones absentes ni de
familles continues. Usage : python experience_trad.py   (≈ quelques secondes, tirages fixes)
"""
import sys
from itertools import combinations
import numpy as np

N, PROFONDEURS, BRUITS, ESSAIS = 4096, (1, 2, 3, 4), (0.0, 0.2, 0.3, 0.4, 0.45, 0.48), 400
X = (np.arange(N) + 0.5) / N
FAMILLE = [(b, D) for b in (3, 4, 5) for k in range(2, b) for D in combinations(range(b), k)]


def masque(b, D, p):
    m, x = np.ones(N, bool), X.copy()
    for _ in range(p):
        x = x * b
        d = np.minimum(x.astype(int), b - 1)
        m &= np.isin(d, D)
        x -= d
    return m


def normer(M):
    M = np.asarray(M, float)
    M = M - M.mean(-1, keepdims=True)
    return M / np.maximum(np.linalg.norm(M, axis=-1, keepdims=True), 1e-12)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    M = {p: np.array([masque(b, D, p) for b, D in FAMILLE]) for p in PROFONDEURS}
    T = {p: normer(M[p]) for p in PROFONDEURS}
    print(f"{len(FAMILLE)} partitions, N = {N} points, {ESSAIS} essais par case")

    vus = {}
    for p in PROFONDEURS:
        for i, m in enumerate(M[p]):
            vus.setdefault(m.tobytes(), []).append((FAMILLE[i], p))
    doubles = [v for v in vus.values() if len({f for f, _ in v}) > 1]
    print(f"Dessins échantillonnés identiques pour deux partitions différentes : {len(doubles)} {doubles[:5]}")

    rng = np.random.default_rng(7)
    tous = np.vstack([T[p] for p in PROFONDEURS])
    parts = np.tile(np.arange(len(FAMILLE)), len(PROFONDEURS))
    print("\nBonne partition : 1re place / dans les 3 premières (en %)")
    print("profondeur vraie   q      profondeur connue   profondeur inconnue")
    for p in PROFONDEURS:
        for q in BRUITS:
            i = rng.integers(len(FAMILLE), size=ESSAIS)
            obs = normer(M[p][i] ^ (rng.random((ESSAIS, N)) < q))
            c = obs @ T[p].T
            ordre = np.argsort(-c, axis=1)[:, :3]
            k1, k3 = np.mean(ordre[:, 0] == i), np.mean((ordre == i[:, None]).any(1))
            c = (obs @ tous.T).reshape(ESSAIS, len(PROFONDEURS), len(FAMILLE)).max(1)   # meilleure profondeur
            ordre = np.argsort(-c, axis=1)[:, :3]
            u1, u3 = np.mean(ordre[:, 0] == i), np.mean((ordre == i[:, None]).any(1))
            print(f"       {p}         {q:4.2f}      {100 * k1:5.1f} / {100 * k3:5.1f}       {100 * u1:5.1f} / {100 * u3:5.1f}")

    print("\n« Rien trouvé » : bruit pur (points tirés au hasard, densité aléatoire entre 0,1 et 0,9)")
    bruit = lambda n: normer(rng.random((n, N)) < rng.uniform(0.1, 0.9, (n, 1)))
    regle = np.sort((bruit(2000) @ tous.T).max(1))
    seuil = regle[int(0.99 * len(regle))]
    test = (bruit(2000) @ tous.T).max(1)
    print(f"seuil visant 1 % de fausses réponses : corrélation {seuil:.4f} ; sur un autre bruit : "
          f"{100 * np.mean(test > seuil):.2f} % ({np.sum(test > seuil)} / {len(test)})")
    print("Réponses acceptées ET justes avec ce seuil, profondeur inconnue (en %) :")
    for p in PROFONDEURS:
        L = []
        for q in BRUITS:
            i = rng.integers(len(FAMILLE), size=ESSAIS)
            c = normer(M[p][i] ^ (rng.random((ESSAIS, N)) < q)) @ tous.T
            j = c.argmax(1)
            L.append(f"q={q:.2f} : {100 * np.mean((c.max(1) > seuil) & (parts[j] == i)):.0f}")
        print(f"  profondeur {p} — " + ", ".join(L))


if __name__ == "__main__":
    main()
