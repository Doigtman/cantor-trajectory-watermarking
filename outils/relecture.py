#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Relectures aléatoires selon Cantor (règles : research/REGLES_DE_TRAVAIL.md, section 5).

  relecture.py prompt "description"        compte un prompt (message de l'auteur ou cycle autonome)
  relecture.py lire [--branche ID]         fait la relecture due (--branche : seulement la toute première fois)
  relecture.py constat "texte"             note les constats de la dernière relecture (ou « aucun constat »)
  relecture.py etat

Vocabulaire : « cellule gardée » = intervalle CONSERVÉ ; « trou » = partie RETIRÉE entre deux cellules gardées.

Choix de départ, modifiables et non cruciaux :
- unité du graphe = sommet accessible depuis la branche courante ; unité de texte = ligne non vide ;
- profondeur p = le plus grand p <= 5 tel que 5**p <= nombre d'unités (au moins 1 pour le parcours,
  0 pour un texte de moins de 5 lignes : on le lit alors en entier) ;
- partition, profondeur et cellule de départ sont tirées au début d'un parcours, puis fixes jusqu'à la
  dernière cellule gardée ; la cellule de départ n'est jamais la dernière (aucun trou à franchir ensuite) ;
- les textes utilisent la partition du parcours en cours ;
- texte d'une branche = son sommet dans le graphe, puis les fichiers .md, .txt et .py suivis par Git que
  ce sommet cite (chemins cherchés depuis la racine, label/ et research/).

Contre les tirages refaits : la graine est tirée une fois (module secrets) et notée avec le tirage ;
« lire » est refusé si aucune relecture n'est due, ou si la précédente n'a pas de constat.
"""
from __future__ import annotations
import datetime, hashlib, json, random, re, secrets, sys
from pathlib import Path
from graphe import CHEMIN, RACINE, charger, distances, git, voisinage

DOSSIER = RACINE / "research" / "relectures"
ETAT, JOURNAL = DOSSIER / "etat.json", DOSSIER / "journal.md"
BASE, PMAX, CONTEXTE = 5, 5, 6
PAIRES = [(a, b) for a in range(BASE) for b in range(a + 2, BASE)]      # 6 paires non voisines


def profondeur(unites, pmin):
    p = 0
    while p < PMAX and BASE ** (p + 1) <= unites:
        p += 1
    return max(p, pmin)


def cellules(gardes, p):
    """Numéros (base 5, de 0 à 5**p - 1) des 2**p cellules GARDÉES, dans l'ordre."""
    c = [0]
    for _ in range(p):
        c = [BASE * x + d for x in c for d in gardes]
    return c


def taille_trou(k):
    """Taille (1 = la plus fine) du TROU entre les cellules gardées k et k+1 : 1 + zéros finaux de k+1."""
    n, t = k + 1, 1
    while n % 2 == 0:
        n, t = n // 2, t + 1
    return t


def lire_etat():
    if ETAT.exists():
        return json.loads(ETAT.read_text(encoding="utf-8"))
    graine = secrets.randbits(64)
    e = {"prompts_depuis_relecture": 0, "seuil": random.Random(graine).choice([4, 5]), "graine_seuil": graine,
         "numero": 0, "constat_attendu": False, "branche_courante": None, "parcours": None, "prompts": []}
    noter(f"# Journal des relectures selon Cantor\n\nAjouts seulement. Méthode et réglages : `outils/relecture.py`.\n"
          f"Les lectures sans constat sont notées aussi ; elles ne prouvent pas que tout est cohérent.\n\n"
          f"Premier seuil : {e['seuil']} prompts (graine {graine}).")
    return e


