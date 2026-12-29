# ============================
# cog_roles.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import has_perm, can_act, is_protected, get_member_perm_level
from config import PERM_ROLES, ABSENT_ROLE
import asyncio


class RolesCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ============================
    # +addrole @membre rôle
    # ============================
    @commands.command()
    @has_perm(5)
    async def addrole(self, ctx, member: discord.Member, role: discord.Role):

        ok, msg = can_act(ctx.author, member, required_level=5)
        if not ok:
            return await ctx.send(msg)

        if role.position >= ctx.guild.me.top_role.position:
            return await ctx.send("❌ Je ne peux pas ajouter ce rôle (hiérarchie Discord).")

        await member.add_roles(role)
        await ctx.send(f"✅ Le rôle **{role.name}** a été ajouté à {member.mention}.")

    # ============================
    # +delrole @membre rôle
    # ============================
    @commands.command()
    @has_perm(5)
    async def delrole(self, ctx, member: discord.Member, role: discord.Role):

        ok, msg = can_act(ctx.author, member, required_level=5)
        if not ok:
            return await ctx.send(msg)

        if role.position >= ctx.guild.me.top_role.position:
            return await ctx.send("❌ Je ne peux pas retirer ce rôle (hiérarchie Discord).")

        await member.remove_roles(role)
        await ctx.send(f"🗑️ Le rôle **{role.name}** a été retiré à {member.mention}.")

    # ============================
    # +rank @membre
    # ============================
    @commands.command()
    @has_perm(7)
    async def rank(self, ctx, member: discord.Member):

        ok, msg = can_act(ctx.author, member, required_level=7)
        if not ok:
            return await ctx.send(msg)

        current = get_member_perm_level(member)
        if current == 11:
            return await ctx.send("❌ Ce membre est déjà Perm 11.")

        new_level = current + 1
        new_role_name = PERM_ROLES[new_level]
        new_role = discord.utils.get(ctx.guild.roles, name=new_role_name)

        if not new_role:
            return await ctx.send("❌ Le rôle Perm n'existe pas.")

        if new_role.position >= ctx.guild.me.top_role.position:
            return await ctx.send("❌ Je ne peux pas attribuer ce rôle (hiérarchie Discord).")

        # Retirer anciens rôles Perm
        for lvl, name in PERM_ROLES.items():
            role = discord.utils.get(ctx.guild.roles, name=name)
            if role and role in member.roles:
                await member.remove_roles(role)

        await member.add_roles(new_role)
        await ctx.send(f"📈 {member.mention} a été promu **{new_role_name}**.")

    # ============================
    # +derank @membre
    # ============================
    @commands.command()
    @has_perm(7)
    async def derank(self, ctx, member: discord.Member):

        ok, msg = can_act(ctx.author, member, required_level=7)
        if not ok:
            return await ctx.send(msg)

        if get_member_perm_level(member) == 11:
            return await ctx.send("❌ Impossible de derank un Perm 11.")

        role_perm1 = discord.utils.get(ctx.guild.roles, name=PERM_ROLES[1])
        if not role_perm1:
            return await ctx.send("❌ Le rôle Perm 1 n'existe pas.")

        if role_perm1.position >= ctx.guild.me.top_role.position:
            return await ctx.send("❌ Je ne peux pas attribuer Perm 1 (hiérarchie Discord).")

        # Retirer tous les rôles Perm
        for lvl, name in PERM_ROLES.items():
            role = discord.utils.get(ctx.guild.roles, name=name)
            if role and role in member.roles:
                await member.remove_roles(role)

        await member.add_roles(role_perm1)
        await ctx.send(f"📉 {member.mention} a été rétrogradé en **Perm 1**.")

    # ============================
    # +roleinfo rôle
    # ============================
    @commands.command()
    @has_perm(2)
    async def roleinfo(self, ctx, role: discord.Role):

        embed = discord.Embed(
            title=f"ℹ️ Informations sur le rôle : {role.name}",
            color=role.color
        )
        embed.add_field(name="ID", value=role.id)
        embed.add_field(name="Membres", value=len(role.members))
        embed.add_field(name="Couleur", value=str(role.color))
        embed.add_field(name="Position", value=role.position)

        await ctx.send(embed=embed)

    # ============================
    # +roleall rôle — COOLDOWN 4h
    # ============================
    @commands.command()
    @commands.cooldown(1, 14400, commands.BucketType.guild)
    @has_perm(11)
    async def roleall(self, ctx, role: discord.Role):

        if role.position >= ctx.guild.me.top_role.position:
            return await ctx.send("❌ Je ne peux pas attribuer ce rôle (hiérarchie Discord).")

        count = 0
        for member in ctx.guild.members:
            try:
                await member.add_roles(role)
            except:
                pass

            count += 1
            if count % 10 == 0:
                await asyncio.sleep(1)

        await ctx.send(f"✅ Le rôle **{role.name}** a été donné à tout le serveur.")

    # ============================
    # +roleremoveall rôle — COOLDOWN 4h
    # ============================
    @commands.command()
    @commands.cooldown(1, 14400, commands.BucketType.guild)
    @has_perm(11)
    async def roleremoveall(self, ctx, role: discord.Role):

        if role.position >= ctx.guild.me.top_role.position:
            return await ctx.send("❌ Je ne peux pas retirer ce rôle (hiérarchie Discord).")

        count = 0
        for member in ctx.guild.members:
            try:
                await member.remove_roles(role)
            except:
                pass

            count += 1
            if count % 10 == 0:
                await asyncio.sleep(1)

        await ctx.send(f"❌ Le rôle **{role.name}** a été retiré à tout le serveur.")

    # ============================
    # +rolecount rôle
    # ============================
    @commands.command()
    @has_perm(2)
    async def rolecount(self, ctx, role: discord.Role):
        await ctx.send(f"📊 **{len(role.members)} membres** possèdent le rôle **{role.name}**.")

    # ============================
    # +abs durée raison
    # ============================
    @commands.command()
    @has_perm(1)
    async def abs(self, ctx, duration: str, *, reason: str = "Aucune raison"):

        member = ctx.author
        role_abs = discord.utils.get(ctx.guild.roles, name=ABSENT_ROLE)

        if not role_abs:
            return await ctx.send("❌ Le rôle d'absence n'existe pas.")

        if role_abs in member.roles:
            return await ctx.send("❌ Tu es déjà marqué comme absent.")

        if role_abs.position >= ctx.guild.me.top_role.position:
            return await ctx.send("❌ Je ne peux pas attribuer ce rôle (hiérarchie Discord).")

        await member.add_roles(role_abs)

        embed = discord.Embed(
            title="🛑 Absence enregistrée",
            description=f"Tu es maintenant marqué comme **absent** pour **{duration}**.",
            color=0xe74c3c
        )
        embed.add_field(name="Raison", value=reason, inline=False)
        embed.set_footer(text="Tu seras ignoré lors du prochain scan automatique.")

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(RolesCog(bot))
