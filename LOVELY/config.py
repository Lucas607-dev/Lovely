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
