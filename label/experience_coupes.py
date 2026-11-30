#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Coupes et insertions dans un son : mesure du test de continuité (cantor_label/continuite.py).

Même matériel que experience_son.py (sons_test/, module soundfile), mais :
- plusieurs clés secrètes (3 par défaut) ;
- montages de 1,5 s et 0,5 s, à une position tirée au hasard entre 30 % et 70 % du son
  (tirage fixe, donc reproductible) ; aucun son n'est exclu, même très court ;
- une copie est signalée si score > seuil ET accord2 > accord minimal. Les deux limites
  sont fixées sur une moitié des sons (toutes clés), tout est compté sur l'autre moitié :
    seuil  = plus grand score des copies authentiques ;
    accord = plus grand accord2 des sons jamais labellisés.
On compte aussi les décisions avec les limites fixes de l'appli (choisies après une première
série sur ces mêmes sons : ce n'est pas une mesure indépendante), les remplacements et silences
(qui ne sont ni des coupes ni des insertions), et le rang du bon certificat dans la recherche.
Les mêmes sons servent avec les 3 clés : les essais ne sont pas tous indépendants.

Usage : python experience_coupes.py [nombre de clés]
        python experience_coupes.py inconnus (refait seulement les sons jamais labellisés)
        python experience_coupes.py bilan    (relit resultats/coupes.json)
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")          # un fil de calcul par processus
import json, sys, time, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.signal import resample_poly
from cantor_label import CantorAddressing, Canal, Schema, fingerprint
from cantor_label.continuite import analyser, montage, SEUIL_SCORE, SEUIL_ACCORD
from cantor_label.son import spectrogramme
from experience_faussaire import random_U
from experience_son import ATTAQUES, FALSIFS, charger

OPUS = "Opus ~19 kbit/s (note vocale)"
DUREES = (1.5, 0.5)


def schema(cle):
    rng = np.random.default_rng(1000 + cle)
    sec = lambda: CantorAddressing(random_U(rng, 0.005), 4, Ux=random_U(rng, 0.005))
    return Schema([Canal(m, m, sec()) for m in ("moyenne", "texture", "orientation")])


def position(nom, genre, d):
    return 0.3 + 0.4 * (zlib.crc32(f"{nom}/{genre}/{d}".encode()) % 1000) / 999


def couper(x, sr, d, pos):
    a = int(pos * max(0, x.size - int(d * sr)))
    return np.concatenate([x[:a], x[a + int(d * sr):]]), a / sr


def inserer(x, sr, d, pos, autre):
    a = int(pos * x.size)
    o = np.resize(autre, int(d * sr))
    o = o / (np.sqrt(np.mean(o ** 2)) + 1e-9) * np.sqrt(np.mean(x ** 2))
    return np.concatenate([x[:a], o, x[a:]]), a / sr


def _classement(q, refs, noms):
    ks = [("moyenne", 1), ("moyenne", 2)]
    s = {n: np.mean([np.mean(q[k][0][refs[n][k][2]] == refs[n][k][0][refs[n][k][2]]) for k in ks]) for n in noms}
    return sorted(s, key=s.get, reverse=True)


def tache(args):
    cle, nom, partie = args
    sch, sons = schema(cle), charger()
    noms = list(sons)
    refs = {n: fingerprint(spectrogramme(*sons[n])[0], sch) for n in noms}
    x, sr = sons[nom]
    lignes = []

    def mesurer(genre, variante, y, s2, instant=None, d=None, contre=None):
        base = dict(cle=cle, nom=nom, genre=genre, variante=variante, vrai=instant, d=d)
        try:
            img, duree = spectrogramme(y, s2)
        except ValueError as e:              # copie de moins de 1 s : l'appli la refuse
            lignes.append(base | dict(refus=str(e), score=-99.0, accord2=0.0, type=None))
            return
        q = fingerprint(img, sch)
        r = analyser(img, refs[contre or nom], sch, duree)
        lignes.append(base | r | dict(rang=_classement(q, refs, noms).index(nom) + 1))

    # jamais labellisé : comparé, comme dans l'appli, aux 3 certificats les plus proches
    # parmi les AUTRES sons (3 occasions de se tromper par son)
    img, _ = spectrogramme(x, sr)
    for k, proche in enumerate(_classement(fingerprint(img, sch), refs, [n for n in noms if n != nom])[:3]):
        mesurer("inconnu", f"candidat {k + 1}", x, sr, contre=proche)
    if partie == "inconnus":
        return lignes
    for a, f in ATTAQUES.items():
        mesurer("authentique", a, *f(x, sr))
    b, sb = sons[noms[(noms.index(nom) + 7) % len(noms)]]
    autre = resample_poly(b, sr, sb) if sb != sr else b
    for f in ("2 s remplacées par un autre son", "0,6 s remplacées par un passage du même son", "1 s rendue muette"):
        mesurer("autre montage", f, FALSIFS[f](x, sr, autre)[0], sr)
    for d in DUREES:
        for genre in ("coupe", "insertion"):
            p = position(nom, genre, d)
            y, t = couper(x, sr, d, p) if genre == "coupe" else inserer(x, sr, d, p, autre)
            mesurer(genre, "direct", y, sr, t, d)
            if y.size >= sr:
                mesurer(genre, "Opus", *ATTAQUES[OPUS](y, sr), t, d)
            else:
                mesurer(genre, "Opus", y, sr, t, d)
    return lignes


