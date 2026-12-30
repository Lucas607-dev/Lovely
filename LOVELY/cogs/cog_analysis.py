import discord
from discord.ext import commands
from permissions import has_perm, get_member_perm_level
import json
import os


class AnalysisCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot


    def load_json(self, path: str):
        if not os.path.exists(path):
            return {}

        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}  # Anti-crash si JSON corrompu

#compare
    @commands.command()
    @has_perm(10)
    async def compare(self, ctx, m1: discord.Member, m2: discord.Member):

        stats = self.load_json("data/stats.json")

        msg1 = stats.get("messages", {}).get(str(m1.id), 0)
        msg2 = stats.get("messages", {}).get(str(m2.id), 0)

        v1 = stats.get("vocal", {}).get(str(m1.id), {}).get("total", 0)
        v2 = stats.get("vocal", {}).get(str(m2.id), {}).get("total", 0)

        embed = discord.Embed(
            title="📊 Comparaison de membres",
            color=0x3498db
        )

        embed.add_field(
            name=m1.name,
            value=f"💬 Messages : **{msg1}**\n🎙️ Vocal : **{round(v1/3600, 2)}h**",
            inline=True
        )
        embed.add_field(
            name=m2.name,
            value=f"💬 Messages : **{msg2}**\n🎙️ Vocal : **{round(v2/3600, 2)}h**",
            inline=True
        )

        await ctx.send(embed=embed)

#history
    @commands.command()
    @has_perm(10)
    async def history(self, ctx, member: discord.Member):

        sanctions = self.load_json("data/sanctions.json")
        stats = self.load_json("data/stats.json")

        embed = discord.Embed(
            title=f"📜 Historique de {member.name}",
            color=0x2980b9
        )

        # Sanctions
        user_sanctions = sanctions.get(str(member.id), [])
        embed.add_field(
            name="⚠️ Sanctions",
            value=f"{len(user_sanctions)} sanction(s)",
            inline=False
        )

        # Messages
        msg = stats.get("messages", {}).get(str(member.id), 0)
        embed.add_field(name="💬 Messages", value=msg, inline=True)

        # Vocal
        vocal = stats.get("vocal", {}).get(str(member.id), {}).get("total", 0)
        embed.add_field(name="🎙️ Vocal", value=f"{round(vocal/3600, 2)}h", inline=True)

        await ctx.send(embed=embed)

    # ============================
    # +audit @membre
    # ============================
    @commands.command()
    @has_perm(10)
    async def audit(self, ctx, member: discord.Member):

        sanctions = self.load_json("data/sanctions.json")
        stats = self.load_json("data/stats.json")

        embed = discord.Embed(
            title=f"🧠 Audit complet : {member.name}",
            color=0xe67e22
        )

        embed.add_field(name="🆔 ID", value=member.id, inline=False)
        embed.add_field(name="📅 Compte créé", value=member.created_at.strftime("%d/%m/%Y"), inline=True)
        embed.add_field(name="📥 Arrivée serveur", value=member.joined_at.strftime("%d/%m/%Y"), inline=True)

        # Sanctions
        user_sanctions = sanctions.get(str(member.id), [])
        embed.add_field(name="⚠️ Sanctions", value=len(user_sanctions), inline=False)

        # Messages
        msg = stats.get("messages", {}).get(str(member.id), 0)
        embed.add_field(name="💬 Messages", value=msg, inline=True)

        # Vocal
        vocal = stats.get("vocal", {}).get(str(member.id), {}).get("total", 0)
        embed.add_field(name="🎙️ Vocal", value=f"{round(vocal/3600, 2)}h", inline=True)

        # Rôles
        roles = ", ".join([r.name for r in member.roles if r.name != "@everyone"])
        embed.add_field(name="🎭 Rôles", value=roles or "Aucun", inline=False)

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(AnalysisCog(bot))
