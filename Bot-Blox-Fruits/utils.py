# ============================
# utils.py — Version PRO
# ============================

import discord
import traceback
from config import LOGS_CHANNELS


# ============================
# EMBED PRO
# ============================
def create_embed(title=None, description=None, color=0x3498db):
    """
    Crée un embed propre, standardisé, utilisé dans tout le bot.
    """
    embed = discord.Embed(
        title=title or "",
        description=description or "",
        color=color
    )
    embed.set_footer(text="Just Blox Fruits • Système PRO")
    return embed


# ============================
# ENVOI DE DM PRO
# ============================
async def send_dm(member: discord.Member, message: str):
    """
    Envoie un DM sécurisé à un membre.
    - Ignore si les DM sont fermés
    - Ne fait pas crash le bot
    """
    try:
        await member.send(message)
        return True
    except Exception:
        return False


# ============================
# LOGS PRO
# ============================
async def send_log(bot, channel_key: str, embed: discord.Embed):
    """
    Envoie un embed dans un salon de logs.
    - channel_key = clé dans LOGS_CHANNELS
    - Anti-crash si le salon n'existe pas
    """
    try:
        guild = bot.get_guild(bot.guild_id)
        if not guild:
            return

        channel_name = LOGS_CHANNELS.get(channel_key)
        if not channel_name:
            return

        channel = discord.utils.get(guild.channels, name=channel_name)
        if channel:
            await channel.send(embed=embed)

    except Exception:
        traceback.print_exc()
