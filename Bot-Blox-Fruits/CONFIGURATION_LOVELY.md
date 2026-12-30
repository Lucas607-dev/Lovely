# LOVELY — Statistiques automatiques et AutoPing

## 1. Statistiques automatiques des salons

Dans `config.py`, renseigne les identifiants des salons dans `AUTO_CHANNEL_STATS` :

- `members`: salon affichant le nombre total de membres.
- `online`: salon affichant le nombre de membres en ligne (bots exclus par défaut).
- `voice`: salon affichant le nombre de membres en vocal (bots exclus par défaut).
- `brand`: salon facultatif dont le nom devient `👑・discord.gg/leroyaume`.

Exemple :

```python
AUTO_CHANNEL_STATS = {
    "members": {"enabled": True, "channel_id": 111111111111111111, "template": "🌍・Membres : {count}", "include_bots": True},
    "online":  {"enabled": True, "channel_id": 222222222222222222, "template": "✅・En ligne : {count}", "include_bots": False},
    "voice":   {"enabled": True, "channel_id": 333333333333333333, "template": "🎧・Vocal : {count}", "include_bots": False},
    "brand":   {"enabled": True, "channel_id": 444444444444444444, "name": "👑・discord.gg/leroyaume"},
}
```

L'actualisation est réglée sur 60 secondes par défaut (`AUTO_CHANNEL_STATS_INTERVAL`). Le bot compare le nom actuel au nom calculé et n'appelle `channel.edit()` que si le nom doit réellement changer. Les statistiques sont calculées depuis le cache alimenté par les événements Gateway, sans lancer un `fetch_members()` périodique coûteux.

## 2. AutoPing

Toutes les commandes sont en préfixe `+` et réservées aux administrateurs Discord ou aux membres Perm 11.

- `+autoping setup #salon @role 3600 10 Texte personnalisé`
- `+autoping on` : active toutes les configurations.
- `+autoping on #salon` : active uniquement ce salon.
- `+autoping off` : désactive toutes les configurations.
- `+autoping off #salon` : désactive uniquement ce salon.
- `+autoping status` : résumé des configurations actives.
- `+autoping config` : affiche les paramètres enregistrés.
- `+autoping test #salon` : envoie un test (le salon est facultatif s'il n'y a qu'une configuration).
- `+autoping remove #salon` : supprime la configuration du salon.

Dans `setup`, les nombres sont des secondes : intervalle entre les pings, puis délai de suppression. L'intervalle minimum est 60 secondes. Plusieurs salons peuvent être configurés indépendamment. Les données, échéances et suppressions en attente sont enregistrées dans `data/autoping.json` afin de reprendre après redémarrage. `@everyone` et `@here` ne sont jamais autorisés ; seul le rôle ou membre configuré peut être mentionné.

## 3. Permissions Discord du bot

- **Gérer les salons** : nécessaire pour renommer les salons de statistiques.
- **Voir les salons** et **Envoyer des messages** : nécessaires pour AutoPing.
- Aucune permission « Gérer les messages » n'est requise pour supprimer les propres messages du bot.
- Pour les mentions de rôles, le bot doit avoir la permission Discord **Mentionner @everyone, @here et tous les rôles** dans le salon concerné (Discord utilise cette permission pour les mentions de rôles).

## 4. Intents

`bot.py` active déjà `members`, `presences`, `message_content`, `guilds` et `voice_states`. Dans Discord Developer Portal → Application → Bot → Privileged Gateway Intents, active :

- **SERVER MEMBERS INTENT** (`GuildMembers`)
- **PRESENCE INTENT** (`GuildPresences`)
- **MESSAGE CONTENT INTENT** (`Message Content`), indispensable aux commandes `+`.

## 5. Sécurité du token

Le fichier `.env` n'est pas inclus dans cette archive. Crée-le localement avec `TOKEN=TON_NOUVEAU_TOKEN`. Ne publie jamais `.env` sur GitHub. Si le token a déjà été exposé, régénère-le dans le Discord Developer Portal.
