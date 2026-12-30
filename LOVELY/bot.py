
# ============================
# bot.py — Version PRO corrigée
# ============================

import asyncio
import os
import traceback

import discord
from discord.ext import commands
from dotenv import load_dotenv

# Charger le .env AVANT config.py
load_dotenv()

from config import PREFIX

# ============================
# Chargement du TOKEN
# ============================

TOKEN = os.getenv("TOKEN")

if not TOKEN:
    raise RuntimeError(
        "TOKEN introuvable ! Vérifie ton fichier .env."
    )

if not PREFIX:
    raise RuntimeError("Le PREFIX est vide dans config.py.")

# ============================
# Intents
# ============================

intents = discord.Intents.default()

intents.members = True
intents.message_content = True
intents.guilds = True
intents.presences = True
intents.voice_states = True

# ============================
# Initialisation du bot
# ============================

bot = commands.Bot(
    command_prefix=PREFIX,
    intents=intents,
    help_command=None,
    case_insensitive=True
)

# ============================
# Liste des Cogs
# ============================

INITIAL_COGS = [
    "cogs.cog_help",
    "cogs.cog_roles",
    "cogs.cog_sanctions",
    "cogs.cog_mute",
    "cogs.cog_heavy_actions",
    "cogs.cog_messages",
    "cogs.cog_channels",
    "cogs.cog_info",
    "cogs.cog_stats",
    "cogs.cog_logs",
    "cogs.cog_tribunal",
    "cogs.cog_scan",
    "cogs.cog_setupall",
    "cogs.cog_analysis",
    "cogs.cog_utility",
    "cogs.cog_fun",
    "cogs.cog_moderation_extra",
]

# ============================
# Événement : bot prêt
# ============================

@bot.event
async def on_ready():
    print("=" * 40)
    print(f"Connecté : {bot.user}")
    print(f"Préfixe : {PREFIX}")
    print(f"Serveurs : {len(bot.guilds)}")
    print(f"Commandes enregistrées : {len(bot.commands)}")
    print("=" * 40)

# ============================
# Gestion des erreurs
# ============================

@bot.event
async def on_command_error(ctx, error):

    if isinstance(error, commands.CommandNotFound):
        return await ctx.send("❌ Cette commande n'existe pas.")

    if isinstance(error, commands.MissingRequiredArgument):
        return await ctx.send(
            "❌ Il manque un argument à cette commande."
        )

    if isinstance(error, commands.CheckFailure):
        return await ctx.send(
            "❌ Tu n'as pas la permission d'utiliser cette commande."
        )

    if isinstance(error, commands.CommandOnCooldown):
        return await ctx.send(
            f"⏳ Réessaie dans {round(error.retry_after)} secondes."
        )

    if isinstance(error, commands.CommandInvokeError):
        print(f"[ERREUR COMMANDE] {error.original!r}")
    else:
        print(f"[ERREUR] {error!r}")

    await ctx.send("❌ Une erreur interne est survenue.")

# ============================
# Fonction principale ASYNC
# ============================

async def main():

    async with bot:

        print("\n[DEMARRAGE] Chargement des Cogs...\n")

        for cog in INITIAL_COGS:
            try:
                # IMPORTANT : await obligatoire
                await bot.load_extension(cog)

                print(f"[OK] Cog chargé : {cog}")

            except Exception as error:
                print(
                    f"[ERREUR] Cog {cog} : "
                    f"{type(error).__name__} : {error}"
                )
                traceback.print_exc()

        # Vérification de la commande personnalisée
        if bot.get_command("help"):
            print("\n[OK] Commande -help enregistrée.")
        else:
            print("\n[ATTENTION] Commande help introuvable.")

        print(f"\nPréfixe configuré : {PREFIX!r}")
        print(f"Total des commandes : {len(bot.commands)}")

        await bot.start(TOKEN)

# ============================
# Lancement
# ============================

if __name__ == "__main__":
    asyncio.run(main())
