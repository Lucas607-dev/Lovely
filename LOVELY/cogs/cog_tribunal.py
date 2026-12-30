# ============================
# cog_tribunal.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import perm_11_only, is_protected, get_member_perm_level, can_act
from config import TRIBUNAL_CATEGORY_NAME, TRIBUNAL_CHANNEL_NAME
from utils import send_dm
import datetime


class TribunalCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ============================
    # Création d'une demande de ban
    # ============================
    async def create_ban_request(self, ctx, member, reason):

        tribunal_channel = discord.utils.get(ctx.guild.channels, name=TRIBUNAL_CHANNEL_NAME)
        if not tribunal_channel:
            return await ctx.send("❌ Le Tribunal n'est pas configuré. Utilise **+settribunal**.")

        embed = discord.Embed(
            title="⚖️ Demande de bannissement",
            color=0xe74c3c,
            timestamp=datetime.datetime.utcnow()
        )

        embed.add_field(name="Membre", value=f"{member} ({member.id})", inline=False)
        embed.add_field(name="Raison", value=reason, inline=False)
        embed.add_field(name="Staff demandeur", value=ctx.author.mention, inline=False)

        embed.set_footer(text="Un Perm 11 ou un Juge doit valider ou refuser cette demande.")

        msg = await tribunal_channel.send(embed=embed)
        await msg.add_reaction("✅")
        await msg.add_reaction("❌")

        await ctx.send(f"⚖️ Demande de ban envoyée au {tribunal_channel} pour {member.mention}.")

    # ============================
    # Validation / refus via réactions
    # ============================
    @commands.Cog.listener()
    async def on_reaction_add(self, reaction, user):

        if user.bot:
            return

        channel = reaction.message.channel
        guild = reaction.message.guild

        # Vérification du salon Tribunal
        if channel.name != TRIBUNAL_CHANNEL_NAME:
            return

        # Vérification Perm 11
        if get_member_perm_level(user) != 11:
            return

        # Vérification embed
        if not reaction.message.embeds:
            return

        embed = reaction.message.embeds[0]
        if embed.title != "⚖️ Demande de bannissement":
            return

        # Récupération des infos
        fields = embed.fields
        member_info = fields[0].value
        reason = fields[1].value

        member_id = int(member_info.split("(")[1].split(")")[0])
        member = guild.get_member(member_id)

        if not member:
            return

        # ============================
        # Validation du ban
        # ============================
        if reaction.emoji == "✅":

            # Vérification hiérarchie Discord
            if member.top_role >= guild.me.top_role:
                return await channel.send("❌ Impossible de bannir ce membre (hiérarchie Discord).")

            try:
                await send_dm(member, f"⛔ Tu as été **banni** du serveur.\nRaison : **{reason}**")
            except:
                pass

            await guild.ban(member, reason=reason)
            await channel.send(f"⛔ {member.mention} a été **banni** par décision du Tribunal.")

        # ============================
        # Refus du ban
        # ============================
        elif reaction.emoji == "❌":
            await channel.send(f"❌ La demande de ban pour {member.mention} a été **refusée** par le Tribunal.")

        # Nettoyage des réactions pour éviter les doublons
        try:
            await reaction.message.clear_reactions()
        except:
            pass


async def setup(bot):
    await bot.add_cog(TribunalCog(bot))
