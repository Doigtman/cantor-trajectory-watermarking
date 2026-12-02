# Trad, premier prototype évolutif

Trajet `br.trad → p0, p1, p2, p3`. Le module travaille sur des coordonnées et des observations binaires, avec NaN pour un point absent. Il classe des partitions de Cantor fermées dans une famille finie. Pour chaque partition, il maximise la corrélation centrée sur des profondeurs et des géométries candidates. Le verdict est `identifie`, `ambigu` ou `rien`. Un score est une corrélation, sans interprétation en probabilité.

L’évolution actuelle porte sur la grille de décalage et d’échelle. Le modèle propose un voisinage affine borné et calibre son seuil sur un lot nul. Il promeut une version seulement si elle trouve davantage de bonnes partitions sur la validation, conserve chaque bonne réponse précédente et n’augmente ni les identifications erronées ni les alertes sur bruit. Un refus rend l’objet validé précédent. Après la promotion, un lot séparé teste la généralisation. La famille de partitions et la marge d’ambiguïté restent fixées. Le versionnement reste en mémoire.

## Premier essai

```sh
python3 -m label.experience_trad_evolutif
```

L’essai simule des inversions de points, une corruption en bloc, une zone manquante et des affinités présentes dans la grille proposée. Sur le lot séparé, la version enrichie passe de 14 à 36 identifications correctes sur 48. Les identifications erronées passent de 1 à 0 sur ces mêmes cas. Sur 120 réalisations de bruit, le prototype enrichi déclenche une alerte, contre zéro pour le témoin. La validation finie ne garantit donc pas l’absence de régression hors échantillon. La première extension est promue, la seconde est rejetée. Un contrôle construit avec deux partitions indistinguables sur les points disponibles vérifie le verdict `ambigu`.

Suite : utiliser des affinités entre les points de la grille, des fonds structurés proches des candidats et des partitions équivalentes. Former la proposition sur des lots distincts des lots de promotion, et renouveler le lot de validation avant chaque itération réelle.
