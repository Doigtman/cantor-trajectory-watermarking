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

## Comparaison avec un témoin de texture locale

Le témoin conserve les quatre moyennes de quadrants centrées par la moyenne du bloc. Le score est la RMSE entre le vecteur original et le vecteur courant. Son seuil est fixé par les deux images de calibration de p1, avec les mêmes trois qualités JPEG.

| Retouche | Méthode | Bloc touché signalé | Alertes hors bloc |
|---|---|---:|---:|
| Réflexion du bloc entier | Texture locale | 18/18 | 0 |
| Réflexion du bloc entier | Collage | 12/18 | 18 |
| Réflexion séparée dans chaque moitié, conservant les moyennes des quadrants | Texture locale | 0/18 | 0 |
| Réflexion séparée dans chaque moitié, conservant les moyennes des quadrants | Collage | 6/18 | 9 |

Sous JPEG seul, zéro alerte pour ces deux scores sur les 2 592 occurrences de blocs. Les retouches qui conservent les moyennes des quadrants sont aussi de moindre amplitude dans la plupart des images. Leur comparaison ne permet donc pas d’isoler l’effet de cette conservation sur le collage. Les tailles des références diffèrent, et le témoin a été proposé après le premier essai sur ces six images. Le résultat motive une comparaison avec des descripteurs locaux à fréquence plus fine et taille de référence comparable, sur des images indépendantes.

Sorties `label/resultats/collage_video_texture.txt` et `label/resultats/collage_video_quadrants.txt`. La seconde utilise `--conserver-quadrants`.

## Continuité sur les pistes audio courtes

L’expérience `label/experience_audio_video.py` reprend le détecteur de continuité du dépôt et ses seuils inchangés. Chaque piste est comparée à sa propre empreinte, sous deux schémas de test déterministes de profondeur 4 à trois canaux. Les variantes sont l’original, un gain de −6 dB, le rééchantillonnage à 16 kHz, des coupes centrales et des insertions centrales de 0,5 s ou 1,5 s. Les insertions proviennent de l’autre piste. Le contrôle complémentaire retire 0,3 s au début ou à la fin.

- Coupes correctement classées : 8/8.
- Insertions correctement classées : 8/8.
- Alertes sur l’original, le gain et le rééchantillonnage : 0/12.
- Alertes de continuité sur les rognages : 0/8.

Ces résultats concernent le détecteur de continuité avec bonne référence connue. Le détecteur par fenêtres et le verdict combiné de l’application peuvent se comporter autrement, notamment sous rognage, comme le montrent les essais antérieurs. Les variantes proviennent de deux pistes. Ces décomptes ne permettent pas d’estimer une fréquence de fausses alertes en usage réel.

Reproduction : `python3 -m label.experience_audio_video piste1.wav piste2.wav`, puis la même commande avec `--rognage`. Résultats dans `label/resultats/audio_video.txt` et `label/resultats/rognage_audio_video.txt`.
