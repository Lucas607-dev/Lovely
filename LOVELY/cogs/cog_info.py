# ============================
# cog_members_info.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import has_perm, can_act, is_protected, get_member_perm_level
from datetime import datetime


class MembersInfoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ============================
    # +whois @membre
    # ============================
    @commands.command()
    async def whois(self, ctx, member: discord.Member = None):
        member = member or ctx.author

        embed = discord.Embed(
            title=f"👤 Informations sur {member.name}",
            color=0x3498db
        )

        embed.add_field(name="🆔 ID", value=member.id, inline=False)
        embed.add_field(name="📅 Compte créé", value=member.created_at.strftime("%d/%m/%Y"), inline=True)
        embed.add_field(name="📥 Arrivée serveur", value=member.joined_at.strftime("%d/%m/%Y"), inline=True)

        roles = [r.mention for r in member.roles if r.name != "@everyone"]
        embed.add_field(name="🎭 Rôles", value=", ".join(roles) if roles else "Aucun", inline=False)

        perm_level = get_member_perm_level(member)
        embed.add_field(name="🔐 Niveau Perm", value=f"Perm {perm_level}", inline=True)

        embed.set_thumbnail(url=member.display_avatar.url)

        await ctx.send(embed=embed)

    # ============================
    # +joinage @membre
    # ============================
    @commands.command()
    async def joinage(self, ctx, member: discord.Member = None):
        member = member or ctx.author

        join_date = member.joined_at
        days = (datetime.utcnow() - join_date).days

        embed = discord.Embed(
            title=f"📥 Ancienneté serveur — {member.name}",
            description=f"{member.mention} est sur le serveur depuis **{days} jours**.",
            color=0x2ecc71
        )

        embed.add_field(name="Arrivé le", value=join_date.strftime("%d/%m/%Y"), inline=False)
        await ctx.send(embed=embed)

    # ============================
    # +accountage @membre
    # ============================
    @commands.command()
    async def accountage(self, ctx, member: discord.Member = None):
        member = member or ctx.author

        creation = member.created_at
        days = (datetime.utcnow() - creation).days

        embed = discord.Embed(
            title=f"📅 Ancienneté du compte — {member.name}",
            description=f"Compte créé il y a **{days} jours**.",
            color=0x9b59b6
        )

        embed.add_field(name="Créé le", value=creation.strftime("%d/%m/%Y"), inline=False)
        await ctx.send(embed=embed)

    # ============================
    # +nick @membre nouveau_pseudo
    # ============================
    @commands.command()
    @has_perm(3)
    async def nick(self, ctx, member: discord.Member, *, new_nick: str):

        ok, msg = can_act(ctx.author, member, required_level=3)
        if not ok:
            return await ctx.send(msg)

        try:
            await member.edit(nick=new_nick)
            await ctx.send(f"✏️ Pseudo de {member.mention} changé en **{new_nick}**.")
        except Exception:
            await ctx.send("❌ Impossible de changer le pseudo (permissions Discord).")


async def setup(bot):
    await bot.add_cog(MembersInfoCog(bot))
