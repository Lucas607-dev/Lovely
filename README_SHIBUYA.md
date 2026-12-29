# SHIBUYA — Bot communautaire Discord

## Installation
1. Installe Python 3.10 ou plus récent.
2. Ouvre un terminal dans le dossier du bot.
3. Installe les dépendances : `py -m pip install -r requirements.txt`
4. Copie `.env.example` vers `.env`, puis remplace la valeur de `TOKEN` par le token de ton bot.
5. Dans le portail développeur Discord, active **Server Members Intent** et **Message Content Intent**.
6. Lance le bot : `py bot.py`

## Première configuration
- `+setupcommu` : crée les salons accueil et communauté.
- `+reglement` : publie le règlement modèle dans `・règlement`.
- `+setupall` : conserve le système de logs / modération déjà présent dans le projet.

## Commandes communautaires
- `+serveur` : informations du serveur.
- `+suggest <idée>` : envoie une suggestion dans `・suggestions`.
- `+help` : aide selon les permissions configurées.

## Important
Le fichier `.env` contenant un token n'est volontairement pas inclus dans cette archive. Ne partage jamais ton token.
Le projet conserve les modules de modération du bot d'origine, mais son identité et sa configuration sont réorientées vers une communauté SHIBUYA.
