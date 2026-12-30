# ============================
# cog_sanctions.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import has_perm, can_act, is_protected, get_member_perm_level
from config import SANCTIONS_CHANNEL_NAME
from utils import create_embed, send_dm
import json
import os


SANCTIONS_FILE = "data/sanctions.json"


class SanctionsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.sanctions = self.load_sanctions()

    # ============================
    # Charger les sanctions (anti-crash)
    # ============================
    def load_sanctions(self):
        if not os.path.exists(SANCTIONS_FILE):
            return {}

        try:
            with open(SANCTIONS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    # ============================
    # Sauvegarder les sanctions
    # ============================
    def save_sanctions(self):
        with open(SANCTIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.sanctions, f, indent=4)

    # ============================
    # +warn @membre raison
    # ============================
    @commands.command()
    @has_perm(2)
    async def warn(self, ctx, member: discord.Member, *, reason: str):

        ok, msg = can_act(ctx.author, member, required_level=2)
        if not ok:
            return await ctx.send(msg)

        user_id = str(member.id)

        if user_id not in self.sanctions:
            self.sanctions[user_id] = []

        self.sanctions[user_id].append({
            "type": "warn",
            "reason": reason,
            "staff": ctx.author.id
        })
        self.save_sanctions()

        await send_dm(member, f"⚠️ Tu as reçu un avertissement.\nRaison : **{reason}**")
        await ctx.send(f"⚠️ Avertissement ajouté à {member.mention}.")

        sanctions_channel = discord.utils.get(ctx.guild.channels, name=SANCTIONS_CHANNEL_NAME)
        if sanctions_channel:
            embed = create_embed(
                title="⚠️ Avertissement",
                description=f"{member.mention} a reçu un avertissement.\nRaison : **{reason}**",
                color=0xe67e22
            )
            embed.add_field(name="Staff", value=ctx.author.mention)
            await sanctions_channel.send(embed=embed)

    # ============================
    # +delwarn @membre index
    # ============================
    @commands.command()
    @has_perm(4)
    async def delwarn(self, ctx, member: discord.Member, index: int):

        user_id = str(member.id)

        if user_id not in self.sanctions or len(self.sanctions[user_id]) == 0:
            return await ctx.send("❌ Ce membre n'a aucune sanction.")

        if index < 1 or index > len(self.sanctions[user_id]):
            return await ctx.send("❌ Index invalide.")

        sanction = self.sanctions[user_id][index - 1]

        if sanction["type"] != "warn":
            return await ctx.send("❌ Cette sanction n'est pas un avertissement.")

        del self.sanctions[user_id][index - 1]
        self.save_sanctions()

        await ctx.send(f"🗑️ Avertissement n°{index} supprimé pour {member.mention}.")

    # ============================
    # +delsanction @membre index
    # ============================
    @commands.command()
    @has_perm(5)
    async def delsanction(self, ctx, member: discord.Member, index: int):

        user_id = str(member.id)

        if user_id not in self.sanctions or len(self.sanctions[user_id]) == 0:
            return await ctx.send("❌ Ce membre n'a aucune sanction.")

        if index < 1 or index > len(self.sanctions[user_id]):
            return await ctx.send("❌ Index invalide.")

        del self.sanctions[user_id][index - 1]
        self.save_sanctions()

        await ctx.send(f"🗑️ Sanction n°{index} supprimée pour {member.mention}.")

    # ============================
    # +sanctionlist @membre
    # ============================
    @commands.command()
    @has_perm(6)
    async def sanctionlist(self, ctx, member: discord.Member):

        user_id = str(member.id)

        if user_id not in self.sanctions or len(self.sanctions[user_id]) == 0:
            return await ctx.send("📄 Ce membre n'a aucune sanction.")

        embed = create_embed(
            title=f"📄 Sanctions de {member.name}",
            color=0x3498db
        )

        for i, sanction in enumerate(self.sanctions[user_id], start=1):
            staff = ctx.guild.get_member(sanction["staff"])
            staff_name = staff.name if staff else "Inconnu"

            embed.add_field(
                name=f"Sanction #{i}",
                value=f"Type : **{sanction['type']}**\n"
                      f"Raison : **{sanction['reason']}**\n"
                      f"Staff : **{staff_name}**",
                inline=False
            )

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(SanctionsCog(bot))
