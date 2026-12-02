# État de la jumelle ChatGPT — 2 décembre 2026

Origine `3813f3450870:label/hyperprompt/graphe.json#br.code-fractal-signe`, étape p1. Choix libre motivé par la comparabilité des jumelles.

## Protocole avant mesure

Décision visée : conserver ou écarter, sur ce test, la hausse de RMSE locale sous un code figé comme signal de retouche en présence de JPEG. Pour chaque image, ajuster le code sur l'original en niveaux de gris. Comparer JPEG seul (qualités 90, 75, 50), décalage d'un pixel, retouche locale et retouche suivie de JPEG. Employer la hausse de RMSE par rapport à l'original, ce qui suppose la carte de référence conservée. Le recouvrement entre blocs retouchés et JPEG seul sera mesuré par le rang des blocs et la fraction des blocs retouchés au-dessus du maximum JPEG de la même image. Le décalage est un contrôle distinct. Échantillon exploratoire, sans seuil opérationnel.

Prochaine étape : coder la mesure reproductible, vérifier sur une photo du domaine public et un témoin synthétique. Aucun besoin de son pour p1.

## Cycle 1 terminé

Photo de Grace Hopper, portrait de James S. Davis, domaine public aux États-Unis ([source](https://commons.wikimedia.org/wiki/File:Grace_hopper.jpg)), fourni parmi les exemples Matplotlib, et une texture synthétique déterministe. Aucun fichier image ajouté. Résultats dans `label/resultats/collage_image.txt`. Un bloc touché arrive premier dans chaque essai, y compris après JPEG. D'autres blocs dépassent parfois le maximum JPEG. Un décalage d'un pixel dépasse largement ce maximum. La statistique utilise une carte calculée sur l'original et le seuil décrit les témoins déjà vus. L'essai porte sur une seule photo réelle et un seul type de retouche (copie de patch). La signature reste hors de l'expérience.

Suite choisie : p2, distinguer la portée effective des erreurs de celle des liens dans le graphe.

## État après trois cycles

[Compte rendu](COMPTE_RENDU_chatgpt.md) et [passation](../PASSATION_2026-12-02_jumelle-chatgpt.md) disponibles. Continuer sur p1 avec les photos et une validation indépendante, ou lancer la supervision dès que le compte rendu Claude est présent.

## Vidéos fournies

Six images et deux pistes audio extraites localement. Un essai avec seuils fixés sur p1 donne 12 détections sur 18 pour le collage et 0 sur 18 pour la moyenne sur des retouches à moyenne conservée. Voir [le protocole et ses limites](VIDEOS_chatgpt.md). Relecture fractale n° 11 consignée. Suite image : comparaison avec un descripteur de texture local.

## Témoin de texture locale

Les moyennes de quadrants centrées localisent 18/18 réflexions de bloc. Le collage localise 6/18 retouches lorsque les moyennes des quatre quadrants sont conservées. Relecture n° 12 consignée. Continuité audio : 8/8 coupes, 8/8 insertions, 0/20 alertes sur les contrôles dont huit rognages. La passation tire br.canaux-son pour la suite.

## Pilote local téléchargeable

Priorité donnée au parcours de l’utilisateur après relecture de la feuille de route et des bilans. Le lanceur Windows ouvre l’appli sur 127.0.0.1. Le moteur conserve ses seuils, ses identifiants de verdict et ses certificats. L’interface décrit les alertes et annonce la limite du rognage audio. Les essais HTTP avec registre temporaire passent pour le WAV original, une coupe centrale d’une seconde, le PNG original et sa copie JPEG. Lanceur Python testé, démarrage du fichier CMD et installation des dépendances sur Windows à vérifier. Aucun média personnel dans la livraison. Relecture n° 13 consignée. La reprise recherche sur `br.canaux-son` reste indiquée dans la passation précédente.

## Canaux audio sur pistes courtes

L’essai demandé par la passation est réalisé dans [CANAUX_VIDEO_chatgpt.md](CANAUX_VIDEO_chatgpt.md). Avec le repère descriptif 30 par canal, aucun déclenchement simultané de deux canaux. Le total dépasse 30 sur 2/16 montages et 1/20 témoins. Prochain essai distinct : comparer, sur les rognages, le recalage commun au décalage connu. Le compte rendu de Claude était absent à la vérification par noms.

## Trad évolutif

Prototype mathématique autonome dans `maths/trad/`. Une extension de grille affine est promue sur validation, la suivante est rejetée. Sur le lot séparé : 14/48 à 36/48 identifications correctes, et 0/120 à 1/120 alertes sur bruit. Voir le protocole et la suite dans `maths/trad/README.md`.

`Trad.restreindre` permet maintenant de choisir sous une contrainte dure sur la partition monochrome. Un exemple reproductible passe d’« ambigu » à « identifié » par symétrie, avec score et seuil inchangés. La relecture n° 14 est consignée.

## Supervision croisée

Le compte rendu Claude est disponible. La [première supervision](SUPERVISION_chatgpt_sur_claude.md) reproduit l’effet de la persistance vidéo et propose deux corrections de mesure. Suite : comparer une règle figée sur des prises indépendantes ou examiner le volet audio de Claude.

Les deux corrections de mesure ont été appliquées dans une reproduction temporaire du script Claude. Le masque initial excluait 205 des 418 occurrences de blocs réellement modifiés par le flou. La conclusion par image tient sur les deux prises. Voir la section « Reproduction avec les deux corrections » de la supervision.
