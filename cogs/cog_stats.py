# ============================
# cog_stats.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import has_perm
import json
import os
from datetime import datetime


STATS_FILE = "data/stats.json"


# ============================
# JSON sécurisé
# ============================
def load_stats():
    if not os.path.exists(STATS_FILE):
        return {"messages": {}, "vocal": {}}
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"messages": {}, "vocal": {}}


def save_stats(data):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


class StatsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ============================
    # Comptage messages
    # ============================
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return

        stats = load_stats()
        user_id = str(message.author.id)

        if user_id not in stats["messages"]:
            stats["messages"][user_id] = 0

        stats["messages"][user_id] += 1
        save_stats(stats)

    # ============================
    # Comptage vocal
    # ============================
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member.bot or not member.guild:
            return

        stats = load_stats()
        user_id = str(member.id)

        if user_id not in stats["vocal"]:
            stats["vocal"][user_id] = {"start": None, "total": 0}

        # Début vocal
        if before.channel is None and after.channel is not None:
            stats["vocal"][user_id]["start"] = datetime.utcnow().timestamp()

        # Fin vocal
        if before.channel is not None and after.channel is None:
            start = stats["vocal"][user_id]["start"]
            if start:
                duration = datetime.utcnow().timestamp() - start
                stats["vocal"][user_id]["total"] += duration
                stats["vocal"][user_id]["start"] = None

        save_stats(stats)

    # ============================
    # +stats — infos serveur
    # ============================
    @commands.command()
    @has_perm(10)
    async def stats(self, ctx):
        guild = ctx.guild

        embed = discord.Embed(
            title="📊 Statistiques du serveur",
            color=0x3498db
        )

        embed.add_field(name="👥 Membres", value=guild.member_count)
        embed.add_field(name="💬 Salons texte", value=len(guild.text_channels))
        embed.add_field(name="🔊 Salons vocaux", value=len(guild.voice_channels))
        embed.add_field(name="📅 Créé le", value=guild.created_at.strftime("%d/%m/%Y"))

        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)

        await ctx.send(embed=embed)

    # ============================
    # +topmessages — top 10 messages
    # ============================
    @commands.command()
    @has_perm(10)
    async def topmessages(self, ctx):
        stats = load_stats()
        messages = stats["messages"]

        if not messages:
            return await ctx.send("📭 Aucun message enregistré.")

        top = sorted(messages.items(), key=lambda x: x[1], reverse=True)[:10]

        embed = discord.Embed(
            title="🏆 Top 10 — Messages",
            color=0xf1c40f
        )

        for i, (user_id, count) in enumerate(top, start=1):
            member = ctx.guild.get_member(int(user_id))
            name = member.name if member else f"Utilisateur {user_id}"
            embed.add_field(
                name=f"#{i} — {name}",
                value=f"💬 {count} messages",
                inline=False
            )

        await ctx.send(embed=embed)

    # ============================
    # +topvocal — top 10 vocal
    # ============================
    @commands.command()
    @has_perm(10)
    async def topvocal(self, ctx):
        stats = load_stats()
        vocal = stats["vocal"]

        if not vocal:
            return await ctx.send("📭 Aucun temps vocal enregistré.")

        top = sorted(vocal.items(), key=lambda x: x[1]["total"], reverse=True)[:10]

        embed = discord.Embed(
            title="🎙️ Top 10 — Temps vocal",
            color=0x9b59b6
        )

        for i, (user_id, data) in enumerate(top, start=1):
            member = ctx.guild.get_member(int(user_id))
            name = member.name if member else f"Utilisateur {user_id}"
            hours = round(data["total"] / 3600, 2)
            embed.add_field(
                name=f"#{i} — {name}",
                value=f"⏱️ {hours} heures",
                inline=False
            )

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(StatsCog(bot))
