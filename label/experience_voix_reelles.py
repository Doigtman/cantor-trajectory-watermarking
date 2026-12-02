#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Son : mesure sur de VRAIES voix, avec les limites actuelles de l'appli, sans aucun réglage nouveau.

Matériel : deux enregistrements de l'auteur (2 décembre 2026, 4,6 et 6,7 min, AAC 48 kHz), découpés en
extraits de 15 s dans sons_test/voix_auteur/ (aucun extrait exclu). Ces fichiers ne sont PAS dans le
dépôt (sons_test/ est ignoré par Git) ; seuls les chiffres le sont. Les extraits viennent de deux
enregistrements d'une seule personne : ils ne sont pas indépendants entre eux. Les intervalles donnés
supposent des essais indépendants : ils sont donc trop étroits.

Décision de l'appli (app/moteur.py, son-0.1), bon certificat connu :
  fenêtres   : copie reconnue (accord grossier >= 0,845 et fin >= 0,55) ET score « total » > 30 ;
  continuité : continuite.montage (score > 1,5 et accord > 0,30) ;
  signalé    : au moins l'un des deux (c'est ce que fait l'appli, à l'ordre des explications près) ;
  « inconnu » : copie non reconnue ET pas de montage.
Clés nouvelles : graines 3000 et suivantes. Falsifications « autre son » : extrait de l'AUTRE enregistrement
(même voix, difficile). Recherche sans identifiant : registre des 46 extraits, une clé.

Usage : python experience_voix_reelles.py [nombre de clés, 5 par défaut] [processus]
        python experience_voix_reelles.py bilan
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json, sys, time, zlib
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import numpy as np
import soundfile as sf
from scipy.stats import beta
from cantor_label import CantorAddressing, Canal, Schema, fingerprint
from cantor_label.continuite import analyser, montage
from cantor_label.son import spectrogramme, scores_temporels, colonnes_valides
from cantor_label.verif import aligner, taux_par_niveau
from experience_faussaire import random_U
from experience_son import ATTAQUES, deplacer_mot, taire, remplacer
from experience_coupes import couper, inserer

DOSSIER, SORTIE = "sons_test/voix_auteur", "resultats/voix_reelles.json"
SEUIL, S_GROS, S_FIN = 30.0, 0.845, 0.55
FALSIFS = ("0,6 s remplacées par un passage du même son", "1 s rendue muette",
           "2 s remplacées par l'autre enregistrement (même voix)", "1,5 s coupées", "1,5 s insérées")


def schema(cle):
    rng = np.random.default_rng(3000 + cle)
    sec = lambda: CantorAddressing(random_U(rng, 0.005), 4, Ux=random_U(rng, 0.005))
    return Schema([Canal(m, m, sec()) for m in ("moyenne", "texture", "orientation")])


def charger():
    return {os.path.basename(f)[:-4]: sf.read(f) for f in sorted(glob.glob(f"{DOSSIER}/*.wav"))}


def autre_enregistrement(nom, sons):
    L = [n for n in sons if n[:4] != nom[:4]]
    return sons[L[zlib.crc32(nom.encode()) % len(L)]][0]


def lire(y, sr, ref, sch):
    img, duree = spectrogramme(y, sr)
    xa, p, acc_g = aligner(img, ref, sch)
    q = fingerprint(xa, sch)
    t = taux_par_niveau(ref, q)
    acc_f = float(np.mean([t[("moyenne", 3)][0], t[("moyenne", 4)][0]]))
    tot = scores_temporels(ref, q, sch, colonnes_valides(p)[0])["total"]
    c = analyser(img, ref, sch, duree)
    connu = acc_g >= S_GROS and acc_f >= S_FIN
    return {"connu": bool(connu), "total": float(tot), "fenetres": bool(connu and tot > SEUIL),
            "continuite": montage(c), "score_c": float(c["score"]), "type_c": c["type"]}


def tache(args):
    cle, nom = args
    sons, sch = charger(), schema(cle)
    x, sr = sons[nom]
    ref = fingerprint(spectrogramme(x, sr)[0], sch)
    autre = autre_enregistrement(nom, sons)
    pos = 0.3 + 0.4 * (zlib.crc32(f"{nom}/{cle}".encode()) % 1000) / 999
    cas = [("authentique", a, f(x, sr)) for a, f in ATTAQUES.items()]
    cas += [("falsification", FALSIFS[0], (deplacer_mot(x, sr, autre)[0], sr)),
            ("falsification", FALSIFS[1], (taire(x, sr, autre)[0], sr)),
            ("falsification", FALSIFS[2], (remplacer(x, sr, autre)[0], sr)),
            ("falsification", FALSIFS[3], (couper(x, sr, 1.5, pos)[0], sr)),
            ("falsification", FALSIFS[4], (inserer(x, sr, 1.5, pos, autre)[0], sr))]
    return [{"cle": cle, "nom": nom, "genre": g, "variante": v, **lire(y, s2, ref, sch)} for g, v, (y, s2) in cas]


