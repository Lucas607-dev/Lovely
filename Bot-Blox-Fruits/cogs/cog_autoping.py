"""AutoPing persistant : une configuration indépendante par salon."""

import asyncio
import json
import logging
import os
import re
import time
from typing import Union

import discord
from discord.ext import commands, tasks

from config import AUTOPING_CHECK_INTERVAL
from permissions import get_member_perm_level

log = logging.getLogger("lovely.autoping")
DATA_FILE = "data/autoping.json"


def load_configs():
    os.makedirs("data", exist_ok=True)
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}


def save_configs(data):
    os.makedirs("data", exist_ok=True)
    temporary = DATA_FILE + ".tmp"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
    os.replace(temporary, DATA_FILE)


def is_autoping_admin():
    async def predicate(ctx: commands.Context):
        return bool(
            ctx.guild
            and isinstance(ctx.author, discord.Member)
            and (ctx.author.guild_permissions.administrator or get_member_perm_level(ctx.author) == 11)
        )
    return commands.check(predicate)


class AutoPing(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.configs = load_configs()
        self._locks = {}
        self.scheduler.change_interval(seconds=max(1, int(AUTOPING_CHECK_INTERVAL)))
        self.scheduler.start()

    def cog_unload(self):
        self.scheduler.cancel()

    def guild_configs(self, guild_id: int):
        return self.configs.setdefault(str(guild_id), {})

    def get_target(self, guild: discord.Guild, raw: str) -> Union[discord.Member, discord.Role, None]:
        match = re.fullmatch(r"<@!?(\d+)>|<@&(\d+)>|(\d{15,25})", raw.strip())
        if not match:
            return None
        target_id = int(next(value for value in match.groups() if value))
        return guild.get_role(target_id) or guild.get_member(target_id)

    @commands.group(name="autoping", invoke_without_command=True)
    @is_autoping_admin()
    async def autoping(self, ctx):
        await ctx.send(
            "📣 **AutoPing**\n"
            f"`{ctx.clean_prefix}autoping setup #salon @role intervalle suppression texte`\n"
            f"`{ctx.clean_prefix}autoping on/off/status/test/config`\n"
            f"`{ctx.clean_prefix}autoping remove #salon`"
        )

    @autoping.command(name="setup")
    @is_autoping_admin()
    async def setup_ping(self, ctx, channel: discord.TextChannel, target: str, interval: int, delete_after: int, *, message: str):
        """Exemple : +autoping setup #annonces @Membres 3600 10 Petit rappel !"""
        if interval < 60:
            return await ctx.send("❌ L'intervalle minimum est de 60 secondes.")
        if delete_after < 1:
            return await ctx.send("❌ Le délai de suppression doit être d'au moins 1 seconde.")
        mention_target = self.get_target(ctx.guild, target)
        if mention_target is None:
            return await ctx.send("❌ Mentionne un rôle ou un membre du serveur, ou indique son ID.")
        if isinstance(mention_target, discord.Role) and mention_target.is_default():
            return await ctx.send("❌ Le rôle @everyone ne peut pas être configuré.")

        perms = channel.permissions_for(ctx.guild.me)
        if not perms.send_messages:
            return await ctx.send("❌ Je n'ai pas la permission d'envoyer des messages dans ce salon.")
        if isinstance(mention_target, discord.Role) and not perms.mention_everyone:
            return await ctx.send("❌ Je n'ai pas la permission de mentionner ce rôle.")

        key = str(channel.id)
        guild_data = self.guild_configs(ctx.guild.id)
        guild_data[key] = {
            "channel_id": channel.id,
            "target_id": mention_target.id,
            "target_type": "role" if isinstance(mention_target, discord.Role) else "user",
            "message": message[:1800],
            "interval": interval,
            "delete_after": delete_after,
            "enabled": False,
            "next_run_at": time.time() + interval,
            "pending_delete": None,
        }
        save_configs(self.configs)
        await ctx.send(f"✅ AutoPing configuré pour {channel.mention}. Il est actuellement désactivé. Utilise `{ctx.clean_prefix}autoping on` pour l'activer.")

    @autoping.command(name="on")
    @is_autoping_admin()
    async def turn_on(self, ctx, channel: discord.TextChannel = None):
        configs = self.guild_configs(ctx.guild.id)
        selected = [configs[str(channel.id)]] if channel and str(channel.id) in configs else (list(configs.values()) if channel is None else [])
        if not selected:
            return await ctx.send("❌ Aucune configuration AutoPing pour ce salon. Configure-le avec `+autoping setup`.")
        now = time.time()
        for item in selected:
            if not item.get("enabled"):
                item["next_run_at"] = now + int(item.get("interval", 3600))
            item["enabled"] = True
        save_configs(self.configs)
        await ctx.send("✅ AutoPing activé." if channel else "✅ AutoPing activé pour tous les salons configurés.")

    @autoping.command(name="off")
    @is_autoping_admin()
    async def turn_off(self, ctx, channel: discord.TextChannel = None):
        configs = self.guild_configs(ctx.guild.id)
        selected = [configs[str(channel.id)]] if channel and str(channel.id) in configs else (list(configs.values()) if channel is None else [])
        if channel and not selected:
            return await ctx.send("❌ Aucune configuration AutoPing pour ce salon.")
        for item in selected:
            item["enabled"] = False
        save_configs(self.configs)
        await ctx.send("⏸️ AutoPing désactivé pour ce salon." if channel else "⏸️ AutoPing désactivé partout. Les suppressions déjà programmées restent prises en charge.")

    @autoping.command(name="status")
    @is_autoping_admin()
    async def status(self, ctx):
        configs = self.guild_configs(ctx.guild.id)
        enabled = sum(bool(item.get("enabled")) for item in configs.values())
        await ctx.send(f"📣 AutoPing : **{enabled}/{len(configs)}** configuration(s) active(s).")

    @autoping.command(name="config")
    @is_autoping_admin()
    async def show_config(self, ctx):
        configs = self.guild_configs(ctx.guild.id)
        if not configs:
            return await ctx.send("Aucune configuration AutoPing.")
        embed = discord.Embed(title="📣 Configuration AutoPing", color=0x5865F2)
        for item in configs.values():
            channel = ctx.guild.get_channel(int(item["channel_id"]))
            target = f"<@&{item['target_id']}>" if item["target_type"] == "role" else f"<@{item['target_id']}>"
            embed.add_field(
                name=channel.mention if channel else f"Salon supprimé ({item['channel_id']})",
                value=f"État : {'🟢 actif' if item.get('enabled') else '🔴 inactif'}\nCible : {target}\nIntervalle : {item['interval']} s\nSuppression : {item['delete_after']} s\nMessage : {item['message']}",
                inline=False,
            )
        await ctx.send(embed=embed)

    @autoping.command(name="test")
    @is_autoping_admin()
    async def test(self, ctx, channel: discord.TextChannel = None):
        configs = self.guild_configs(ctx.guild.id)
        if channel is None:
            if not configs:
                return await ctx.send("❌ Aucune configuration à tester.")
            item = next(iter(configs.values()))
        else:
            item = configs.get(str(channel.id))
            if item is None:
                return await ctx.send("❌ Ce salon n'a pas de configuration AutoPing.")
        sent = await self.send_ping(ctx.guild, item)
        if sent:
            await ctx.send("✅ Test envoyé. La suppression est programmée.", delete_after=8)
        else:
            await ctx.send("❌ Le test n'a pas pu être envoyé. Vérifie les permissions et la cible.")

    @autoping.command(name="remove")
    @is_autoping_admin()
    async def remove(self, ctx, channel: discord.TextChannel):
        removed = self.guild_configs(ctx.guild.id).pop(str(channel.id), None)
        save_configs(self.configs)
        await ctx.send("✅ Configuration supprimée." if removed else "❌ Aucune configuration pour ce salon.")

    async def send_ping(self, guild: discord.Guild, item: dict):
        # Un seul ping en attente par configuration, même si un test est lancé manuellement.
        if item.get("pending_delete"):
            return False
        channel = guild.get_channel(int(item["channel_id"]))
        if not isinstance(channel, discord.TextChannel):
            return False
        target_id = int(item["target_id"])
        target = guild.get_role(target_id) if item["target_type"] == "role" else guild.get_member(target_id)
        if target is None:
            log.warning("Cible AutoPing absente: guild=%s target=%s", guild.id, target_id)
            return False
        permissions = channel.permissions_for(guild.me)
        if not permissions.send_messages:
            return False
        allowed = discord.AllowedMentions(
            everyone=False,
            users=[target] if isinstance(target, discord.Member) else False,
            roles=[target] if isinstance(target, discord.Role) else False,
            replied_user=False,
        )
        try:
            sent = await channel.send(f"{item.get('message', '')}\n{target.mention}", allowed_mentions=allowed)
            item["pending_delete"] = {"message_id": sent.id, "delete_at": time.time() + int(item["delete_after"])}
            save_configs(self.configs)
            return True
        except (discord.Forbidden, discord.HTTPException) as error:
            log.warning("Envoi AutoPing impossible dans %s: %s", channel.id, error)
            return False

    async def process_pending_delete(self, guild: discord.Guild, item: dict):
        pending = item.get("pending_delete")
        if not pending or time.time() < float(pending.get("delete_at", 0)):
            return
        channel = guild.get_channel(int(item.get("channel_id", 0)))
        if isinstance(channel, discord.TextChannel):
            try:
                message = await channel.fetch_message(int(pending["message_id"]))
                if message.author.id == self.bot.user.id:
                    await message.delete()
            except discord.NotFound:
                pass
            except (discord.Forbidden, discord.HTTPException) as error:
                log.warning("Suppression AutoPing impossible: %s", error)
        item["pending_delete"] = None
        save_configs(self.configs)

    @tasks.loop(seconds=1)
    async def scheduler(self):
        now = time.time()
        for guild_id, items in list(self.configs.items()):
            guild = self.bot.get_guild(int(guild_id))
            if guild is None:
                continue
            for key, item in list(items.items()):
                lock = self._locks.setdefault(f"{guild_id}:{key}", asyncio.Lock())
                async with lock:
                    await self.process_pending_delete(guild, item)
                    if item.get("pending_delete"):
                        continue
                    if not item.get("enabled") or now < float(item.get("next_run_at", now + 60)):
                        continue
                    # Avancer l'échéance avant l'appel réseau pour empêcher tout doublon.
                    item["next_run_at"] = now + int(item.get("interval", 3600))
                    save_configs(self.configs)
                    await self.send_ping(guild, item)

    @scheduler.before_loop
    async def before_scheduler(self):
        await self.bot.wait_until_ready()


async def setup(bot: commands.Bot):
    await bot.add_cog(AutoPing(bot))
