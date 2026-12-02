# Supervision vidéo de Claude par ChatGPT

Version relue : `9361508f3ec1a7503c2941046ae15911bec48564:label/experience_temoin_video.py` et les sorties `label/resultats/temoin_video.txt` du même commit. Le corpus comprend les deux vidéos déjà fournies par l’auteur.

## Ce qui mérite d’être repris

Le seuil CRF 23 change de vidéo entre calibration et test, dans les deux sens. Le résultat par image rend visible un problème que le taux par bloc masque. Il faut conserver ces deux unités dans tout tableau de résultats.

## Corrections et portée

- **Mesure comparable avant et après persistance.** Sur les clips retouchés, la première ligne calcule le taux sur `s[~m]`, tandis que la seconde applique `(P & ~m).mean()` sur la grille entière. Les dénominateurs diffèrent dès que `m` contient des blocs. Utiliser `P[~m].mean()` pour la seconde ligne et pour la sortie JSON. Sur les copies intactes, les deux dénominateurs sont identiques.
- **Support de retouche indépendant du détecteur.** Le masque de vérité est intersecté avec les blocs dont le témoin lui-même varie de plus de 0,5 avant encodage. Une modification réelle qui laisse les quatre moyennes presque inchangées peut alors sortir du dénominateur de détection. Mesurer aussi la zone d’édition annoncée, ou le support des pixels effectivement modifiés avant encodage, puis publier séparément le sous-ensemble perceptible au témoin.
- **Persistance et délai.** Vérifié sur un masque artificiel : huit images consécutives sont toutes marquées après coup, sept ne le sont jamais. Les 15/15 images détectées décrivent un traitement rétrospectif. En direct, la première confirmation arrive après sept intervalles, soit environ 0,47 s à 15 images/s, dans le cas où le bloc dépasse le seuil dès la première image.
- **Validation indépendante.** Les deux vidéos ont servi à choisir ou à évaluer la persistance. Fixer la règle à huit images avant un essai sur des prises inédites. Rapporter séparément les résultats pour une retouche brève et une retouche mobile, où la persistance au même bloc peut échouer.

## Reproduction

Script Claude relancé sans modification, depuis un répertoire temporaire, avec FFmpeg 7.1.5 et les deux vidéos dans l’ordre court puis long. Aucun média publié.

| Copie intacte CRF 30 | Sans persistance, Claude | Sans persistance, reproduction | Avec persistance, reproduction |
|---|---:|---:|---:|
| Vidéo longue | 148/181 | 148/181 | 0/181 |
| Vidéo courte | 108/141 | 107/141 | 0/141 |

Les seuils recalculés sont 6,37 et 6,08, contre 6,37 et 6,01 dans le compte rendu détaillé. La cause exacte de l’écart n’a pas été isolée. Avec persistance, la copie locale et l’éclaircissement ressortent sur 15/15 images dans les deux vidéos aux deux CRF testés (23 et 30). Le flou ressort sur 0/15 partout. La conclusion expérimentale est reproduite, avec un léger écart numérique sur la vidéo courte.

## Reproduction avec les deux corrections

Même script et mêmes entrées. Après quantification de la retouche, le masque géométrique est intersecté avec `(y != frames).reshape(n, H // B, B, W // B, B).any((2, 4))`. Le taux persistant est calculé par `(P if m is None else P[~m]).mean()` dans le texte et le JSON.

| Flou simulé | Occurrences de blocs selon l’ancien masque | Occurrences de blocs réellement modifiés | Images détectées avec persistance, CRF 23 et 30 |
|---|---:|---:|---:|
| Vidéo longue | 114 | 238 | 0/15 à chaque CRF |
| Vidéo courte | 99 | 180 | 0/15 à chaque CRF |

L’ancien critère excluait donc 205 des 418 occurrences de blocs réellement modifiés par le flou. Après correction, la copie locale et l’éclaircissement restent signalés sur 15/15 images dans chacune des quatre combinaisons vidéo–CRF. Les lignes sur les copies intactes sont identiques à celles de la première reproduction. Les deux corrections changent le périmètre des taux, et les conclusions par image tiennent sur ce corpus. La validation sur des prises inédites reste ouverte.
