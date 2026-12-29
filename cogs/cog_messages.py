# ============================
# cog_messages.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import has_perm, can_act


BLOCKED_CHANNELS = ["section"]  # Salons où les commandes sont interdites


class MessagesCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ============================
    # Vérification salon bloqué
    # ============================
    def is_blocked(self, ctx):
        return ctx.channel.name in BLOCKED_CHANNELS

    # ============================
    # +clear nombre
    # ============================
    @commands.command()
    @has_perm(4)
    async def clear(self, ctx, amount: int):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        if amount < 1 or amount > 500:
            return await ctx.send("❌ Le nombre doit être entre **1 et 500**.")

        deleted = await ctx.channel.purge(limit=amount + 1)
        await ctx.send(f"🧹 **{len(deleted) - 1} messages** supprimés.", delete_after=5)

    # ============================
    # +clearmember @membre nombre
    # ============================
    @commands.command()
    @has_perm(6)
    async def clearmember(self, ctx, member: discord.Member, amount: int):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        if amount < 1 or amount > 500:
            return await ctx.send("❌ Le nombre doit être entre **1 et 500**.")

        def check(msg):
            return msg.author.id == member.id

        deleted = await ctx.channel.purge(limit=amount + 1, check=check)
        await ctx.send(f"🧹 **{len(deleted)} messages** de {member.mention} supprimés.", delete_after=5)

    # ============================
    # +purgecontains mot nombre
    # ============================
    @commands.command()
    @has_perm(7)
    async def purgecontains(self, ctx, word: str, amount: int):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        if amount < 1 or amount > 500:
            return await ctx.send("❌ Le nombre doit être entre **1 et 500**.")

        def check(msg):
            return word.lower() in msg.content.lower()

        deleted = await ctx.channel.purge(limit=amount + 1, check=check)
        await ctx.send(f"🧹 **{len(deleted)} messages** contenant `{word}` supprimés.", delete_after=5)

    # ============================
    # +purgeimages nombre
    # ============================
    @commands.command()
    @has_perm(7)
    async def purgeimages(self, ctx, amount: int):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        if amount < 1 or amount > 500:
            return await ctx.send("❌ Le nombre doit être entre **1 et 500**.")

        def check(msg):
            return msg.attachments

        deleted = await ctx.channel.purge(limit=amount + 1, check=check)
        await ctx.send(f"🧹 **{len(deleted)} images** supprimées.", delete_after=5)

    # ============================
    # +purgebots nombre
    # ============================
    @commands.command()
    @has_perm(7)
    async def purgebots(self, ctx, amount: int):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        if amount < 1 or amount > 500:
            return await ctx.send("❌ Le nombre doit être entre **1 et 500**.")

        def check(msg):
            return msg.author.bot

        deleted = await ctx.channel.purge(limit=amount + 1, check=check)
        await ctx.send(f"🤖 **{len(deleted)} messages de bots** supprimés.", delete_after=5)


async def setup(bot):
    await bot.add_cog(MessagesCog(bot))
