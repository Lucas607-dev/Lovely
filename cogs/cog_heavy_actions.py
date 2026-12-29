# ============================
# cog_heavy_actions.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import has_perm, can_act, is_protected, get_member_perm_level
from config import SANCTIONS_CHANNEL_NAME
from utils import send_dm


class HeavyActionsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ============================
    # +ban @membre raison — COOLDOWN 2h
    # ============================
    @commands.command()
    @commands.cooldown(1, 7200, commands.BucketType.guild)
    @has_perm(8)
    async def ban(self, ctx, member: discord.Member, *, reason: str):

        # Vérifications hiérarchie staff
        ok, msg = can_act(ctx.author, member, required_level=8)
        if not ok:
            return await ctx.send(msg)

        # Vérification hiérarchie Discord
        if member.top_role >= ctx.guild.me.top_role:
            return await ctx.send("❌ Je ne peux pas bannir ce membre (hiérarchie Discord).")

        # Vérification Tribunal
        tribunal = self.bot.get_cog("TribunalCog")
        if tribunal is None:
            return await ctx.send("❌ Le Tribunal n'est pas configuré. Utilise **+settribunal**.")

        await tribunal.create_ban_request(ctx, member, reason)

    # ============================
    # +bl @membre raison — COOLDOWN 4h
    # ============================
    @commands.command()
    @commands.cooldown(1, 3600, commands.BucketType.guild)
    @has_perm(9)
    async def bl(self, ctx, member: discord.Member, *, reason: str):

        ok, msg = can_act(ctx.author, member, required_level=9)
        if not ok:
            return await ctx.send(msg)

        if not ctx.guild.me.guild_permissions.manage_roles:
            return await ctx.send("❌ Je n'ai pas la permission de gérer les rôles.")

        # Vérification hiérarchie Discord
        if member.top_role >= ctx.guild.me.top_role:
            return await ctx.send("❌ Je ne peux pas blacklist ce membre (hiérarchie Discord).")

        # Rôle blacklist
        bl_role = discord.utils.get(ctx.guild.roles, name="Blacklist")
        if not bl_role:
            bl_role = await ctx.guild.create_role(name="Blacklist")

        await member.add_roles(bl_role)

        await send_dm(member, f"🚫 Tu as été blacklist.\nRaison : **{reason}**")
        await ctx.send(f"🚫 {member.mention} a été blacklist.")

    # ============================
    # +scam @membre — COOLDOWN 4h
    # ============================
    @commands.command()
    @commands.cooldown(1, 3600, commands.BucketType.guild)
    @has_perm(8)
    async def scam(self, ctx, member: discord.Member):

        ok, msg = can_act(ctx.author, member, required_level=8)
        if not ok:
            return await ctx.send(msg)

        embed = discord.Embed(
            title="⚠️ Compte à risque",
            description=f"{member.mention} a été marqué comme **compte à risque**.",
            color=0xf1c40f
        )
        embed.add_field(name="Staff", value=ctx.author.mention, inline=False)

        sanctions_channel = discord.utils.get(ctx.guild.channels, name=SANCTIONS_CHANNEL_NAME)
        if sanctions_channel:
            await sanctions_channel.send(embed=embed)

        await send_dm(member, "⚠️ Ton compte a été marqué comme **à risque** (scam).")
        await ctx.send(f"⚠️ {member.mention} est maintenant marqué comme compte à risque.")


async def setup(bot):
    await bot.add_cog(HeavyActionsCog(bot))
