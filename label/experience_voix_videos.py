#!/usr/bin/env python3
"""Son : deux enregistrements NOUVEAUX de l'auteur (webcam, 2 décembre 2026, 20 h 44 ; 9,4 et 12,1 s ;
AAC 48 kHz ramené à 16 kHz mono ; son faible : -44,5 dB en moyenne). Jumelle Claude, cycle 2.

Décision éclairée (écrite AVANT l'essai) :
A) Un son jamais labellisé, enregistré un AUTRE jour avec un AUTRE micro, peut-il être pris pour une copie
   d'un des 46 extraits enregistrés ? La marge connue est mince : accord grossier max 0,821 pour un seuil de
   0,845 (resultats/voix_reelles.txt, § 5). Si un nouveau son dépasse 0,845 avec une des 5 clés, le seuil ou
   la zone de garantie (br.zone-garantie) doit être revu ; s'il approche à moins de 0,01, le signaler.
B) Les mêmes tests que voix_reelles sur ces deux sons courts et faibles (copies authentiques, falsifications).
   ÉCART D'INDÉPENDANCE : un titre de commit de la jumelle ChatGPT, vu par erreur, parlait de « continuité sur
   pistes courtes ». B n'est donc pas une idée indépendante ; A l'est.

Les sons ne sont pas dans le dépôt ; seuls les chiffres y vont.
Usage : python experience_voix_videos.py DOSSIER_DES_WAV
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import soundfile as sf
import experience_voix_reelles as V
from cantor_label import fingerprint
from cantor_label.son import spectrogramme
from cantor_label.verif import aligner, taux_par_niveau
from cantor_label.continuite import analyser, montage

CLES = range(5)


def partie_a(args):
    cle, nouveaux = args
    sch, anciens = V.schema(cle), V.charger()
    refs = {n: fingerprint(spectrogramme(*anciens[n])[0], sch) for n in anciens}
    out = []
    for nom, (x, sr) in nouveaux.items():
        img, duree = spectrogramme(x, sr)
        meilleur = None
        for m in refs:  # on teste TOUS les certificats, pas seulement les 3 premiers : borne pessimiste
            xa, p, acc_g = aligner(img, refs[m], sch)
            if meilleur is None or acc_g > meilleur[1]:
                meilleur = (m, acc_g, xa)
        m, acc_g, xa = meilleur
        t = taux_par_niveau(refs[m], fingerprint(xa, sch))
        acc_f = float(np.mean([t[("moyenne", 3)][0], t[("moyenne", 4)][0]]))
        c = analyser(img, refs[m], sch, duree)
        out.append({"cle": cle, "nom": nom, "plus_proche": m, "acc_g": float(acc_g), "acc_f": acc_f,
                    "accepte": bool(acc_g >= V.S_GROS and acc_f >= V.S_FIN), "montage": montage(c)})
    return out


def main():
    dossier = sys.argv[1]
    nouveaux = {os.path.basename(f)[:-4]: sf.read(f) for f in sorted(glob.glob(f"{dossier}/*.wav"))}
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 4)) as ex:
        A = [r for L in ex.map(partie_a, [(k, nouveaux) for k in CLES]) for r in L]
    V.DOSSIER = dossier  # partie B : les deux sons nouveaux deviennent les originaux
    B = [r for k in CLES for n in nouveaux for r in V.tache((k, n))]
    txt = [__doc__.strip().splitlines()[0], "",
           f"A) Sons jamais labellisés contre les 46 extraits enregistrés, {len(CLES)} clés, TOUS les certificats essayés :"]
    for r in A:
        txt.append(f"   clé {r['cle']} {r['nom']} → {r['plus_proche']} : accord grossier {r['acc_g']:.3f} (seuil {V.S_GROS}), "
                   f"fin {r['acc_f']:.3f} (seuil {V.S_FIN}), accepté {r['accepte']}, montage {r['montage']}")
    mx = max(r["acc_g"] for r in A)
    txt += [f"   max accord grossier : {mx:.3f} ; marge au seuil {V.S_GROS - mx:+.3f} ; acceptés {sum(r['accepte'] for r in A)}/{len(A)}", "",
            "B) Deux sons courts et faibles comme originaux (même règle que voix_reelles, 5 clés) :"]
    for g in ("authentique", "falsification"):
        for v in dict.fromkeys(r["variante"] for r in B if r["genre"] == g):
            L = [r for r in B if r["genre"] == g and r["variante"] == v]
            f = sum(r["fenetres"] for r in L); c = sum(r["continuite"] for r in L)
            s = sum(r["fenetres"] or r["continuite"] for r in L); i = sum((not r["connu"]) and not r["continuite"] for r in L)
            txt.append(f"   {g[:5]} {v:55s} fenêtres {f}/{len(L)}  continuité {c}/{len(L)}  signalé {s}/{len(L)}  inconnu {i}")
    open("resultats/voix_videos.txt", "w", encoding="utf8").write("\n".join(txt) + "\n")
    json.dump({"A": A, "B": B}, open("resultats/voix_videos.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("\n".join(txt))


if __name__ == "__main__":
    main()
