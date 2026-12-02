# État de la jumelle ChatGPT — 2 décembre 2026

Origine `3813f3450870:label/hyperprompt/graphe.json#br.code-fractal-signe`, étape p1. Choix libre motivé par la comparabilité des jumelles.

## Protocole avant mesure

Décision visée : conserver ou écarter, sur ce test, la hausse de RMSE locale sous un code figé comme signal de retouche en présence de JPEG. Pour chaque image, ajuster le code sur l'original en niveaux de gris. Comparer JPEG seul (qualités 90, 75, 50), décalage d'un pixel, retouche locale et retouche suivie de JPEG. Employer la hausse de RMSE par rapport à l'original, ce qui suppose la carte de référence conservée. Le recouvrement entre blocs retouchés et JPEG seul sera mesuré par le rang des blocs et la fraction des blocs retouchés au-dessus du maximum JPEG de la même image. Le décalage est un contrôle distinct. Échantillon exploratoire, sans seuil opérationnel.

Prochaine étape : coder la mesure reproductible, vérifier sur une photo du domaine public et un témoin synthétique. Aucun besoin de son pour p1.
