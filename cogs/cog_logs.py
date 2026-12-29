# ============================
# cog_logs.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import has_perm
from config import LOGS_CATEGORY_NAME, LOGS_CHANNELS
import datetime


class LogsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ============================
    # +logsset — création des salons de logs
    # ============================
    @commands.command()
    @has_perm(11)
    async def logsset(self, ctx):
        guild = ctx.guild

        if not guild.me.guild_permissions.manage_channels:
            return await ctx.send("❌ Je n'ai pas la permission de créer des salons.")

        if not guild.me.guild_permissions.manage_permissions:
            return await ctx.send("❌ Je n'ai pas la permission de gérer les permissions.")

        # Catégorie logs
        category = discord.utils.get(guild.categories, name=LOGS_CATEGORY_NAME)
        if not category:
            category = await guild.create_category(LOGS_CATEGORY_NAME)

        created_channels = []

        # Création des salons
        for key, name in LOGS_CHANNELS.items():
            if not discord.utils.get(guild.channels, name=name):
                try:
                    ch = await guild.create_text_channel(name, category=category)
                    created_channels.append(ch)
                except Exception as e:
                    await ctx.send(f"❌ Impossible de créer `{name}` : {e}")

        embed = discord.Embed(
            title="📜 Système de logs configuré",
            description="Tous les salons de logs ont été créés.",
            color=0x2ecc71
        )

        embed.add_field(
            name="Salons créés",
            value="\n".join(f"• {c.mention}" for c in created_channels) or "Aucun (déjà existants)"
        )

        await ctx.send(embed=embed)

    # ============================
    # Fonction interne : envoyer un log
    # ============================
    async def send_log(self, guild, log_name, embed):
        channel_name = LOGS_CHANNELS.get(log_name)
        if not channel_name:
            return

        channel = discord.utils.get(guild.channels, name=channel_name)
        if not channel:
            return

        perms = channel.permissions_for(guild.me)
        if not perms.send_messages:
            return

        try:
            await channel.send(embed=embed)
        except Exception:
            pass

    # ============================
    # Logs modération
    # ============================
    async def log_mod(self, guild, action, member, staff, reason=None):
        embed = discord.Embed(
            title="🛠️ Log Modération",
            color=0xe67e22,
            timestamp=datetime.datetime.utcnow()
        )
        embed.add_field(name="Action", value=action)
        embed.add_field(name="Membre", value=f"{member} ({member.id})")
        embed.add_field(name="Staff", value=f"{staff} ({staff.id})")

        if reason:
            embed.add_field(name="Raison", value=reason, inline=False)

        await self.send_log(guild, "mod", embed)

    # ============================
    # Logs importants
    # ============================
    async def log_import(self, guild, action, member, staff, reason=None):
        embed = discord.Embed(
            title="⚠️ Log Important",
            color=0xe74c3c,
            timestamp=datetime.datetime.utcnow()
        )
        embed.add_field(name="Action", value=action)
        embed.add_field(name="Membre", value=f"{member} ({member.id})")
        embed.add_field(name="Staff", value=f"{staff} ({staff.id})")

        if reason:
            embed.add_field(name="Raison", value=reason, inline=False)

        await self.send_log(guild, "importants", embed)

    # ============================
    # Logs rôles
    # ============================
    async def log_role(self, guild, action, member, staff, role):
        embed = discord.Embed(
            title="🎭 Log Rôles",
            color=0x9b59b6,
            timestamp=datetime.datetime.utcnow()
        )
        embed.add_field(name="Action", value=action)
        embed.add_field(name="Membre", value=f"{member} ({member.id})")
        embed.add_field(name="Rôle", value=role.name)
        embed.add_field(name="Staff", value=f"{staff} ({staff.id})")

        await self.send_log(guild, "roles", embed)

    # ============================
    # Logs membres
    # ============================
    @commands.Cog.listener()
    async def on_member_join(self, member):
        embed = discord.Embed(
            title="📥 Arrivée d'un membre",
            description=f"{member.mention} a rejoint le serveur.",
            color=0x2ecc71
        )
        await self.send_log(member.guild, "members", embed)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        embed = discord.Embed(
            title="📤 Départ d'un membre",
            description=f"{member.name} a quitté le serveur.",
            color=0xe74c3c
        )
        await self.send_log(member.guild, "members", embed)

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        if before.avatar != after.avatar:
            embed = discord.Embed(
                title="🖼️ Avatar modifié",
                description=f"{after.mention} a changé son avatar.",
                color=0x3498db
            )
            await self.send_log(after.guild, "members", embed)

    # ============================
    # Logs salons
    # ============================
    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        embed = discord.Embed(
            title="📂 Salon créé",
            description=f"{channel.mention}",
            color=0x2ecc71
        )
        await self.send_log(channel.guild, "channels", embed)

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        embed = discord.Embed(
            title="🗑️ Salon supprimé",
            description=f"{channel.name}",
            color=0xe74c3c
        )
        await self.send_log(channel.guild, "channels", embed)

    @commands.Cog.listener()
    async def on_guild_channel_update(self, before, after):
        if before.name != after.name:
            embed = discord.Embed(
                title="✏️ Salon renommé",
                description=f"{before.name} → {after.name}",
                color=0xf1c40f
            )
            await self.send_log(after.guild, "channels", embed)


async def setup(bot):
    await bot.add_cog(LogsCog(bot))
