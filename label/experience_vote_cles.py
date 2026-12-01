#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""br.vote-cles : H = H_clé1 ⊕ H_clé2 ⊕ H_clé3, alerte si au moins m clés sur 3 alertent.

Relit resultats/cles_son.json, sans recalcul. Une clé « alerte » comme l'appli (copie reconnue et score
« total » > 30, avant le test de continuité, bon certificat connu). Une clé qui répond « inconnu » n'alerte
pas. Les 1140 groupes de 3 clés parmi 20 sont tous comptés : ils partagent des clés, ce sont donc des
MOYENNES sur 20 clés, pas 1140 essais indépendants. Mêmes sons que pour les réglages d'origine.

Coût dans l'appli si l'idée était retenue : trois empreintes par certificat (environ 3 × 5,5 Ko), trois
fois plus de calcul et une nouvelle version de schéma. Rien n'est changé dans l'appli.
Usage : python experience_vote_cles.py   (≈ quelques secondes)
"""
import json, sys
from itertools import combinations
import numpy as np
from experience_cles_son import CHOISIES, SEUIL, SORTIE, connu
from experience_son import ATTAQUES


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    R = json.load(open(SORTIE, encoding="utf-8"))
    cles = sorted({r["cle"] for r in R})
    T = np.array(list(combinations(range(len(cles)), 3)))

    def tableau(genre, variante=None):
        """alertes[clé, strate] ; strate = (son, copie ou falsification)"""
        L = [r for r in R if r["genre"] == genre and variante in (None, r["variante"])]
        st = sorted({(r["nom"], r["variante"]) for r in L})
        ix = {s: j for j, s in enumerate(st)}
        a = np.zeros((len(cles), len(st)), bool)
        for r in L:
            a[r["cle"], ix[r["nom"], r["variante"]]] = connu(r) and r["total"] > SEUIL
        return a

    def ligne(titre, a):
        n = a[T].sum(1)                       # (groupes, strates) : nombre de clés en alerte sur 3
        p = a.mean()
        print(f"   {titre:46} 1 clé {100 * p:6.2f} % | ≥1/3 {100 * np.mean(n >= 1):6.2f} % | "
              f"≥2/3 {100 * np.mean(n >= 2):6.2f} % | 3/3 {100 * np.mean(n >= 3):6.2f} %")
        return p, np.mean(n >= 2)

    print(f"{len(cles)} clés, {len(T)} groupes de 3 clés (moyennes)\n")
    print("Copies authentiques (fausses alertes)")
    for v in ATTAQUES:
        ligne(v, tableau("authentique", v))
    a = tableau("authentique")
    p, v2 = ligne("TOTAL", a)
    ind = 3 * p * p * (1 - p) + p ** 3
    print(f"\n   Vote « ≥2/3 » : {100 * v2:.3f} % observé, {100 * ind:.3f} % si les trois clés étaient")
    print(f"   indépendantes ET tous les couples (son, copie) identiques, soit {v2 / ind:.0f} fois plus.")
    s = a.sum(0)
    print(f"   Couples (son, copie) avec 0 / 1 / 2 / 3+ clés en alerte sur {len(cles)} : "
          f"{(s == 0).sum()} / {(s == 1).sum()} / {(s == 2).sum()} / {(s >= 3).sum()}")
    print("   Cet écart peut venir des sons ou copies difficiles pour toutes les clés (cause commune),")
    print("   pas forcément d'un lien direct entre les clés.")

    # Test : les alertes tombent-elles sur les mêmes sons d'une clé à l'autre ? Par clé, on permute les
    # SONS ENTIERS (la même permutation pour toutes les copies) ; la copie et le nombre d'alertes sont gardés.
    L = [r for r in R if r["genre"] == "authentique"]
    noms, var = sorted({r["nom"] for r in L}), list(ATTAQUES)
    B = np.zeros((len(cles), len(noms), len(var)), bool)
    for r in L:
        B[r["cle"], noms.index(r["nom"]), var.index(r["variante"])] = connu(r) and r["total"] > SEUIL
    vote = lambda X: np.mean(X[T].sum(1) >= 2)
    rng, n_perm = np.random.default_rng(0), 2000
    obs = vote(B)
    sim = [vote(np.stack([B[k][rng.permutation(len(noms))] for k in range(len(cles))])) for _ in range(n_perm)]
    print(f"   Permutation de sons entiers par clé : {100 * np.mean(sim):.3f} % attendu, {100 * obs:.3f} % observé, "
          f"p = {(1 + sum(s >= obs - 1e-12 for s in sim)) / (1 + n_perm):.4f} (unilatéral, {n_perm} permutations)")

    print("\nFalsifications (détections, à garder élevées)")
    for v in CHOISIES:
        ligne(v, tableau("falsification", v))
    ligne("TOTAL", tableau("falsification"))


if __name__ == "__main__":
    main()
