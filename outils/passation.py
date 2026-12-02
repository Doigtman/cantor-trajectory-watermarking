#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Choix de la branche suivante, pour CHAQUE passation (règle héréditaire, REGLES_DE_TRAVAIL.md § 7).

  python outils/passation.py tirer --branche ID

Lecture retenue de la règle de l'auteur (2 décembre 2026) :
- une fois sur deux (tirage), le choix est fait au hasard : 1 chance sur 3 de poursuivre la branche
  courante, 2 sur 3 de passer à une autre branche ;
- l'autre fois, l'instance suivante choisit librement, et note pourquoi.
« Autre branche » : tirée uniformément parmi les autres sommets de type « branche » du graphe.
Graine tirée une fois (module secrets), notée dans research/passations/tirages.md, jamais refaite.
"""
from __future__ import annotations
import datetime, random, secrets, sys
from graphe import CHEMIN, RACINE, charger, git

JOURNAL = RACINE / "research" / "passations" / "tirages.md"


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) != 3 or argv[0] != "tirer" or argv[1] != "--branche":
        print(__doc__)
        return 2
    courante = argv[2]
    g = charger()
    branches = sorted(s["id"] for s in g["sommets"] if s["type"] == "branche")
    if courante not in branches:
        sys.exit(f"{courante} n'est pas une branche du graphe.")
    graine = secrets.randbits(64)
    rng = random.Random(graine)
    if rng.random() < 0.5:
        if rng.random() < 1 / 3:
            choix = f"poursuivre `{courante}` (tirage au hasard, 1 chance sur 3)"
        else:
            autre = rng.choice([b for b in branches if b != courante])
            choix = f"passer à `{autre}` (tirage au hasard, 2 chances sur 3 ; autre branche tirée parmi {len(branches) - 1})"
    else:
        choix = "choix libre de l'instance suivante (tirage au hasard, 1 chance sur 2) : noter la branche choisie et pourquoi"
    commit = git("rev-parse", "--short=12", "HEAD").strip()
    texte = (f"- {datetime.datetime.now().isoformat(timespec='seconds')} — branche courante `{courante}`, "
             f"graine {graine}, graphe `{commit}:{CHEMIN}` : **{choix}**")
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    if not JOURNAL.exists():
        JOURNAL.write_text("# Tirages des passations\n\nAjouts seulement. Méthode : `outils/passation.py`.\n\n",
                           encoding="utf-8", newline="\n")
    with open(JOURNAL, "a", encoding="utf-8", newline="\n") as f:
        f.write(texte + "\n")
    print(texte)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
