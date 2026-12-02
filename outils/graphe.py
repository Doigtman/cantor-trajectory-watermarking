#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Vérifie, affiche et cite le graphe de travail label/hyperprompt/graphe.json.

  python outils/graphe.py verifier                   identifiants uniques, arêtes valides, contrats des branches
  python outils/graphe.py afficher ID [ID…] [-r 1]   dessin Mermaid de la partie autour de ces sommets
  python outils/graphe.py citer ID [commit]          commit:chemin#identifiant (le sommet doit exister dans ce commit)

Contrats vérifiés (choix de l'agent, voir research/REGLES_DE_TRAVAIL.md) :
- type « branche » : tous les champs de CHAMPS_BRANCHE ; parents et voisines sont aussi des arêtes du graphe ;
  hyperprompt = arbre de prompts, et dep(s) ne contient que des ancêtres de s ;
- type « dépendance » : un groupe étudié. Le sommet est relié à TOUS ses facteurs (arêtes « relie »)
  et porte un des 4 statuts de STATUTS. Les deux derniers statuts exigent un test et ses limites.
"""
from __future__ import annotations
import json, subprocess, sys
from collections import Counter, deque
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CHEMIN = "label/hyperprompt/graphe.json"
CHAMPS_BRANCHE = ("parents", "voisines", "hyperprompt", "hypotheses", "sources", "risques", "prochain_essai")
STATUTS = ("inconnu", "indépendance supposée", "dépendance observée", "pas de dépendance détectée")


def git(*args):
    return subprocess.run(["git", *args], cwd=RACINE, capture_output=True, check=True).stdout.decode("utf-8")


def charger(commit=None):
    texte = git("show", f"{commit}:{CHEMIN}") if commit else (RACINE / CHEMIN).read_text(encoding="utf-8")
    return json.loads(texte)


def voisinage(g):
    """Adjacence sans tenir compte du sens ; les boucles sont ignorées."""
    adj = {s["id"]: set() for s in g["sommets"]}
    for a in g["aretes"]:
        if a["de"] != a["vers"]:
            adj[a["de"]].add(a["vers"])
            adj[a["vers"]].add(a["de"])
    return adj


def distances(adj, depart):
    d, file = {depart: 0}, deque([depart])
    while file:
        x = file.popleft()
        for y in adj[x]:
            if y not in d:
                d[y] = d[x] + 1
                file.append(y)
    return d


def _verifier_hyperprompt(sid, hp, err):
    noeuds = hp.get("noeuds", []) if isinstance(hp, dict) else []
    ids = [n.get("id") for n in noeuds]
    if not ids or len(ids) != len(set(ids)):
        err.append(f"{sid} : hyperprompt vide, ou identifiants de prompts en double")
        return
    parent = {n["id"]: n.get("parent") for n in noeuds}
    racines = [n for n, p in parent.items() if p is None]
    if len(racines) != 1:
        err.append(f"{sid} : l'arbre de prompts doit avoir une seule racine (trouvé : {racines})")
    for n in noeuds:
        anc, p = [], n.get("parent")
        while p is not None:
            if p not in parent or p in anc or p == n["id"]:
                err.append(f"{sid}/{n['id']} : parent absent ou cycle ({p})")
                break
            anc.append(p)
            p = parent[p]
        if not n.get("prompt"):
            err.append(f"{sid}/{n['id']} : prompt vide")
        if "dep" not in n:
            err.append(f"{sid}/{n['id']} : dep(s) absent (écrire [] si sans contexte)")
        hors = set(n.get("dep", [])) - set(anc)
        if hors:
            err.append(f"{sid}/{n['id']} : dep(s) contient des non-ancêtres {sorted(hors)}")


def verifier(g):
    err, avis = [], []
    ids = [s["id"] for s in g["sommets"]]
    err += [f"identifiant en double : {i}" for i, n in Counter(ids).items() if n > 1]
    connus, degres = set(ids), set(g["poset"]["elements"])
    for a, b in g["poset"]["ordre"]:
        if not {a, b} <= degres:
            err.append(f"poset : élément inconnu dans ({a}, {b})")
    for a in g["aretes"]:
        nom = f"arête {a.get('de')} → {a.get('vers')}"
        err += [f"{nom} : sommet absent {a.get(k)}" for k in ("de", "vers") if a.get(k) not in connus]
        if not a.get("type"):
            err.append(f"{nom} : type absent")
        if a.get("def") not in degres:
            err.append(f"{nom} : degré inconnu {a.get('def')}")
    if err:
        return err, avis                      # la suite suppose des arêtes valides
    adj = voisinage(g)
    for s in g["sommets"]:
        sid = s["id"]
        if s.get("def") not in degres:
            err.append(f"{sid} : degré inconnu {s.get('def')}")
        if s.get("type") == "branche":
            err += [f"{sid} : champ absent ou vide « {c} »" for c in CHAMPS_BRANCHE if not s.get(c)]
            for c in ("parents", "voisines"):
                for v in s.get(c) or []:
                    if v not in connus:
                        err.append(f"{sid} : {c} cite un sommet absent {v}")
                    elif v not in adj[sid]:
                        err.append(f"{sid} : {c} cite {v}, mais aucune arête ne les relie")
            for p in s.get("parents") or []:
                if not any((a["de"], a["vers"], a["type"]) == (sid, p, "enfant_de") for a in g["aretes"]):
                    err.append(f"{sid} : arête « enfant_de » vers {p} absente")
            if s.get("hyperprompt"):
                _verifier_hyperprompt(sid, s["hyperprompt"], err)
        if s.get("type") == "dépendance":
            f = s.get("facteurs", [])
            relies = {a["vers"] for a in g["aretes"] if a["de"] == sid and a["type"] == "relie"}
            if len(set(f)) < 2 or set(f) != relies:
                err.append(f"{sid} : les arêtes « relie » {sorted(relies)} doivent couvrir exactement {f} (au moins 2)")
            if s.get("statut") not in STATUTS:
                err.append(f"{sid} : statut inconnu « {s.get('statut')} »")
            elif s["statut"] in STATUTS[2:] and not (s.get("test") and s.get("limites")):
                err.append(f"{sid} : statut « {s['statut']} » sans test ou sans limites")
            for sg in s.get("sous_groupes", []):     # statut propre à chaque sous-groupe étudié
                if not set(sg.get("facteurs", [])) <= set(f) or len(sg.get("facteurs", [])) < 2:
                    err.append(f"{sid} : sous-groupe {sg.get('facteurs')} hors des facteurs du sommet")
                if sg.get("statut") not in STATUTS or (sg["statut"] in STATUTS[2:] and not sg.get("test")):
                    err.append(f"{sid} : sous-groupe {sg.get('facteurs')} : statut inconnu ou sans test")
    isoles = sorted(i for i in ids if not adj[i])
    if isoles:
        avis.append(f"sommets isolés (jamais atteints par un saut) : {', '.join(isoles)}")
    vus, tailles = set(), []
    for i in ids:
        if i not in vus:
            comp = set(distances(adj, i))
            vus |= comp
            tailles.append(len(comp))
    avis.append(f"tailles des morceaux reliés : {sorted(tailles, reverse=True)}")
    return err, avis


def afficher(g, centres, rayon):
    par_id, adj = {s["id"]: s for s in g["sommets"]}, voisinage(g)
    garde = set()
    for c in centres:
        if c not in par_id:
            sys.exit(f"sommet inconnu : {c}")
        garde |= {x for x, d in distances(adj, c).items() if d <= rayon}
    nom = {sid: f"n{k}" for k, sid in enumerate(sorted(garde))}
    L = ["```mermaid", "graph LR"]
    for sid in sorted(garde):
        s = par_id[sid]
        o, f = ("{{", "}}") if s["type"] == "dépendance" else ("([", "])") if s["type"] == "branche" else ("[", "]")
        sous = s["statut"] if s["type"] == "dépendance" else s["def"]
        L.append(f'  {nom[sid]}{o}"{sid}<br/>{sous}"{f}')
    for a in g["aretes"]:
        if a["de"] in garde and a["vers"] in garde:
            L.append(f'  {nom[a["de"]]} -->|"{a["type"]}"| {nom[a["vers"]]}')
    return "\n".join(L + ["```"])


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = argv[0] if argv else ""
    if cmd == "verifier":
        g = charger()
        err, avis = verifier(g)
        for a in avis:
            print("note   :", a)
        for e in err:
            print("ERREUR :", e)
        print(f"{len(g['sommets'])} sommets, {len(g['aretes'])} arêtes, {len(err)} erreur(s)")
        return 1 if err else 0
    if cmd == "afficher" and len(argv) > 1:
        rayon, centres = 1, argv[1:]
        if "-r" in centres:
            k = centres.index("-r")
            rayon, centres = int(centres[k + 1]), centres[:k] + centres[k + 2:]
        print(afficher(charger(), centres, rayon))
        return 0
    if cmd == "citer" and len(argv) in (2, 3):
        commit = git("rev-parse", "--short=12", argv[2] if len(argv) == 3 else "HEAD").strip()
        if argv[1] not in {s["id"] for s in charger(commit)["sommets"]}:
            sys.exit(f"{argv[1]} n'existe pas dans {commit}:{CHEMIN}")
        print(f"{commit}:{CHEMIN}#{argv[1]}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
