# Trad, premier prototype évolutif

Trajet `br.trad → p0, p1, p2, p3`. Le module travaille sur des coordonnées et des observations binaires, avec NaN pour un point absent. Il classe des partitions de Cantor fermées dans une famille finie. Pour chaque partition, il maximise la corrélation centrée sur des profondeurs et des géométries candidates. Le verdict est `identifie`, `ambigu` ou `rien`. Un score est une corrélation, sans interprétation en probabilité.

L’évolution actuelle porte sur la grille de décalage et d’échelle. Le modèle propose un voisinage affine borné et calibre son seuil sur un lot nul. Il promeut une version seulement si elle trouve davantage de bonnes partitions sur la validation, conserve chaque bonne réponse précédente et n’augmente ni les identifications erronées ni les alertes sur bruit. Un refus rend l’objet validé précédent. Après la promotion, un lot séparé teste la généralisation. La famille de partitions et la marge d’ambiguïté restent fixées. Le versionnement reste en mémoire.

## Premier essai

```sh
python3 -m label.experience_trad_evolutif
```

L’essai simule des inversions de points, une corruption en bloc, une zone manquante et des affinités présentes dans la grille proposée. Sur le lot séparé, la version enrichie passe de 14 à 36 identifications correctes sur 48. Les identifications erronées passent de 1 à 0 sur ces mêmes cas. Sur 120 réalisations de bruit, le prototype enrichi déclenche une alerte, contre zéro pour le témoin. La validation finie ne garantit donc pas l’absence de régression hors échantillon. La première extension est promue, la seconde est rejetée. Un contrôle construit avec deux partitions indistinguables sur les points disponibles vérifie le verdict `ambigu`.

Suite : utiliser des affinités entre les points de la grille, des fonds structurés proches des candidats et des partitions équivalentes. Former la proposition sur des lots distincts des lots de promotion, et renouveler le lot de validation avant chaque itération réelle.

## Choisir sous contrainte

`trad.restreindre(admissible)` produit une version de travail avec les seuls candidats satisfaisant le prédicat. La version d’origine est inchangée. Le prédicat reçoit `(base, chiffres_conservés)`. Pour une contrainte sur les trous, calculer le complément dans `range(base)`.

```python
def symetrique(partition):
    base, conserves = partition
    return set(conserves) == {base - 1 - d for d in conserves}

verdict = trad.restreindre(symetrique).predire(observation)
```

On peut combiner symétrie, cardinalité, chiffres imposés ou exclus dans le même prédicat. Le filtrage conserve le seuil et la marge du modèle. Plusieurs candidats admissibles trop proches donnent `ambigu`. Des données insuffisantes ou un score sous le seuil donnent `rien`, même avec un seul admissible. Une contrainte qui exclut toute la famille signale une erreur de configuration. Le choix reste conditionnel à la validité de la contrainte.

Dans la démonstration, les candidats `(4, (0, 3))` et `(4, (0, 2))` coïncident sur la moitié observée. La symétrie du modèle par rapport à son milieu sélectionne `(4, (0, 3))` après filtrage, avec le même score d’observation qu’avant.
