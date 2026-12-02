# Feuille de route de reprise — 23 novembre 2026

## Mission de l'instance successeur
Lire le README scientifique, le prototype `fractal_wm.py`, puis cette feuille de route. Vérifier l'état réel du dépôt avant de modifier le code. Ne jamais confondre hypothèse, prototype et preuve. Conserver les versions et les expériences négatives.

## Branches
A. Détecteur mathématique abstrait : partitions de Cantor, identifiabilité, distances, résolution et contre-exemples.
B. Granularité et compression : troncature, perturbations, indistinguabilité à résolution fixée.
C. Insertion : axes temps, fréquence, produits 2D, futurs supports image et vidéo ; qualité perceptuelle.
D. Détection technique : extraction, synchronisation, contrôle des faux positifs et faux négatifs.
E. Paramètres : clés, cartes réinjectées, registre externe, adresses fractales, pseudo-watermarking.
F. Hyperprompt : arbre de prompts, `dep(s)`, arbre des résultats, auto-enrichissement proposé, supervision et versionnement.
G. Graph-friendly : graphes de concepts, nœuds eux-mêmes graphes, ordre partiel de précision, flèches de particularisation/généralisation, auto-référence ; décidabilité non établie.
H. Veille et prospection : exploration aléatoire des sources, technologies nouvelles, applications et collaborations potentielles.
I. Compression et authentification conjointes : hypothèses falsifiables et essais comparatifs de conception codec/signature.

## Contrat d'un nœud
Identifiant ; parents ; dépendances ; objectif ; entrées ; sorties ; hypothèses ; degré de formalisation ; sources ; tests ; statut ; risques ; prochaine action. Statuts : idée, spécifié, implémenté, testé, répliqué, rejeté, bloqué.

## Première session
1. Inventorier fichiers, licences, dépendances et figures réellement présentes.
2. Exécuter des tests de non-régression sur le prototype v0.2 (trois axes × trois fractales).
3. Calibrer les scores contre de mauvaises clés et mesurer qualité perceptuelle, robustesse et attaques.
4. Créer trois premiers nœuds du graphe avec provenance et statut.
5. Proposer une expérience contrôlée sur la convergence compression/authentification.
6. Documenter les résultats, y compris négatifs, dans `experiences/`.

## Revue de couverture
Effectuer deux séries de vingt vérifications aléatoires de passages de 30–40 lignes des sources et de la conversation **effectivement accessibles** ; noter les plages, manques, corrections et limites de la méthode. Une vérification thématique n'est pas une validation sémantique complète. Ne jamais inventer une transcription manquante.

## Publication et reprise
Les autres articles et les conversations sont conservés dans leurs espaces dédiés. Les documents historiques originaux restent inchangés et datés ; les synthèses sont des fichiers séparés. Une autre instance doit pouvoir commencer par une tâche mesurable et produire : faits, hypothèses, modifications, tests, objections, décisions et prochaines actions.

## Organisation du travail (ajout du 1er décembre 2026)
**Conventions provisoires.** `{…}` : action à faire, ou au moins à noter. `[…]` : remarque plutôt méta. Elles ne remplacent pas une confirmation nécessaire.

**Graphes et versions.** Pour relier un graphe à sa copie, on peut changer l'adresse du sommet de référence de la copie, puis relier seulement les deux sommets de référence. L'historique Git est déjà un graphe : pour citer une version d'un sommet, utiliser `commit:chemin#identifiant`. Un lien entre commits dit « vient après », pas « raffine » ou « contredit » : ces relations restent à écrire. Détails : [note du 1er décembre](brouillons/notes/2026-12-01-architecture-hyperprompt.md).

**Lecture aléatoire (module à faire).** Relire régulièrement un ou deux passages choisis au hasard, signaler les oublis ou les contradictions, et garder une trace des passages lus. Proposer les corrections sans les appliquer hors de la demande en cours.

**Espace de dialogue entre agents (idée).** Prévoir un espace commun où les agents laissent des propositions. Les actions importantes demandent la confirmation de l'auteur.

**Compte rendu à venir.** Comparer `hypergraph/graph.json` (branches non fusionnées) et `label/hyperprompt/graphe.json` avant de créer un troisième graphe. Puis décider quoi garder, restructurer ou recommencer, en conservant l'historique Git.

## Sommes directes : définition de travail
Ajouté le 1er décembre 2026. **Statut : en cours de définition.** Sources : `README.md`, partie I, § 3 ; `HYPERPROMPT.md`, § 4. Cette notion organise le projet : toute nouvelle branche doit dire avec quoi elle se compose, et par quelle interface.

