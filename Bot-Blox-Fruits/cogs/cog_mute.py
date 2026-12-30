# ============================
# cog_mute.py — Version PRO
# ============================

import discord
from discord.ext import commands, tasks
from permissions import has_perm, can_act
from config import SANCTIONS_CHANNEL_NAME
from utils import send_dm
import json
import os
from datetime import datetime, timedelta


MUTE_FILE = "data/mutes.json"


class MuteCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.mutes = self.load_mutes()
        self.check_mutes.start()

    # ============================
    # Charger les mutes (anti-crash)
    # ============================
    def load_mutes(self):
        if not os.path.exists(MUTE_FILE):
            return {}

        try:
            with open(MUTE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    # ============================
    # Sauvegarder les mutes
    # ============================
    def save_mutes(self):
        with open(MUTE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.mutes, f, indent=4)

    # ============================
    # +tempmute @membre durée raison
    # ============================
    @commands.command()
    @has_perm(4)
    async def tempmute(self, ctx, member: discord.Member, duration: int, *, reason: str):

        ok, msg = can_act(ctx.author, member, required_level=4)
        if not ok:
            return await ctx.send(msg)

        mute_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if not mute_role:
            mute_role = await ctx.guild.create_role(name="Muted")

        await member.add_roles(mute_role)

        end_time = datetime.utcnow() + timedelta(minutes=duration)

        self.mutes[str(member.id)] = {
            "end": end_time.timestamp(),
            "reason": reason,
            "staff": ctx.author.id
        }
        self.save_mutes()

        await send_dm(member, f"🔇 Tu as été mute pendant **{duration} minutes**.\nRaison : **{reason}**")
        await ctx.send(f"🔇 {member.mention} a été mute pour **{duration} minutes**.")

        sanctions_channel = discord.utils.get(ctx.guild.channels, name=SANCTIONS_CHANNEL_NAME)
        if sanctions_channel:
            embed = discord.Embed(
                title="🔇 Mute temporaire",
                color=0xe67e22
            )
            embed.add_field(name="Membre", value=f"{member} ({member.id})")
            embed.add_field(name="Durée", value=f"{duration} minutes")
            embed.add_field(name="Raison", value=reason)
            embed.add_field(name="Staff", value=ctx.author.mention)
            await sanctions_channel.send(embed=embed)

    # ============================
    # +shadowmute @membre raison
    # ============================
    @commands.command()
    @has_perm(6)
    async def shadowmute(self, ctx, member: discord.Member, *, reason: str):

        ok, msg = can_act(ctx.author, member, required_level=6)
        if not ok:
            return await ctx.send(msg)

        mute_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if not mute_role:
            mute_role = await ctx.guild.create_role(name="Muted")

        await member.add_roles(mute_role)

        self.mutes[str(member.id)] = {
            "end": None,
            "reason": reason,
            "staff": ctx.author.id
        }
        self.save_mutes()

        await ctx.send(f"👤 {member.mention} a été **shadowmute** (sans DM).")

    # ============================
    # +unmute @membre
    # ============================
    @commands.command()
    @has_perm(6)
    async def unmute(self, ctx, member: discord.Member):

        if str(member.id) not in self.mutes:
            return await ctx.send("❌ Ce membre n'est pas mute.")

        mute_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if mute_role in member.roles:
            await member.remove_roles(mute_role)

        del self.mutes[str(member.id)]
        self.save_mutes()

        await ctx.send(f"🔊 {member.mention} a été unmute.")
        await send_dm(member, "🔊 Tu as été unmute.")

    # ============================
    # +mutelist — liste des mutes
    # ============================
    @commands.command()
    async def mutelist(self, ctx):

        if not self.mutes:
            return await ctx.send("📄 Aucun membre mute.")

        embed = discord.Embed(
            title="📄 Liste des mutes",
            color=0x3498db
        )

        for user_id, data in self.mutes.items():
            member = ctx.guild.get_member(int(user_id))
            if not member:
                continue

            end = data["end"]
            reason = data["reason"]

            if end:
                remaining = round((end - datetime.utcnow().timestamp()) / 60)
                embed.add_field(
                    name=member.name,
                    value=f"⏳ {remaining} min restants\nRaison : {reason}",
                    inline=False
                )
            else:
                embed.add_field(
                    name=member.name,
                    value=f"👤 Shadowmute\nRaison : {reason}",
                    inline=False
                )

        await ctx.send(embed=embed)

    # ============================
    # Tâche automatique : dé-mute
    # ============================
    @tasks.loop(seconds=30)
    async def check_mutes(self):
        now = datetime.utcnow().timestamp()

        to_unmute = []

        for user_id, data in self.mutes.items():
            end = data["end"]
            if end and now >= end:
                to_unmute.append(user_id)

        for user_id in to_unmute:
            guild = self.bot.get_guild(self.bot.guild_id)
            if not guild:
                continue

            member = guild.get_member(int(user_id))
            if not member:
                continue

            mute_role = discord.utils.get(guild.roles, name="Muted")
            if mute_role in member.roles:
                await member.remove_roles(mute_role)

            del self.mutes[user_id]
            self.save_mutes()

            await send_dm(member, "🔊 Ton mute est terminé.")

    @check_mutes.before_loop
    async def before_check(self):
        await self.bot.wait_until_ready()


async def setup(bot):
    await bot.add_cog(MuteCog(bot))