def ecrire_etat(e):
    DOSSIER.mkdir(parents=True, exist_ok=True)
    ETAT.write_text(json.dumps(e, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def noter(texte):
    DOSSIER.mkdir(parents=True, exist_ok=True)
    with open(JOURNAL, "a", encoding="utf-8", newline="\n") as f:
        f.write(texte.rstrip() + "\n\n")


def unites_de_texte(sommet, suivis):
    """-> liste de (source, numéro de ligne, texte) : le sommet, puis les fichiers qu'il cite."""
    brut = json.dumps(sommet, ensure_ascii=False, indent=1)
    L = [("sommet", n, t) for n, t in enumerate(brut.splitlines(), 1) if t.strip(" {}[],")]
    fichiers = []
    for m in re.findall(r"[\w./\-]+\.(?:md|txt|py)\b", brut):
        for prefixe in ("", "label/", "research/"):
            f = prefixe + m
            if f in suivis and f not in fichiers:
                fichiers.append(f)
                break
    for f in fichiers:
        t = (RACINE / f).read_text(encoding="utf-8", errors="replace")
        L += [(f, n, x) for n, x in enumerate(t.splitlines(), 1) if x.strip()]
    return L, fichiers


def passage(rng, g, sid, gardes, suivis):
    sommet = next(s for s in g["sommets"] if s["id"] == sid)
    U, fichiers = unites_de_texte(sommet, suivis)
    p = profondeur(len(U), 0)
    c = rng.choice(cellules(gardes, p))
    n = BASE ** p
    a, z = c * len(U) // n, (c + 1) * len(U) // n
    src = U[a][0]
    z = next((k for k in range(a, z) if U[k][0] != src), z)            # un passage ne mélange pas deux sources
    x, y = U[a][1], U[z - 1][1]
    if src == "sommet":
        lignes = json.dumps(sommet, ensure_ascii=False, indent=1).splitlines()
        empreinte = "dans " + CHEMIN
    else:
        octets = (RACINE / src).read_bytes()
        lignes = octets.decode("utf-8", errors="replace").splitlines()
        empreinte = "sha256 " + hashlib.sha256(octets).hexdigest()[:12]
    d, f = max(1, x - CONTEXTE), min(len(lignes), y + CONTEXTE)
    texte = "\n".join(f"{'>' if x <= k <= y else ' '} {k:4d} {lignes[k - 1]}" for k in range(d, f + 1))
    info = (f"`{sid}` : {src} ({empreinte}), lignes {x}–{y} (contexte lu {d}–{f}) ; "
            f"{len(U)} unités, {len(fichiers)} fichier(s) cité(s), profondeur {p}, cellule gardée n° {c} sur {n}")
    return info, texte


def lire(e, branche):
    if e["constat_attendu"]:
        sys.exit("Refusé : noter d'abord le constat de la relecture précédente.")
    if e["prompts_depuis_relecture"] < e["seuil"]:
        sys.exit(f"Refusé : relecture non due ({e['prompts_depuis_relecture']}/{e['seuil']}).")
    if e["branche_courante"] is None:
        if not branche:
            sys.exit("Première relecture : préciser la branche en cours avec --branche ID.")
        e["branche_courante"] = branche
    elif branche:
        sys.exit("Refusé : le départ est déjà fixé par la relecture précédente.")
    g = charger()
    adj = voisinage(g)
    courante = e["branche_courante"]
    if courante not in adj:
        sys.exit(f"La branche courante {courante} n'existe plus dans le graphe.")
    graine = secrets.randbits(64)
    rng = random.Random(graine)
    suivis = set(git("-c", "core.quotepath=off", "ls-files").splitlines())
    D = distances(adj, courante)
    nouveau = e["parcours"] is None
    if nouveau:
        p = profondeur(len(D), 1)
        e["parcours"] = {"gardes": list(rng.choice(PAIRES)), "profondeur": p, "k": rng.randrange(2 ** p - 1)}
    P = e["parcours"]
    cs, k = cellules(P["gardes"], P["profondeur"]), P["k"]
    info1, texte1 = passage(rng, g, courante, P["gardes"], suivis)
    voulue = taille_trou(k)
    dispo = sorted(set(D.values()) - {0})
    ecart = "aucun"
    if not dispo:
        reelle, arrivee, ecart = 0, courante, "aucune autre branche accessible : branche courante relue"
    else:
        reelle = min(dispo, key=lambda d: abs(d - voulue))
        arrivee = rng.choice(sorted(s for s, d in D.items() if d == reelle))
        if reelle != voulue:
            ecart = f"distance {voulue} absente, distance {reelle} utilisée"
    info2, texte2 = passage(rng, g, arrivee, P["gardes"], suivis)
    seuil = rng.choice([4, 5])
    commit = git("rev-parse", "--short=12", "HEAD").strip()
    modifie = " + modifications non enregistrées" if git("status", "--porcelain", "--", CHEMIN).strip() else ""
    sha = hashlib.sha256((RACINE / CHEMIN).read_bytes()).hexdigest()[:12]
    e["numero"] += 1
    noter("\n".join([
        f"## Relecture {e['numero']} — {datetime.datetime.now().isoformat(timespec='seconds')}", "",
        f"- Graine : {graine} (une seule, utilisée pour tous les tirages ci-dessous, dans l'ordre du script)",
        f"- Graphe : `{commit}:{CHEMIN}`{modifie}, sha256 {sha} ; {len(D)} sommets accessibles sur {len(adj)}",
        f"- Rythme : {e['prompts_depuis_relecture']} prompts depuis la dernière relecture, seuil {e['seuil']} ; "
        f"prochain seuil : {seuil}",
        f"- Parcours ({'nouveau tirage' if nouveau else 'en cours'}) : base {BASE}, intervalles gardés {P['gardes']}, "
        f"profondeur {P['profondeur']}, {len(cs)} cellules gardées ; de la cellule gardée {k + 1} (n° {cs[k]}) "
        f"à la {k + 2} (n° {cs[k + 1]})",
        f"- Trou franchi : taille {voulue} → distance voulue {voulue}, distance réelle {reelle} ; écart : {ecart}",
        f"- Passage 1 (intervalle gardé, non-saut) : {info1}",
        f"- Passage 2 (après le trou, saut) : {info2}"]))
    e.update(branche_courante=arrivee, constat_attendu=True, seuil=seuil, graine_seuil=graine,
             prompts_depuis_relecture=0)
    P["k"] = k + 1
    if P["k"] == len(cs) - 1:
        e["parcours"] = None                 # dernière cellule gardée : nouveau tirage la prochaine fois
    ecrire_etat(e)
    print(f"Relecture {e['numero']} : {courante} → {arrivee} (trou {voulue}, distance {reelle}, écart : {ecart})")
    print(f"\n=== Passage 1 — {info1}\n{texte1}\n\n=== Passage 2 — {info2}\n{texte2}")
    print("\nEnsuite : relecture.py constat \"…\" (même s'il n'y a aucun constat).")


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = argv[0] if argv else ""
    if cmd not in ("prompt", "lire", "constat", "etat") or (cmd in ("prompt", "constat") and len(argv) != 2):
        print(__doc__)
        return 2
    e = lire_etat()
    if cmd == "prompt":
        e["prompts_depuis_relecture"] += 1
        e["prompts"].append({"date": datetime.datetime.now().isoformat(timespec="seconds"), "quoi": argv[1]})
        ecrire_etat(e)
        due = e["prompts_depuis_relecture"] >= e["seuil"]
        print(f"{e['prompts_depuis_relecture']}/{e['seuil']} prompts", "→ RELECTURE DUE" if due else "")
    elif cmd == "lire":
        lire(e, argv[argv.index("--branche") + 1] if "--branche" in argv else None)
    elif cmd == "constat":
        if not e["constat_attendu"]:
            sys.exit("Aucune relecture en attente de constat.")
        noter(f"**Constats (relecture {e['numero']}) :** {argv[1]}")
        e["constat_attendu"] = False
        ecrire_etat(e)
    else:
        print(json.dumps(e, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