**Notation de l'auteur.** `P = P_1 + P_2` : deux programmes conçus et améliorés séparément, assemblables à tout moment sans trop de coût, avec si besoin un passeur (traducteur) entre eux. `+` sans indice : somme directe visée. `+_X` : lien particulier de type X, pas forcément une somme directe. L'indice pourra plus tard porter son propre degré de définition. Exemples :
- `P = trad + P_1`, avec `P_1 = tatoueur + détection physique + cryptage` (découpage approximatif) ;
- `projet = P + M`, avec `M = H +_M L` (H : hyperprompt ; L : langage graph-friendly).

**Critères proposés, à tester pour chaque somme**
1. Chaque facteur a des entrées et sorties fixées et versionnées, et peut être testé seul.
2. Remplacer un facteur par un autre de même interface ne demande pas de modifier les autres ; seul le passeur peut changer.
3. Associativité : `(P_1 + P_2) + P_3` et `P_1 + (P_2 + P_3)` donnent les mêmes résultats, au moins à une équivalence précisée près. Cela demande des passeurs compatibles ; ce n'est pas automatique.

**Somme directe ou partie commune.** Deux modules qui partagent une définition (par exemple l'adressage de Cantor) ne sont pas disjoints. Piste à formaliser : une somme amalgamée au-dessus de cette partie commune. Ce n'est pour l'instant qu'une analogie.

**Attention : une somme de programmes n'est pas une somme de garanties.** Même si chaque module marche seul, il faut mesurer **l'ensemble** pour trois choses : fausses alarmes, gêne perceptible et sécurité. L'assemblage peut donc demander une calibration finale, sans refaire les modules.

**{Crucial} Rendre dépendant sans perdre la résilience.** Une somme directe donne la **possibilité** de l'indépendance ; elle ne l'impose pas. Il faut aussi étudier comment rendre volontairement les parties dépendantes, par exemple pour rendre le système plus opaque à un faussaire, tout en gardant un système résilient. Le langage graph-friendly devra pouvoir décrire ce choix. Pistes à tester :
- garder des modules **indépendants à développer**, mais relier leurs **clés et paramètres** quand ils fonctionnent ensemble ;
- distinguer une dépendance à une valeur **sûre** (clé, certificat) d'une dépendance à une valeur **lue dans un signal abîmé** : dans le second cas, une erreur peut se propager, donc prévoir une correction d'erreurs ou une solution de secours ;
- typer chaque dépendance dans le graphe : ce qu'elle relie, pourquoi, ce qui se passe si elle casse et comment la retirer ;
- mesurer séparément le gain de sécurité et la perte de résilience.

La sécurité doit venir de clés secrètes, pas du secret de la méthode. Source : demande D1 (voir « Demandes à suivre »).

**Vocabulaire.** « Partition monochrome » peut désigner l'ouvert retiré ou le fermé conservé. En cas d'ambiguïté, écrire « partition ouverte » ou « partition fermée » ; inutile de recalibrer. Le code prend la partition ouverte `U` en entrée. Le sommet `terme.partition-monochrome` du graphe reste à mettre à jour.

## Cible : ce qu'on accepte, ce qu'on signale
- **Transformation légitime et quasi imperceptible** (compression, tatouage) : à accepter. À l'extrême limite, un léger changement global de couleur ou un petit nombre de facteurs simples et identifiables.
- **Falsification** (coupe, insertion, visage ou mot remplacé) : à signaler, **même si elle change beaucoup l'original**. Elle peut passer inaperçue pour quelqu'un qui n'a pas l'original.
- **Signal dégradé de façon nettement perceptible** : hors cible. Réponse visée : « impossible de conclure », ni « authentique » ni « falsifié ». L'appli n'a pas encore ce verdict. **Secondaire pour l'instant :** prévoir seulement sa place dans le format des résultats, pour pouvoir l'ajouter sans refonte {attention à la résilience}.

« Imperceptible » ne veut pas dire « petit numériquement » : un léger rognage peut changer beaucoup de valeurs. Les résultats hors cible déjà obtenus (téléphone 8 kHz, par exemple) sont un bonus, pas une obligation.

## Branches indépendantes, avec vues entre elles
Ajouté le 1er décembre 2026. **Règle :** une **dépendance** est nécessaire pour avancer. Une **vue** permet de lire les interfaces et résultats d'une autre branche, sans être bloqué si elle n'est pas prête. Les vues vont dans les deux sens. Les solutions ne sont ni exhaustives ni exclusives. Avant d'ouvrir une branche, compléter son « contrat d'un nœud ».

| Branche | Rôle | Dépend de | Vues principales | Statut |
|---|---|---|---|---|
| `br.trad` | fractal tronqué et perturbé → partitions candidates | définitions de Cantor | sous-signaux, vidéo, sécurité | idée ; essai partiel à clé inconnue dans `fractal_wm.py` |
| `br.sous-signaux` | trouver, choisir et relier les places | au moins un type de signal | trad, vidéo, optimisation | trois axes dans `fractal_wm.py`, trois mesures dans `label/` ; liens entre axes à faire |
| `br.video` | image × temps, son et relations entre eux | lecture de la vidéo et du son | toutes | idée |
| `br.meta-fichier` | type 1 : métadonnées réellement dans le fichier | un format de fichier | écosystème, métadonnées par adresses, confiance | idée |
| `br.meta-adresses` | type 2 : hors du signal, retrouvées par adresses fractales | registre et repérage des structures | sous-signaux, trad, confiance | en partie réalisé dans `label/` |
| `br.hybride` | combiner métadonnées et tatouage final | au moins deux procédés utilisables | toutes | idée |
| `br.optimisation` | choisir les places et les liens selon des mesures | journal de mesures | toutes | idée ; semi-prioritaire |
| `br.lecture` | relire au hasard et repérer oublis et incohérences | documents ou graphe | toutes | méthode décrite dans « Revue de couverture » ; module à faire |
| `br.dialogue` | faire communiquer les différents agents | un format de message | lecture, optimisation, hyperprompt | idée |
| `br.confiance` | limiter ou évaluer la confiance nécessaire | un certificat | métadonnées, vidéo | idée (voir l'objectif ci-dessous) |

### `br.trad` : reconstituteur de partitions
C'est le détecteur abstrait du `README.md`, partie I, § 4.1 (`mod.reconstituteur` dans le graphe).
**Définition de l'auteur.** `trad` est un objet purement mathématique, indépendant des techniques de tatouage. Il reçoit un fractal de Cantor tronqué et perturbé, et donne la partition monochrome la plus probable. On peut limiter les choix : partitions centrées, symétriques, nombre borné de composantes connexes, etc. Les perturbations sont d'abord indétectables ou dues à la compression ; plus tard, des transformations globales simples, comme un éclaircissement.
- **Entrée :** fractal observé, profondeur si elle est connue, familles autorisées et modèle de perturbation (nécessaire pour définir « la plus probable »). En option : zones peu fiables ou absentes, et résolution.
- **Sortie :** la partition la plus probable. En option : autres candidats, score, et « rien trouvé » ou « ambigu ».
- **Passeurs :** un par procédé, pour transformer le signal en fractal observé. Le cœur de `trad` ne dépend ni de l'image, ni du son, ni de la vidéo.

**Utile aujourd'hui ?** `trad` est un **bon candidat** pour être un facteur direct : on peut le développer sur des fractals synthétiques sans modifier `label/`. Mais il n'aide pas le verdict actuel. `label/` **ne tatoue pas** : c'est un début de métadonnées invisibles (type 2), distinct de `fractal_wm.py`, qui tatoue et détecte. Dans `label/`, aucun fractal n'est inscrit dans le signal : la clé maîtresse donne déjà la partition, et l'appli compare des mesures du signal. De même, `verify()` dans `fractal_wm.py` connaît la clé. `trad` deviendra utile si une partition **porte une information** (identifiant, carte réinjectée) ou si la partition lue sur un axe règle la lecture d'un autre.

**À ne pas confondre :**
- **`trad`** retrouve une partition.
- **Le repérage d'adresses** retrouve dans la copie les structures liées au certificat. Le recalage et le test de continuité en font déjà une partie. Les métadonnées de type 2 ont d'abord besoin de ce repérage ; elles n'ont besoin de `trad` que si un fractal est réellement observé ou calculé à partir du contenu.

**Fractal et partition : lever l'ambiguïté.** Une partition donne un seul fractal. Dans l'autre sens, tout dépend de ce qu'on appelle « fractal pur » :
- **Seulement l'ensemble limite :** plusieurs partitions sont possibles. Ces quatre-là donnent toutes l'ensemble triadique de Cantor : `(1/3,2/3)` ; `(1/9,2/9) ∪ (1/3,2/3)` ; `(1/3,2/3) ∪ (7/9,8/9)` ; `(1/9,2/9) ∪ (1/3,2/3) ∪ (7/9,8/9)`. Raison : regrouper deux étapes, même dans certains morceaux seulement, ne change pas la limite. La deuxième et la troisième ont toutes deux deux trous : fixer le nombre de composantes ne suffit donc pas toujours. Un calcul en fractions exactes donne les mêmes 511 trous de longueur au moins `1/3^9`.
- **L'ensemble avec ses étapes de construction :** la première étape donne directement la partition.
- **Un fractal tronqué exact, de profondeur connue :** hors cas limites (trous qui se touchent ou vont jusqu'au bord), le nombre de morceaux donne b, puis leur regroupement donne la partition. Calcul exact réussi sur ces quatre partitions, aux profondeurs 1 à 4. Sans la profondeur, l'ambiguïté revient : la première à la profondeur 4 et la dernière à la profondeur 2 ont exactement le même dessin.
- **Une famille assez restreinte :** avec un seul trou qui ne touche pas les bords, ce trou est le plus grand de l'ensemble limite, donc la partition est unique. C'est le cas des fractals centrés.

**À confirmer avec l'auteur :** inclure les étapes ou la profondeur dans la définition d'un fractal pur ; sinon, limiter la famille ou accepter une classe de partitions équivalentes. Ces résultats concernent des fractals sans perturbation. La limite de résolution (§ 4.2) reste à prendre en compte.

**`trad` et les faussaires.** Un faussaire peut développer son propre `trad` : il faut donc supposer qu'il en a un, et cela ne justifie pas d'écarter le module. La fragilité vient plutôt d'une **composition trop transparente**, si elle lui permet d'extraire sans clé un fractal exploitable. Piste : rendre l'extraction et les liens entre modules dépendants de clés secrètes (voir « Rendre dépendant sans perdre la résilience »). Tester aussi notre `trad` comme une attaque permet de mesurer cette transparence. Un premier exemple existe : `blind_attack_freq` cherche sans clé les paramètres `(r, phase)` d'un fractal centré. Avec `delta = 0,10`, il retrouve l'un des fractals inscrits dans 53 % des blocs quand il y en a trois, contre 6 % quand il y en a un (`README.md`, partie II, § 8.2 ; signal synthétique, un seul essai).

**Première expérience :** sur des fractals synthétiques (familles centrée et entière), mesurer selon la profondeur, le bruit et les zones perdues : la bonne classe en 1re place ou dans les 3 premières, les ambiguïtés et les fausses réponses sur du bruit. Comparer à une simple corrélation avec tous les candidats.

### `br.sous-signaux` : place et corrélations
**Idée.** Un manque de profondeur peut venir d'un sous-signal trop simple. Il faut alors en chercher d'autres, plus riches ou mieux choisis, avant de conclure que la place manque (voir `README.md`, partie I, § 2).

**Pistes**
- Courbe de la TFD à un instant donné : fractal 1D sur les fréquences, éventuellement après une torsion. L'axe `freq` de `fractal_wm.py` en est déjà un cas simple.
- Sélection fractale des instants, reliée au fractal 1D des fréquences ou au fractal 2D temps-fréquence. Les axes `time` et `image` existent déjà, mais l'information lue sur l'un ne règle pas encore la lecture des autres (partie II, § 6).
- Autres représentations : DCT, ondelettes, mouvement, contours, relations entre zones.
- Paramètres continus, discontinus ou les deux, avec ou sans lien entre les axes.

**Limites à garder en tête**
- Chaque sous-signal garde une profondeur limitée : avec N échantillons et b morceaux conservés par étape, il ne peut pas y avoir plus de N intervalles distincts, soit environ `log_b(N)` niveaux au maximum. La limite est souvent plus basse si les morceaux sont inégaux. Combiner des sous-signaux ajoute des places, mais n'annule pas cette limite.
- **Cette limite concerne un axe, pas le produit de plusieurs axes.** Exemple : 10 s de vidéo en 1920 × 1080 à 30 images par seconde contiennent 622 080 000 positions (x, y, t). En base 3, on a `log_3` ≈ 6,9, 6,4 et 5,2 selon l'axe, et 18,4 si tout est mis bout à bout. Ce sont des plafonds théoriques, pas la profondeur qui résiste à la compression.
- **Entre les axes séparés et la mise bout à bout :** entrelacer les chiffres des adresses des axes (ordre de Morton, déjà connu). Chaque début d'adresse désigne alors un bloc d'espace-temps, ce qui garde mieux les voisinages qu'une simple mise bout à bout. À tester avec des découpages de Cantor.
- **Changer de représentation ne crée pas d'information :** la TFD décrit les mêmes données autrement. Elle peut révéler de meilleures places, mais deux représentations du même passage ne sont pas indépendantes.
- Des places séparées dans une représentation peuvent se chevaucher dans le signal final. Il faut mesurer la gêne **après assemblage**.
- **Résultat négatif à garder :** la v0.2 (neuf fractals) n'est pas plus détectable que la v0.1 (un fractal) ; les modifications s'ajoutent (z = 4,2 à 19,6 dB, contre 4,6 à 26,1 dB).

**Première expérience :** construire un tableau des places avec, pour chaque paire, leur chevauchement et leur résistance commune à la compression. En cas de tatouage, mesurer aussi la gêne totale.

### `br.video` : prochain grand support
{On se centre sur un **prototype vidéo qui cherche à optimiser l'ensemble**, car la place est essentielle.} Il commencera après le compte rendu et la décision de restructuration. « Optimiser » se fera par versions mesurées, en gardant la possibilité d'ajouter des axes.

**Pari de l'auteur :** avec des choix adaptés, la profondeur ne sera pas un problème en vidéo. À mesurer **après compression**. Pistes de produit à fouiller :
- choisir un sous-ensemble fractal du temps puis, à chaque instant choisi, un sous-ensemble fractal de l'image et un autre du son ;
- garder des clés et systèmes fixes, ou les faire varier de façon continue, discontinue ou les deux (voir le piège de la continuité) ;
- faire dépendre les clés et partitions les unes des autres ;
- par TFD, représenter chaque son comme une somme de fréquences et traiter le résultat comme un film ; prendre une ou plusieurs lignes par image de ce film pour former une nouvelle image, puis lui appliquer la méthode image.

Une vidéo offre beaucoup plus de données brutes et de relations. La compression en supprime une grande part, donc la place réellement utile reste à mesurer.

**De l'union au produit.** Notons X et Y l'image, T le temps et F les fréquences du son.
- Les **données physiques** restent séparées : image `X × Y × T` et son `F × T`.
- Les **relations image-son au même instant** peuvent être décrites par `X × Y × F × T`. C'est un produit relié par le temps commun (produit fibré au-dessus de T).
- Cela augmente fortement le nombre de **sélections et relations possibles**, mais ne crée pas autant de nouvelles places physiques ni d'informations indépendantes. Une relation compte seulement si elle résiste aux transformations légitimes **et** change en cas de falsification.

**Deux usages à étudier, « somme » et « produit » (noms de travail).**
- **Certificat séparé (« somme ») :** résultats distincts pour l'image et pour le son. L'un peut être changé, légitimement ou non, sans empêcher de vérifier l'autre.
- **Certificat strict (« produit ») :** l'image **et** le son doivent être authentiques ; le certificat est refusé si l'un des deux est altéré. Il peut aussi vérifier leur lien et exploiter les combinaisons ci-dessus.

Les résultats séparés permettent déjà de faire un « image ET son », mais le lien doit être mesuré à part. Les fausses alarmes peuvent s'additionner : si l'image et le son en donnent chacun 1 %, un « ET » simple peut aller jusqu'à 2 %. Il faut donc calibrer l'ensemble. La synchronisation image-son est un premier lien simple à tester.

**Première étape (sans tatouage) :** lire séparément l'image et le son, puis ajouter un seul lien temporel. Tester : recompression, rognage, changement d'images par seconde, léger décalage du son ; images coupées, insérées ou dans un autre ordre, visage remplacé, son d'une autre vidéo. Utiliser plusieurs clés et séparer les vidéos de réglage et de test. Comparer à « image + son » sans lien : **le lien n'est gardé que s'il apporte un gain mesuré.**

### `br.meta-fichier` : métadonnées visibles (type 1)
Métadonnées présentes dans le fichier, qui peuvent être supprimées lors d'un partage ou d'une conversion. Leur absence ne doit donc jamais suffire à conclure à une falsification. À long terme : encourager l'écosystème à mieux les conserver, adapter leur nature et créer des modules dédiés. Comparer d'abord avec C2PA. Le `README.md` (partie I, § 6.2) parle de codecs qui laisseraient de la place à la structure fractale, mais pas de cette branche en tant que telle.

### `br.meta-adresses` : métadonnées invisibles (type 2)
C'est le mode du `README.md`, partie I, **§ 5.1** : les métadonnées sont hors du signal et retrouvées grâce aux adresses fractales. `label/` en réalise une partie (registre, adressage, empreinte, repérage), mais pas encore l'association de métadonnées libres aux adresses ni les pseudo-tatouages qui interagissent entre eux.

**Autant de couches de cryptage qu'on veut ?** On peut ajouter beaucoup de couches dans le registre **sans modifier le signal** ; le coût est surtout en stockage et en calcul. Mais :
- Une couche aide à **détecter** une falsification seulement si elle vérifie une propriété du signal que les autres ne vérifient pas déjà. Chiffrer plusieurs fois les mêmes mesures n'aide pas à voir une retouche qui ne les change pas. Le choix des sous-signaux reste donc important.
- Dans `label/`, toutes les partitions viennent de la même clé maîtresse. Si elle est volée, elles sont toutes connues. Plusieurs couches ne sont pas forcément plusieurs protections indépendantes.
- Chaque test ajouté peut augmenter les fausses alarmes. Il faut calibrer la décision finale.

**Première expérience :** associer une métadonnée à quelques adresses. Mesurer combien sont retrouvées après compression, et combien sont attribuées à tort à un autre signal.

### `br.hybride` : combiner les procédés
Combiner les types 1 et 2, puis ajouter si besoin un **tatouage final**. Le § 5 prévoit déjà des modes hybrides, et le § 5.1 des liens entre pseudo-tatouages et vrais tatouages ; le tatouage final après les métadonnées est précisé ici. Candidat : un identifiant court (≈ 64 bits) qui permet de retrouver le certificat (`mod.tatoueur`). Décider à l'avance quoi répondre quand un procédé manque ou en contredit un autre. Si le certificat contient le SHA-256 du fichier, le calculer **après** le tatouage et l'ajout des métadonnées. Si ce SHA-256 doit figurer dans le fichier lui-même, définir aussi quelle partie est exclue du calcul.

### `br.optimisation` : superviseur des places
Son rôle augmente par étapes, pour éviter une refonte coûteuse ou un superviseur trop lourd :
1. **Dès le début :** noter dans un format commun et versionné le coût, la gêne, la robustesse, les fausses alarmes et les liens de chaque place.
2. **Quand plusieurs sous-signaux ont été mesurés :** proposer des choix et les comparer à une méthode simple, sans rien changer tout seul.
3. **Si le gain est confirmé sur des données séparées :** choisir les places au moment de créer le certificat, avec un coût limité et un retour possible à la méthode simple.

**{Attention à la résilience}** (au sens d'« attentivité ») : c'est une responsabilité centrale de ce module. Il doit repérer les choix qui rendraient une évolution prévue coûteuse, comme un format sans place pour un nouveau verdict ou une dépendance sans solution de secours.

Les choix doivent être fixés dans une version ou enregistrés dans le certificat. Ils ne doivent pas être adaptés pendant la vérification pour obtenir le résultat voulu. Le superviseur reste lui-même remplaçable et en cours de définition.

### `br.lecture` : lecture aléatoire et cohérence
Parcourir au hasard l'hyperprompt, les prompts, les documents et le graphe. Repérer les questions oubliées, les contradictions et les statuts dépassés, puis **proposer** des corrections.
- Noter chaque lecture, même sans correction : date, version, passages lus, tirage aléatoire reproductible, constats et suites. Ces notes sont elles-mêmes des retouches de documentation ; les relire moins souvent évite que le module tourne en rond.
- Mélanger un tirage au hasard et une priorité aux passages peu lus ou aux questions ouvertes anciennes.
- Une lecture sans problème trouvé ne prouve pas que tout est cohérent. Ne jamais modifier les documents historiques.

- **Instruction générale pour Claude (hors du dépôt) :** lecture légère quand le travail s'y prête, sans modifier les documents hors du périmètre demandé. Une instruction équivalente pourra être proposée à ChatGPT et Copilot. Ce n'est pas encore le module décrit ici : il n'y a pas de tirage reproductible garanti.

**Premiers constats, issus d'une lecture ciblée (pas aléatoire) :**
- Les sommes directes étaient expliquées dans le `README.md` et `HYPERPROMPT.md`, et citées dans `label/README.md`, mais absentes de cette feuille de route. Le graphe contient des liens « indépendant », sans sommet dédié.
- `label/README.md` et le graphe appellent `verif` « détecteur abstrait ». Pourtant, il compare des mesures avec une partition connue et ne retrouve pas de partition : ce n'est pas le problème du § 4.1. Vocabulaire à corriger.
- Le § 5.1 (« aucune implémentation ») et le § 7 (« seule instance ») du `README.md` décrivent l'état à leur rédaction. Depuis, `label/` a réalisé une partie du § 5.1. Prévoir une note datée.

### `br.dialogue` : espace commun des agents
{Important} Créer un espace où Claude, ChatGPT, Copilot et d'autres agents peuvent échanger. Exemple : transmettre automatiquement une commande générale comme la lecture aléatoire, avec une demande de confirmation à l'auteur si nécessaire. Première version possible : des fichiers datés dans le dépôt, avec auteur, destinataire, version lue, demande, réponse et statut.
- Un message d'agent est une **proposition**, pas une autorisation. L'auteur confirme notamment les publications, suppressions, dépenses et changements de réglages.
- Ne jamais y mettre de secret ou d'information que l'auteur ne veut pas publier.
- L'envoi automatique entre services reste à étudier ; un dossier partagé ne suffit pas.

### Ordre proposé
1. **Compte rendu de tout l'existant**, y compris les branches GitHub non fusionnées, puis décision de l'auteur : garder, restructurer ou recommencer une partie. {Lui rappeler la possibilité de **tout recommencer** avec une structure très claire, en réutilisant au mieux les travaux précédents.} Garder tout l'historique Git.
2. **Prototype vidéo**, avec le journal de mesures de `br.optimisation`. Commencer par une version de référence sans tatouage.
3. Explorer les sous-signaux, les produits, les métadonnées de type 2 et le tatouage. Comparer chaque ajout à la version de référence.

**Recalibration du son :** quand l'auteur aura fourni ses enregistrements, sans les lui redemander d'ici là. La faire avant de se fier au verdict son, y compris dans la vidéo. `br.trad` (sur des fractals synthétiques) et `br.lecture` peuvent avancer en parallèle.

**Nouveauté :** ne rien présenter comme nouveau avant la recherche bibliographique. Pistes à vérifier : les conditions d'unicité ou les classes de partitions équivalentes pour `trad`, `trad` testé aussi comme attaque, les relations image-son adressées par des fractals secrets, et les preuves de tricherie adaptées à ces certificats.

## Graphes, copies et versions
**Copie par sommet de référence.** Nos objets sont au minimum des graphes avec un sommet de référence. Pour lier un graphe à sa copie, on peut garder les deux, donner une nouvelle adresse au sommet de référence de la copie, puis relier **seulement les deux sommets de référence** par une flèche ou une arête, typée si besoin (texte ou autre). C'est une alternative pratique à une méta-arête entre graphes, qui demande un niveau méta supplémentaire mais reste une piste théorique. Il faudra aussi noter le graphe où l'on se trouve et éviter les adresses ambiguës. Détails : [note du 1er décembre](brouillons/notes/2026-12-01-architecture-hyperprompt.md).

**Ce que Git fait déjà.** Un commit fixe l'état de tous les fichiers suivis et pointe vers son ou ses parents : l'historique Git est lui-même un graphe. En général, il n'est donc pas nécessaire de copier un graphe du dépôt juste pour garder une ancienne version. Pour citer un sommet : `commit:chemin#identifiant`. Limites :
- Git ne garde ni les changements hors commit, ni les fichiers ignorés, ni les conversations ou ressources externes, sauf si elles sont ajoutées au dépôt ;
- le lien entre commits dit « vient après », pas « raffine » ou « contredit » : ces relations doivent rester écrites dans le graphe ;
- pour utiliser deux versions en même temps dans un graphe, il faut toujours les nommer et les relier ;
- une branche peut être supprimée ou réécrite. Garder les versions importantes accessibles, par exemple avec une étiquette Git (`tag`), et les sauvegarder.

**À intégrer au compte rendu : branches GitHub non fusionnées.**
- `hyperprompt/vertex-graph-foundation-20261123` et `research/authenticity-product-20261123` : `hypergraph/` avec sommets autonomes, sommet de référence, copie de sous-graphes, changement de racine et audits aléatoires.
- `research/audio-v02-calibration-20261123` : tests et mesures de `fractal_wm.py`. Les deux autres branches contiennent aussi ce travail.
- Comparer `hypergraph/graph.json` et `label/hyperprompt/graphe.json`, deux graphes conçus séparément, avant d'en créer un troisième. **Fait le 2 décembre 2026** ; décision de l'auteur : garder `label/hyperprompt/graphe.json` seul (`audits/2026-12-02-comparaison-graphes.md`).

## Demandes à suivre
**Conventions provisoires de l'auteur.** `{…}` : action à faire, ou au moins à noter ici ou dans le fourre-tout. `[…]` : remarque plutôt méta. Les délimiteurs peuvent être combinés, puis précisés plus tard, par exemple avec un tiret bas. Ils indiquent un type provisoire ; ils ne remplacent pas une confirmation nécessaire.

**D1, source commune :** session Claude Code `bf810aa3`, message de l'auteur traité le 1er décembre 2026, qui commence par « je vais faire comme toi ». La conversation n'est pas dans le dépôt ; cette adresse permet de la retrouver sur le PC de l'auteur tant qu'elle y est conservée.

| Demande | Suite |
|---|---|
| Fourre-tout classable et extensible, avec liens possibles | `brouillons/` ; la capture vidéo reste à recevoir |
| Se rappeler qu'on peut tout recommencer avec une meilleure structure | Compte rendu, étape 1 |
| Rendre dépendant sans perdre la résilience | « Sommes directes » |
| Prototype vidéo qui optimise l'ensemble | `br.video`, après le compte rendu |
| Attention à la résilience | `br.optimisation` |
| Lecture aléatoire générale | Instruction pour Claude ; texte à proposer aux autres agents ; `br.lecture` |
| Espace de dialogue entre agents | `br.dialogue` |
| Peut-être un nouvel hyperprompt, davantage organisé en sommes directes et axé sur la vidéo (message de l'auteur du 1er décembre 2026, à la suite de D1) | À décider au compte rendu, puis `br.video` ; tenir compte des éléments que l'auteur doit encore envoyer |

## Objectif : vérifier sans devoir nous faire confiance
Ajouté le 1er décembre 2026. **Statut : idée ; rien n'est implémenté.** Prolonge l'action 6 de `PASSATION_2026-11-29.md`.

**But.** Chacun doit pouvoir vérifier un certificat, sa date et, si possible, le verdict sans devoir croire l'opérateur. Le chiffrement seul ne suffit pas : il protège la confidentialité, mais ne prouve pas l'honnêteté de l'opérateur.

**Aujourd'hui.** L'opérateur détient la clé de signature, le registre et la clé maîtresse. Il faut donc le croire sur l'origine des certificats, leurs dates et les verdicts. Il reçoit aussi les fichiers à analyser.

**Deux objectifs de confiance, qui peuvent coexister.** Préciser chaque fois ce qu'on veut prouver : origine, date, intégrité du journal ou calcul du verdict.
- **A. Vérifier sans faire confiance à une personne ou un organisme.** Chacun peut contrôler lui-même la propriété annoncée. Les preuves à divulgation nulle sont une piste, mais l'idéal serait de s'en passer. Il reste toujours des hypothèses techniques (cryptographie, logiciel, appareil) ; certaines preuves demandent aussi une préparation initiale de confiance.
- **B. Confiance relative et contrôlable.** On fait confiance à l'opérateur, mais certaines tricheries laissent une preuve.
  - **B1, idéal : preuve vérifiable par chacun, sans autre organisme.** Exemples : deux versions incompatibles du même journal, signées par l'opérateur ; un verdict signé que chacun peut recalculer et contredire une fois révélés la clé, l'empreinte et les données nécessaires, tous engagés au départ. Il faut aussi avoir la bonne clé publique de l'opérateur.
  - **B2 : preuve qui dépend de témoins.** Dire quels témoins sont nécessaires et combien doivent être honnêtes.

Distinguer **empêcher**, **détecter** et **prouver** une tricherie. Une preuve n'existe que si les bons éléments ont été signés et conservés : par exemple, un reçu avec un délai d'inscription au journal. Sans reçu, un refus de service ou une demande ignorée peut être impossible à prouver. Une signature frauduleuse ne dit pas non plus si l'opérateur a triché ou si sa clé a été volée. Ne pas avoir trouvé de preuve ne prouve pas l'honnêteté. Évaluer A, B1 et B2 pour chaque propriété, selon leur efficacité, leur coût et leurs hypothèses.

**Étapes proposées**
1. **Fiabilité d'abord :** recalibrer le son avec plusieurs clés et un jeu séparé. Une preuve de calcul ne corrige pas une fausse alarme.
2. **Origine et date :** signature sur l'appareil de l'utilisateur, avec un moyen de vérifier à qui appartient la clé ; journal public en ajout seul, surveillé par des témoins indépendants ; preuve de date externe (le certificat existait au plus tard à cette date).
3. **Verdict :** un découpage par certificat, engagé puis révélé en cas de litige, pour que chacun puisse refaire le calcul. À étudier : empêcher le créateur de choisir une clé qui l'arrange (par exemple avec un hasard public, imprévisible et connu seulement après l'engagement sur le fichier et le secret) ; perte de la clé ou refus de la révéler ; attaques ciblées après révélation ; recherche sans identifiant, plus difficile sans découpage commun.
4. **Confidentialité :** faire l'analyse sur l'appareil de l'utilisateur quand c'est possible.
5. **Plus tard :** comparer les preuves à divulgation nulle (coût ; il faut toujours quelqu'un pour fournir la preuve) et le calcul partagé entre plusieurs organismes (il faut toujours supposer que trop d'entre eux ne s'entendent pas pour tricher).

**Déjà possible en principe.** Le SHA-256 permet de vérifier sans clé secrète qu'un fichier est strictement identique à l'original. Si le créateur montre l'original, chacun peut vérifier que c'est le bon, puis le comparer à une copie.

**Limites.** Rien de cela ne prouve que le contenu est vrai, que le signataire en est l'auteur ou que le détecteur a raison. Avant d'annoncer qu'il n'y a « pas besoin de nous faire confiance », faire vérifier le système par un expert indépendant en cryptographie et préciser où il faut encore faire confiance à quelqu'un.

## Dernière passation
`PASSATION_2026-12-02.md` : à lire en premier. Règles de l'auteur, outils, mesures sur les vraies voix (coupes et insertions détectées ; fausses alertes sur les copies rognées, selon la clé), points à surveiller avant publication.

`bilans/2026-12-02.md` : reprise, règles de travail (`REGLES_DE_TRAVAIL.md`), outils du graphe et des relectures, cinq cycles sur le son et `br.trad`.

`PASSATION_2026-11-30.md` : coupes et insertions audio (test de continuité), et forte dépendance de l'ancien détecteur à la clé.

`PASSATION_2026-11-29.md` : prototype d'appli d'authenticité (image + son) dans `label/`, résultats mesurés, limites et prochaines actions.
