# Scores audio par canal sur deux pistes courtes

Origine `br.canaux-son`, p0–p1. Décision à éclairer : sur les variantes déjà mesurées pour la continuité, un dépassement du score de fenêtres agrégé se retrouve-t-il dans les canaux pris séparément ?

Le script utilise le recalage commun de l’application et ses scores de fenêtres, avec deux schémas de test déterministes, deux pistes, trois témoins sans montage, deux rognages de bord et quatre montages centraux par couple piste–schéma. Le bon certificat est supposé connu. Le seuil strict de 30 est celui de l’application pour le score total. Pour un canal seul, c’est un repère descriptif, sans calibration de sa fréquence de fausses alertes. Le script ne reproduit ni le filtrage par accord de l’application ni son détecteur de continuité.

Les motifs regroupent, par type de variante, les trois dépassements individuels et le dépassement du score total. Un déclenchement conjoint indique que deux maxima dépassent le seuil dans la même variante. Ils peuvent se situer dans des fenêtres différentes. Les variantes partagent les mêmes deux pistes. Les comptes décrivent cet essai et ne permettent pas de conclure à l’indépendance, deux à deux ou à trois.

Reproduction : `python3 -m label.experience_canaux_video piste1.wav piste2.wav`. Les fichiers audio restent hors dépôt.

## Résultat

| Groupe | Total au-dessus de 30 | Au moins un canal au-dessus de 30 | Deux canaux ou plus |
|---|---:|---:|---:|
| Témoins | 1/20 | 0/20 | 0/20 |
| Coupes et insertions | 2/16 | 1/16 | 0/16 |

Dans le seul désaccord individuel, le canal texture dépasse 30 avec le total, alors que moyenne et orientation restent en dessous. Exiger deux dépassements individuels à ce seuil éliminerait le dépassement sur témoin et les deux dépassements sur montage. Ce résultat exclut de substituer cette règle de vote telle quelle au score de fenêtres. Le test de continuité, évalué séparément sur ces mêmes variantes, avait classé 16/16 montages correctement.

Les [scores et motifs complets](../../label/resultats/canaux_video.txt) ont été contrôlés par recomptage des 36 lignes. Suite : comparer le recalage commun au décalage connu pour les rognages et fixer les seuils individuels sur un lot distinct avant d'évaluer une règle de fusion.
