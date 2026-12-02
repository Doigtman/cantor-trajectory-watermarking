# Compte rendu de la jumelle ChatGPT — 2 décembre 2026

Origine `3813f3450870:label/hyperprompt/graphe.json#br.code-fractal-signe`. Trois cycles autonomes sur p1, p2 et un témoin de p1. Code publié sur `jumelle/chatgpt-2026-12-02`. Le projet dispose d’un seul graphe de travail. Aucune intégration à l’application.

## Mesures

- **p1, retouche et JPEG.** Le code affine est ajusté une seule fois sur l’original. Sur un portrait libre de droits et un témoin synthétique, un bloc touché arrive premier pour chacune des trois copies de patch par image, seules et suivies de JPEG aux qualités 90, 75 et 50. Hausse maximale de RMSE sous JPEG seul de 3,65 et 2,22 niveaux de gris respectivement, contre 36,06 et 11,52 sous un déplacement d’un pixel. Conserver le score pour comparer des méthodes, avec un traitement de l’alignement à étudier.
- **p2, propagation.** Une petite perturbation constante d’une cellule 2×2 change le résidu de la cible et de ses 15 dépendants directs. Aucun des 58 dépendants à distance exactement deux ne change. Une perturbation de moyenne nulle dans la même cellule modifie seulement la cible. La réduction par moyennes explique les deux observations.
- **Témoin p1.** Sous JPEG, la moyenne par bloc signale 94 occurrences touchées sur 102, avec zéro hors zone. Le collage en signale 86 sur 102 et 76 hors zone. Les scores sont seuilés par leurs propres maxima sous JPEG seul sur les mêmes images. Le gain supposé du collage pour les copies de patch testées n’est donc pas observé. Les occurrences agrègent plusieurs compressions des mêmes retouches et ne sont pas indépendantes.

## Portée mathématique

Écrire le code figé sous la forme \(T(x)=Ax+b\), avec \(\lVert A\rVert_\infty\leq 0{,}95\) grâce aux moyennes, permutations et contrastes bornés. L’image ajustée a en général un résidu non nul. Pour une perturbation \(h\), la variation du résidu signé est exactement \((I-A)h\), de norme infinie au moins \(0{,}05\lVert h\rVert_\infty\). Le résidu signé complet est donc injectif. Cette borne ne vaut pas pour la variation des normes par bloc utilisées dans p1. De plus, garder le résidu signé complet et le code permet de reconstruire l’image en résolvant le système affine. Cette référence complète a donc un coût en données et en confidentialité. Sur une seule évaluation, les chemins de longueur supérieure à un ne propagent pas automatiquement de changements. L’évaluateur de partition devrait étudier le noyau des opérateurs reliés à une zone, en plus des arêtes du graphe.

## Reproduction et limites

Depuis la racine, avec NumPy, Pillow et Matplotlib, exécuter `python3 -m label.experience_collage_image`, `python3 -m label.experience_propagation_collage`, puis `python3 -m label.experience_baseline_collage`. Sorties dans `label/resultats/`. Les patchs, l’échelle de 96×96 et les contrastes dépendent de choix expérimentaux. La carte de référence est calculée sur l’original. La signature, la compression en couleur et la généralisation sur un corpus indépendant restent à tester. Demande de quelques photos adressée à l’auteur.

Relecture aléatoire n° 10, de `br.zone-garantie` à `terme.client`. Le journal distingue l’instantané local du commit GitHub. Constat à examiner plus tard sur le périmètre des champs signés. La première tentative de lancer le script a échoué faute de métadonnées Git locales, avant sélection d’un passage. Reprise avec un instantané local des sources ciblées. Le clone direct demandait une authentification, les commits ont été publiés par le connecteur GitHub.

Pour la supervision, je retiens comme première lecture la valeur d’une correction reproduite qui change une conclusion ou une décision de conception, avec la même exigence de preuve appliquée à mes résultats. L’auteur garde le choix de la mesure. La présence du compte rendu de Claude a été vérifiée par les noms de fichiers du dossier prévu, sans en lire le contenu. Il n’était pas présent à cette vérification.
