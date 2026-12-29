# Configuration Lovely — serveur communautaire
PREFIX = "+"
GUILD_ID = 0  # Facultatif : remplace par l'ID du serveur si nécessaire

# Identité visuelle
BOT_NAME = "Lovely"
EMBED_COLOR = 0xD9A7C7  # rose/violet doux
WELCOME_MESSAGE = "Bienvenue {member} dans **LOVELY** ! Installe-toi, lis le règlement et amuse-toi."
GOODBYE_MESSAGE = "{name} a quitté LOVELY. À une prochaine !"

# Salons créés par +setupall
LOGS_CATEGORY_NAME = "LOGS"
TRIBUNAL_CATEGORY_NAME = "TRIBUNAL"
SANCTIONS_CATEGORY_NAME = "MODÉRATION"
SCAN_CATEGORY_NAME = "SCAN STAFF"
LOGS_CHANNELS = {
    "mod": "・logs-mod",
    "importants": "・logs-heavy",
    "roles": "・logs-rôles",
    "members": "・logs-membres",
    "channels": "・logs-salons",
    "bots": "・logs-bots",
    "server": "・logs-serveur",
}
TRIBUNAL_CHANNEL_NAME = "・tribunal"
SANCTIONS_CHANNEL_NAME = "sanctions"
SCAN_CHANNEL_NAME = "・scan"

# Rôles hiérarchiques du serveur communautaire
PERM_ROLES = {
    1: "👑 • Staff Lovely",
    2: "=",
    3: "¥",
    4: "*",
    5: "₽",
    6: "$",
    7: "🔮",
    8: "Crown",
    9: "élite",
    10: "⠀",
    11: "愛",
}
PROTECTED_ROLES = ["PROTECTED"]
STAFF_SCAN_ROLE = "Équipe Lovely"
ABSENT_ROLE = "🌫 Absent"

# Les salons sont à configurer après +setupall
WELCOME_CHANNEL_ID = "・bienvenue"
GOODBYE_CHANNEL_NAME = "・départs"
RULES_CHANNEL_NAME = "・règlement"
GENERAL_CHANNEL_NAME = "・général"
INTRO_CHANNEL_NAME = "・présentations"
SUGGESTIONS_CHANNEL_NAME = "・suggestions"

SCAN_INTERVAL_DAYS = 14
