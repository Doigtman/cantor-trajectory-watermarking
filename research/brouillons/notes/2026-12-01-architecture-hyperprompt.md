# Architecture hyperprompt : graphes, copies et références

**Date :** 1er décembre 2026. **Origine :** message de l'auteur du même jour (D1, décrite dans `research/ROADMAP.md`, « Demandes à suivre »). **Thèmes :** hyperprompt, graph-friendly. **Statut :** idées de l'auteur reformulées, incomplètes et non vérifiées.

- Donner un label au graphe dans lequel on se situe.
- Un objet est au minimum un graphe avec un sommet de référence.
- **Copie pratique :** copier le graphe et changer l'adresse du sommet de référence de la copie. Garder les deux graphes et relier seulement leurs sommets de référence, par une flèche ou une arête éventuellement typée (texte ou autre).
- **Autre possibilité :** relier directement les graphes par une méta-arête. Elle demande un niveau méta supplémentaire ; à garder comme piste théorique.
- **Fourre-tout :** par défaut, un simple espace de dépôt, avec si besoin un petit texte d'explication. Il pourra être classé, complété ou pointer vers des liens pour prendre moins de place.

**À recevoir :** une capture vidéo d'un échange avec ChatGPT sur ce sujet. Elle pourra contenir d'autres précisions ; ne pas les deviner. Avant de l'ajouter au dépôt, vérifier sa taille et les informations personnelles visibles ou audibles. Si elle est trop lourde, utiliser un lien.

**Déjà proche de cette idée :** `hypergraph/README.md` et `hypergraph/graph.json`, dans la branche GitHub `research/authenticity-product-20261123`, non fusionnée au 1er décembre 2026.

## Ajout du 2 décembre 2026 : la boucle de travail en place

**Statut :** ce qui existe et a été testé dans la branche `exploration/hyperprompts-cantor` (pull request n° 7). Les règles viennent de l'auteur (`research/REGLES_DE_TRAVAIL.md`) ; les outils sont des choix de l'agent, modifiables.

**1. Un seul graphe de travail : `label/hyperprompt/graphe.json`** (décision de l'auteur, 2 décembre). `hypergraph/graph.json` reste dans l'historique Git.
- *Branche* = sommet de type « branche » (pas une branche Git) : parents, voisines, hyperprompt (arbre de prompts, chaque nœud avec ses dépendances `dep`, prises parmi ses ancêtres), hypothèses, degré, sources, risques, prochain essai.
- *Dépendance* = sommet de type « dépendance » relié à tous ses facteurs (arêtes `relie`), avec un statut : inconnu, indépendance supposée, dépendance observée, ou pas de dépendance détectée (avec le test et ses limites). Une dépendance à trois n'est jamais réduite à des arêtes deux à deux.
- *Degrés* : pressenti, nommé, défini, implémenté, mesuré-confirmé, mesuré-réfuté, ouvert-conflit. Les propositions entrent « pressenties ».
- *Citer une version* : `commit:chemin#identifiant` (`outils/graphe.py citer ID`). C'est la forme déjà pratique de l'idée « copie + sommet de référence » ci-dessus : le commit joue le rôle de la copie.

**2. Le cycle** : choisir un nœud du graphe → petit essai → résultat noté, même négatif (fichier dans `label/resultats/` et sommet mis à jour) → `outils/graphe.py verifier` → proposer les branches suivantes. Au plus 5 cycles, puis un bilan court (`research/bilans/`).

**3. Relecture aléatoire selon Cantor** (`outils/relecture.py`) : chaque message de l'auteur et chaque cycle compte ; tous les 4 ou 5, une relecture. Partition en base 5, 2 morceaux gardés : intervalle gardé = lire dans la branche courante, trou = sauter dans le graphe à une distance égale à la taille du trou (1 à 5 arêtes). Même découpe pour le texte. Tirages par script, jamais refaits, notés dans `research/relectures/journal.md`. « Partition monochrome » a deux sens (trous ou intervalles) : conflit laissé à l'auteur.

**4. Passation entre sessions** (`research/PASSATION_*.md`) : contient toujours, par règle héréditaire, le choix de la branche suivante (une fois sur deux tiré au sort par `outils/passation.py` : 1/3 poursuivre, 2/3 autre branche) et l'état de la relecture aléatoire. Une nouvelle session ouverte dans le dossier du projet lit `CLAUDE.md`, qui l'envoie vers les règles, la dernière passation et le dernier bilan.

```
CLAUDE.md ─► REGLES_DE_TRAVAIL.md ─► PASSATION (choix de branche, relecture) ─► graphe.json
                                                                                   │
           journal des relectures ◄── relecture.py ◄── compteur ◄── cycle : nœud → essai → résultat
```

**Limites connues.** Le graphe a 46 sommets : la « profondeur » de la partition est réduite en conséquence, et rien ne permet de parler de propriété fractale mesurée. Les relectures peuvent retomber sur les mêmes passages (constat de la relecture 2 ; proposition « favoriser les passages jamais lus » en attente de l'auteur).
