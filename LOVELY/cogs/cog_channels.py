# ============================
# cog_channels.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import has_perm
from config import SANCTIONS_CHANNEL_NAME


class ChannelsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ============================
    # Salons protégés
    # ============================
    BLOCKED_CHANNELS = ["section", SANCTIONS_CHANNEL_NAME]

    def is_blocked(self, ctx):
        """
        Retourne True si le salon est protégé ou interdit.
        """
        return ctx.channel.name in self.BLOCKED_CHANNELS

    # ============================
    # +lock — verrouiller le salon
    # ============================
    @commands.command()
    @has_perm(7)
    async def lock(self, ctx):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)
        await ctx.send("🔒 Salon verrouillé.")

    # ============================
    # +unlock — déverrouiller le salon
    # ============================
    @commands.command()
    @has_perm(7)
    async def unlock(self, ctx):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)
        await ctx.send("🔓 Salon déverrouillé.")

    # ============================
    # +renew — recréer le salon (cooldown 5 min)
    # ============================
    @commands.command()
    @commands.cooldown(1, 300, commands.BucketType.channel)
    @has_perm(8)
    async def renew(self, ctx):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible de renew ce salon protégé.")

        old = ctx.channel
        new = await old.clone(reason="Renew du salon")
        await new.edit(position=old.position)
        await old.delete()

        await new.send("🔄 Salon recréé.")

    # ============================
    # +slowmode durée
    # ============================
    @commands.command()
    @has_perm(9)
    async def slowmode(self, ctx, seconds: int):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        if not 0 <= seconds <= 21600:
            return await ctx.send("❌ Le slowmode doit être entre 0 et 21600 secondes.")

        await ctx.channel.edit(slowmode_delay=seconds)
        await ctx.send(f"🐌 Slowmode défini sur **{seconds} secondes**.")

    # ============================
    # +hide — cacher le salon
    # ============================
    @commands.command()
    @has_perm(9)
    async def hide(self, ctx):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        await ctx.channel.set_permissions(ctx.guild.default_role, view_channel=False)
        await ctx.send("🙈 Salon caché pour everyone.")

    # ============================
    # +show — rendre visible
    # ============================
    @commands.command()
    @has_perm(9)
    async def show(self, ctx):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        await ctx.channel.set_permissions(ctx.guild.default_role, view_channel=True)
        await ctx.send("👀 Salon visible pour everyone.")

    # ============================
    # +clone — cloner le salon (cooldown 5 min)
    # ============================
    @commands.command()
    @commands.cooldown(1, 300, commands.BucketType.channel)
    @has_perm(10)
    async def clone(self, ctx):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        new = await ctx.channel.clone()
        await new.edit(position=ctx.channel.position + 1)
        await ctx.send(f"📑 Salon cloné : {new.mention}")

    # ============================
    # +nsfw on/off
    # ============================
    @commands.command()
    @has_perm(8)
    async def nsfw(self, ctx, mode: str):

        if self.is_blocked(ctx):
            return await ctx.send("❌ Impossible d'utiliser cette commande dans ce salon.")

        mode = mode.lower()

        if mode not in ("on", "off"):
            return await ctx.send("❌ Utilise : `+nsfw on` ou `+nsfw off`.")

        await ctx.channel.edit(nsfw=(mode == "on"))
        await ctx.send(f"🔞 Mode NSFW : **{mode.upper()}**")

    # ============================
    # +lockall — verrouiller tout le serveur (cooldown 4h)
    # ============================
    @commands.command()
    @commands.cooldown(1, 14400, commands.BucketType.guild)
    @has_perm(10)
    async def lockall(self, ctx):

        for channel in ctx.guild.channels:
            if isinstance(channel, discord.TextChannel):
                if channel.name not in self.BLOCKED_CHANNELS:
                    await channel.set_permissions(ctx.guild.default_role, send_messages=False)

        await ctx.send("🔒 Tous les salons ont été verrouillés (sauf protégés).")

    # ============================
    # +unlockall — déverrouiller tout le serveur (cooldown 4h)
    # ============================
    @commands.command()
    @commands.cooldown(1, 14400, commands.BucketType.guild)
    @has_perm(10)
    async def unlockall(self, ctx):

        for channel in ctx.guild.channels:
            if isinstance(channel, discord.TextChannel):
                if channel.name not in self.BLOCKED_CHANNELS:
                    await channel.set_permissions(ctx.guild.default_role, send_messages=True)

        await ctx.send("🔓 Tous les salons ont été déverrouillés (sauf protégés).")


async def setup(bot):
    await bot.add_cog(ChannelsCog(bot))
