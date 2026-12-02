# Essai sur deux vidéos fournies par l’auteur

Origine `br.code-fractal-signe`, p1. Sources conservées hors dépôt. Deux vidéos 1280×720, échantillonnées à 2, 4 et 6 secondes chacune. Les six images proviennent de deux prises et ne sont pas indépendantes.

## Image

Le témoin compare la hausse de RMSE du collage à la variation absolue de la moyenne par bloc. Seuils fixés sur les deux images de l’expérience précédente, avec JPEG 90, 75 et 50. Pour chaque nouvelle image, on reflète horizontalement un bloc 8×8 à position identique, ce qui conserve exactement sa moyenne avant JPEG. Chaque image est recadrée et convertie en 96×96 niveaux de gris comme précédemment.

| Mesure | Moyenne | Collage |
|---|---:|---:|
| Alertes sous JPEG seul, occurrences par bloc | 2/2592 | 0/2592 |
| Bloc retouché signalé, toutes qualités confondues | 0/18 | 12/18 |
| Alertes hors bloc après retouche | 2 | 18 |

Les 18 alertes hors bloc du collage se concentrent sur une image. Quatre images sur six donnent une localisation correcte du bloc aux trois qualités, deux donnent trois échecs chacune. L’essai précédent donnait l’avantage à la moyenne sur des copies de patch. Ici, la perturbation laisse précisément la statistique de moyenne inchangée avant JPEG. Une comparaison avec des descripteurs de texture locaux, à taille de référence comparable, reste nécessaire pour estimer l’apport propre des liens.

Reproduction : extraire les images en PNG aux trois temps indiqués avec FFmpeg, puis exécuter `python3 -m label.experience_collage_video` avec les six chemins. Seuls les comptes et scores figurent dans `label/resultats/collage_video.txt`.

## Audio

Deux pistes extraites localement en WAV PCM, stéréo à 48 kHz. Durées de 9,05 s et 11,69 s. Le filtre FFmpeg `volumedetect` mesure des niveaux moyens de −43,9 et −39,5 dBFS, avec des crêtes de −21,5 et 0,0 dBFS à la précision affichée. Elles conviennent à un essai court et de faible niveau. La présence d’une crête à 0,0 dBFS ne suffit pas à diagnostiquer un écrêtage. Aucun score de montage audio mesuré dans ce cycle.
