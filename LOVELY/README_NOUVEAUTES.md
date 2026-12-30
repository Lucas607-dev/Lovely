# LOVELY — commandes ajoutées

Le préfixe reste `+`. Les commandes `+timeout` et `+untimeout` ne sont pas incluses.

## Informations et utilitaires
- `+avatar [membre]` : avatar d'un membre.
- `+banner [membre]` : bannière d'un membre si elle est visible.
- `+serverinfo` : informations du serveur.
- `+membercount` : nombre de membres.
- `+rolelist` : liste des rôles et effectifs.
- `+emojis` : emojis personnalisés.
- `+boosters` : liste des boosters.
- `+poll <question>` : sondage 👍 / 👎.
- `+permissions [membre]` : permissions Discord actives.

## Fun
- `+8ball <question>` : réponse aléatoire.
- `+coinflip` ou `+pileouface` : pile ou face.
- `+rps <pierre|feuille|ciseaux>` : pierre-feuille-ciseaux.
- `+choose choix 1 | choix 2` : choix aléatoire.
- `+hug @membre` : interaction amicale.
- `+rate <sujet>` : note humoristique aléatoire.

## Communication et modération
- `+say <message>` : envoyer un message (Perm 5+).
- `+announce <message>` : annonce en embed (Perm 7+).
- `+kick @membre [raison]` : expulser (Perm 7+, contrôle hiérarchique).
- `+unban <ID utilisateur> [raison]` : débannir (Perm 8+).

Consulte `+help` et `+helpall` pour l'aide du bot.

## Installation
1. Installer les dépendances : `py -m pip install -r requirements.txt`.
2. Copier `.env.example` vers `.env`.
3. Dans `.env`, remplacer la valeur d'exemple par le nouveau token du bot (`TOKEN=...`).
4. Activer les intents **Server Members Intent** et **Message Content Intent** dans le Discord Developer Portal.
5. Lancer : `py bot.py`.

Le fichier `.env` n'est volontairement pas inclus dans cette archive. Ne publie jamais ton token.
