# Mettre l'appli pilote en ligne (Fly.io)

But : une adresse du type `https://cantor-label-pilote.fly.dev`, ouverte en permanence, protégée par un
code d'accès, utilisable depuis un téléphone. Fly.io construit l'appli à partir de ce dossier :
pas besoin de git, de GitHub ni de Docker sur l'ordinateur.

## Ce que fait la personne (une fois, ~20 min)

1. Installer l'outil Fly (dans PowerShell) :
   ```powershell
   iwr https://fly.io/install.ps1 -useb | iex
   ```
   puis fermer et rouvrir PowerShell.
2. Créer le compte (une page s'ouvre dans le navigateur ; une carte bancaire est demandée) :
   ```powershell
   fly auth signup
   ```
   (ou `fly auth login` si le compte existe déjà).
3. Choisir un **code d'accès** à donner aux amis (une phrase facile à dicter, pas un mot de passe déjà utilisé ailleurs).

Coût indicatif : quelques euros par mois pour une petite machine de 1 Go et un disque de 1 Go ; la
machine s'éteint quand personne ne s'en sert. Vérifier la page tarifs de Fly.io avant.

## Ce que fait Claude ensuite (ou la personne, dans ce dossier)

```powershell
fly apps create cantor-label-pilote          # si le nom est pris : en choisir un autre et le reporter dans fly.toml
fly volumes create cantor_donnees --region cdg --size 1
fly secrets set CANTOR_CODE_ACCES="le code choisi"
fly deploy
```

L'adresse s'affiche à la fin. Les clés secrètes sont créées au premier démarrage **sur le disque du
serveur** (`/data`), jamais dans le code envoyé.

## À savoir

- **Sauvegarde** : si le disque du serveur est supprimé, les clés et le registre disparaissent, et les
  anciens certificats ne sont plus vérifiables. Pour un pilote, c'est acceptable ; avant un usage réel, il
  faudra une sauvegarde chiffrée et le journal public.
- **Changer le code d'accès** : `fly secrets set CANTOR_CODE_ACCES="nouveau code"`.
- **Mettre à jour l'appli** après une modification : `fly deploy`.
- **Arrêter les frais** : `fly apps destroy cantor-label-pilote` (efface aussi le registre).
- Ce qui n'est **pas** envoyé (voir `.dockerignore`) : `donnees/`, `resultats/`, `figures/`, `tests/`, `.venv/`.
