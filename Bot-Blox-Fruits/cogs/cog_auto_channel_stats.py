"""Renommage périodique des salons de statistiques LOVELY."""

import logging

import discord
from discord.ext import commands, tasks

from config import (
    AUTO_CHANNEL_STATS,
    AUTO_CHANNEL_STATS_ENABLED,
    AUTO_CHANNEL_STATS_INTERVAL,
)

log = logging.getLogger("lovely.auto_channel_stats")


class AutoChannelStats(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        if AUTO_CHANNEL_STATS_ENABLED:
            self.refresh_stats.change_interval(seconds=max(1, int(AUTO_CHANNEL_STATS_INTERVAL)))
            self.refresh_stats.start()

    def cog_unload(self):
        self.refresh_stats.cancel()

    @tasks.loop(seconds=60)
    async def refresh_stats(self):
        for guild in self.bot.guilds:
            # Le cache est tenu à jour par GuildMembers, GuildPresences et VoiceStates.
            for key, settings in AUTO_CHANNEL_STATS.items():
                if not settings.get("enabled", False):
                    continue
                channel_id = int(settings.get("channel_id", 0) or 0)
                if not channel_id:
                    continue

                channel = guild.get_channel(channel_id)
                if channel is None:
                    log.warning("Salon stats introuvable: guild=%s channel=%s", guild.id, channel_id)
                    continue

                try:
                    if key == "members":
                        members = guild.members
                        if not settings.get("include_bots", True):
                            count = sum(not member.bot for member in members)
                        else:
                            count = guild.member_count if guild.member_count is not None else len(members)
                    elif key == "online":
                        count = sum(
                            (settings.get("include_bots", False) or not member.bot)
                            and member.status != discord.Status.offline
                            for member in guild.members
                        )
                    elif key == "voice":
                        count = sum(
                            (settings.get("include_bots", False) or not member.bot)
                            for voice_channel in (list(guild.voice_channels) + list(guild.stage_channels))
                            for member in voice_channel.members
                        )
                    elif key == "brand":
                        desired_name = str(settings.get("name", "👑・discord.gg/leroyaume"))[:100]
                        count = None
                    else:
                        continue

                    if key != "brand":
                        desired_name = str(settings.get("template", "{count}")).format(count=count)[:100]

                    if channel.name != desired_name:
                        permissions = channel.permissions_for(guild.me)
                        if not permissions.manage_channels:
                            log.warning("Permission Manage Channels absente pour %s", channel.id)
                            continue
                        await channel.edit(name=desired_name, reason="Actualisation automatique des statistiques LOVELY")
                except discord.Forbidden:
                    log.warning("Accès refusé pour actualiser le salon %s", channel_id)
                except discord.HTTPException as error:
                    log.warning("Erreur API Discord sur le salon %s: %s", channel_id, error)
                except Exception:
                    log.exception("Erreur inattendue statistiques guild=%s channel=%s", guild.id, channel_id)

    @refresh_stats.before_loop
    async def before_refresh_stats(self):
        await self.bot.wait_until_ready()


async def setup(bot: commands.Bot):
    await bot.add_cog(AutoChannelStats(bot))