def registre():
    """Une clé : recherche sans identifiant (rang du bon certificat) et sons jamais labellisés."""
    sons, sch = charger(), schema(0)
    noms = list(sons)
    refs = {n: fingerprint(spectrogramme(*sons[n])[0], sch) for n in noms}
    ks = [("moyenne", 1), ("moyenne", 2)]

    def classement(img, parmi):
        q = fingerprint(img, sch)
        s = {n: np.mean([np.mean(q[k][0][refs[n][k][2]] == refs[n][k][0][refs[n][k][2]]) for k in ks]) for n in parmi}
        return sorted(s, key=s.get, reverse=True)

    rangs = {a: [classement(spectrogramme(*f(*sons[n]))[0], noms).index(n) + 1 for n in noms] for a, f in ATTAQUES.items()}
    inconnus = []
    for n in noms:
        img, duree = spectrogramme(*sons[n])
        m = classement(img, [o for o in noms if o != n])[0]
        xa, p, acc_g = aligner(img, refs[m], sch)
        t = taux_par_niveau(refs[m], fingerprint(xa, sch))
        acc_f = float(np.mean([t[("moyenne", 3)][0], t[("moyenne", 4)][0]]))
        c = analyser(img, refs[m], sch, duree)
        inconnus.append({"nom": n, "plus_proche": m, "acc_g": float(acc_g), "acc_f": acc_f,
                         "accepte": bool(acc_g >= S_GROS and acc_f >= S_FIN), "montage": montage(c)})
    return {"rangs": rangs, "inconnus": inconnus}


def ic(k, n):
    """Intervalle de Clopper-Pearson à 95 %, en %, si les essais étaient indépendants (ils ne le sont pas)."""
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return f"{k}/{n} = {100 * k / n:.1f} % [{100 * lo:.1f} ; {100 * hi:.1f}]"


def bilan(D):
    R, G = D["essais"], D["registre"]
    cles, noms = sorted({r["cle"] for r in R}), sorted({r["nom"] for r in R})
    print(f"{len(noms)} extraits de 2 enregistrements (une seule voix) × {len(cles)} clés nouvelles\n")
    A = [r for r in R if r["genre"] == "authentique"]
    print("1) Copies authentiques : fausses alertes (intervalle à 95 %, trop étroit car essais liés)")
    for v in list(ATTAQUES) + [None]:
        L = [r for r in A if v in (None, r["variante"])]
        print(f"   {v or 'TOTAL':32} fenêtres {ic(sum(r['fenetres'] for r in L), len(L)):26} "
              f"continuité {ic(sum(r['continuite'] for r in L), len(L)):26} "
              f"signalé {sum(r['fenetres'] or r['continuite'] for r in L)}/{len(L)}   "
              f"« inconnu » {sum(not r['connu'] and not r['continuite'] for r in L)}")
    fa = [r for r in A if r["fenetres"] or r["continuite"]]
    print("   par enregistrement :", {e: sum(r["nom"].startswith(e) for r in fa) for e in ("a423", "a424")},
          "; par clé :", {c: sum(r["cle"] == c for r in fa) for c in cles})
    print("\n2) Falsifications : signalées (fenêtres / continuité / au moins un) et « inconnu »")
    for v in FALSIFS:
        L = [r for r in R if r["variante"] == v]
        print(f"   {v:55} {sum(r['fenetres'] for r in L):>3} / {sum(r['continuite'] for r in L):>3} / "
              f"{sum(r['fenetres'] or r['continuite'] for r in L):>3} sur {len(L)}   inconnu {sum(not r['connu'] and not r['continuite'] for r in L)}")
    if len(cles) >= 3:
        print("\n3) Vote « au moins 2 clés sur 3 » sur l'alerte fenêtres (continuité non comprise), tous les groupes de 3 clés")
        for g, titre in (("authentique", "fausses alertes"), ("falsification", "détections")):
            L = [r for r in R if r["genre"] == g]
            st = sorted({(r["nom"], r["variante"]) for r in L})
            M = np.zeros((len(cles), len(st)), bool)
            for r in L:
                M[cles.index(r["cle"]), st.index((r["nom"], r["variante"]))] = r["fenetres"]
            T = np.array(list(combinations(range(len(cles)), 3)))
            print(f"   {titre:16} 1 clé {100 * M.mean():5.1f} %   vote ≥2/3 {100 * np.mean(M[T].sum(1) >= 2):5.1f} %")
    print("\n4) Recherche sans identifiant (registre de", len(noms), "extraits, une clé) : bon certificat 1er / dans les 3 premiers")
    for a, rg in G["rangs"].items():
        rg = np.array(rg)
        print(f"   {a:32} {np.sum(rg == 1)}/{len(rg)}   {np.sum(rg <= 3)}/{len(rg)}")
    I = G["inconnus"]
    print(f"\n5) Extrait jamais labellisé, comparé au plus proche des autres (même voix) : accepté comme connu "
          f"{sum(i['accepte'] for i in I)}/{len(I)}, pris pour un montage {sum(i['montage'] for i in I)}/{len(I)} ; "
          f"accord grossier max {max(i['acc_g'] for i in I):.3f} (seuil 0,845)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "bilan":
        return bilan(json.load(open(SORTIE, encoding="utf-8")))
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    proc = int(sys.argv[2]) if len(sys.argv) > 2 else max(1, (os.cpu_count() or 2) - 4)
    t0 = time.time()
    with ProcessPoolExecutor(proc) as ex:
        G = ex.submit(registre)
        R = [r for lot in ex.map(tache, [(c, nom) for c in range(n) for nom in charger()]) for r in lot]
        D = {"essais": R, "registre": G.result()}
    with open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(D, f, ensure_ascii=False, separators=(",", ":"))
    print(f"durée {(time.time() - t0) / 60:.1f} min")
    bilan(D)


if __name__ == "__main__":
    main()