def bilan(L):
    noms = sorted({r["nom"] for r in L})
    moities = [set(noms[0::2]), set(noms[1::2])]
    auth = [r for r in L if r["genre"] == "authentique"]
    inc = [r for r in L if r["genre"] == "inconnu"]
    print(f"{len(noms)} sons, {len({r['cle'] for r in L})} clés ; {len(auth)} copies authentiques, {len(inc)} comparaisons de sons inconnus (3 par son)")
    sa = sorted((r["score"] for r in auth), reverse=True)
    print("Scores des copies authentiques, les plus hauts : " + ", ".join(f"{v:.1f}" for v in sa[:6]))
    for c in sorted({r["cle"] for r in L}):
        print(f"  clé {c} : max {max(r['score'] for r in auth if r['cle'] == c):.1f}")
    for a in ATTAQUES:
        print(f"  {a:32} max {max(r['score'] for r in auth if r['variante'] == a):.1f}")
    print(f"Inconnus : score max {max(r['score'] for r in inc):.1f}, accord2 max {max(r['accord2'] for r in inc):.2f}")

    fa = fi = 0
    det = {}
    for i in (0, 1):
        A, B = moities[i], moities[1 - i]
        seuil = max(r["score"] for r in auth if r["nom"] in A)
        acc = max(r["accord2"] for r in inc if r["nom"] in A)
        print(f"Limites fixées sur la moitié {i + 1} : score > {seuil:.2f}, accord2 > {acc:.3f}")
        alerte = lambda r: r["score"] > seuil and r["accord2"] > acc
        fa += sum(alerte(r) for r in auth if r["nom"] in B)
        fi += sum(alerte(r) for r in inc if r["nom"] in B)
        for r in L:
            if r["nom"] not in B or r["genre"] not in ("coupe", "insertion"):
                continue
            k = det.setdefault((r["genre"], r["d"], r["variante"]), [0] * 7)
            k[0] += 1
            k[4] += r.get("rang", 99) == 1; k[5] += r.get("rang", 99) <= 3; k[6] += montage(r)
            if alerte(r):
                k[1] += 1
                k[2] += r["type"] == r["genre"]
                k[3] += abs(r["instant_s"] - r["vrai"]) <= 0.5
    print(f"\nFausses alarmes (autre moitié) : {fa}/{len(auth)}   inconnus pris pour un montage : {fi}/{len(inc)}")
    print(f"Limites fixes de l'appli (score > {SEUIL_SCORE}, accord2 > {SEUIL_ACCORD}) : fausses alarmes "
          f"{sum(map(montage, auth))}/{len(auth)}, inconnus {sum(map(montage, inc))}/{len(inc)}")
    for f in FALSIFS:
        R = [r for r in L if r["genre"] == "autre montage" and r["variante"] == f]
        if R:
            print(f"  {f} : pris pour une coupe ou une insertion {sum(map(montage, R))}/{len(R)}")
    print(f"\n{'montage':26}{'détecté':>10}{'bon type':>10}{'à 0,5 s':>9}{'limites appli':>15}{'certificat 1er':>16}{'dans les 3':>12}")
    for (g, d, v), k in sorted(det.items(), key=lambda z: (z[0][0], -z[0][1], z[0][2] != "direct")):
        print(f"{g + f' {d} s, {v}':26}{f'{k[1]}/{k[0]}':>10}{k[2]:>10}{k[3]:>9}{f'{k[6]}/{k[0]}':>15}{k[4]:>16}{k[5]:>12}")
    print("(bon type et instant : comptés parmi les détections ; « limites appli » : avec les limites fixes ; certificat 1er / dans les 3 : rang sans identifiant,\n"
          " par les niveaux 1-2, comme dans l'appli ; la détection, elle, suppose le bon certificat)")


def main():
    t0 = time.time()
    if sys.argv[1:] == ["bilan"]:
        with open("resultats/coupes.json", encoding="utf-8") as f:
            return bilan(json.load(f))
    L, partie, n_cles = [], "tout", 3
    if sys.argv[1:] == ["inconnus"]:         # refait seulement cette partie, garde le reste
        partie = "inconnus"
        with open("resultats/coupes.json", encoding="utf-8") as f:
            L = [r for r in json.load(f) if r["genre"] != "inconnu"]
        n_cles = len({r["cle"] for r in L})
    elif len(sys.argv) > 1:
        n_cles = int(sys.argv[1])
    taches = [(c, n, partie) for c in range(n_cles) for n in charger()]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 2)) as ex:
        for i, r in enumerate(ex.map(tache, taches)):
            L += r
            print(f"{i + 1}/{len(taches)}", end=" ", file=sys.stderr, flush=True)
    with open("resultats/coupes.json", "w", encoding="utf-8") as f:
        json.dump(L, f, ensure_ascii=False, indent=0, default=float)
    bilan(L)
    print(f"durée de l'expérience : {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
