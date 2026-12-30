# ============================
# config.py — Version PRO
# ============================

# Préfixe du bot
PREFIX = "+"

# ============================
# IDs de base (à remplir)
# ============================
GUILD_ID = 1574473263839584417 # Remplacer par l’ID du serveur

# ============================
# Catégories système
# ============================
LOGS_CATEGORY_NAME = "📜 Logs"
TRIBUNAL_CATEGORY_NAME = "⚖️ Tribunal"
SANCTIONS_CATEGORY_NAME = "🧾 Sanctions"
SCAN_CATEGORY_NAME = "📊 Scan Staff"

# ============================
# Salons système
# ============================
LOGS_CHANNELS = {
    "mod": "logs-mod",
    "importants": "logs-importants",
    "roles": "logs-roles",
    "members": "logs-members",
    "channels": "logs-channels",
    "bots": "logs-bots",
    "server": "logs-server",
}

TRIBUNAL_CHANNEL_NAME = "tribunal"
SANCTIONS_CHANNEL_NAME = "sanctions"
SCAN_CHANNEL_NAME = "scan"

# ============================
# Rôles permissions (Perm 1 → Perm 11)
# ============================
PERM_ROLES = {
    1: "👑 • Staff Lovely",
    2: "=",
    3: "¥",
    4: "*",
    5: "₽",
    6: "$",
    7: "🔮",
    8: " Crown",
    9: "élite",
    10: "invisible",
    11: "愛",
}

# ============================
# Rôles protégés (jamais ban / jamais derank)
# ============================
PROTECTED_ROLES = [
    "Crown",
    "INTOUCHABLE",
    "DERANK = BL",
    "Juge",
]

# ============================
# Rôle staff scanné
# ============================
STAFF_SCAN_ROLE = "Équipe Just Blox Fruits"

# ============================
# Rôle absence
# ============================
ABSENT_ROLE = "🚫 Absent"

# ============================
# Paramètres du scan automatique
# ============================
SCAN_INTERVAL_DAYS = 14


# ============================
# STATISTIQUES AUTOMATIQUES DES SALONS
# ============================
# Remplace chaque 0 par l'ID du salon vocal à renommer.
# Le texte avant {count} est personnalisable.
AUTO_CHANNEL_STATS_ENABLED = True
AUTO_CHANNEL_STATS_INTERVAL = 60  # secondes
AUTO_CHANNEL_STATS = {
    "members": {"enabled": True, "channel_id": 0, "template": "🌍・Membres : {count}", "include_bots": True},
    "online":  {"enabled": True, "channel_id": 0, "template": "✅・En ligne : {count}", "include_bots": False},
    "voice":   {"enabled": True, "channel_id": 0, "template": "🎧・Vocal : {count}", "include_bots": False},
    # Salon facultatif de branding, sans statistique.
    "brand":   {"enabled": False, "channel_id": 0, "name": "👑・discord.gg/leroyaume"},
}

# ============================
# AUTOPING
# ============================
AUTOPING_ENABLED_BY_DEFAULT = False
AUTOPING_CHECK_INTERVAL = 1  # vérification locale chaque seconde, envoi seulement à échéance
