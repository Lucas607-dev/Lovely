# ============================
# cog_scan.py — Version PRO
# ============================

import discord
from discord.ext import commands, tasks
from permissions import has_perm, is_protected, get_member_perm_level
from config import (
    SCAN_CATEGORY_NAME,
    SCAN_CHANNEL_NAME,
    STAFF_SCAN_ROLE,
    ABSENT_ROLE,
    PERM_ROLES,
    SCAN_INTERVAL_DAYS,
)
from utils import create_embed
import json
import os
from datetime import datetime


SCAN_FILE = "data/scan.json"


# ============================
# JSON sécurisé
# ============================
def load_scan():
    if not os.path.exists(SCAN_FILE):
        return {}
    try:
        with open(SCAN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_scan(data):
    with open(SCAN_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


class ScanCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.scan_loop.start()

    # ============================
    # +setscan — création du salon
    # ============================
    @commands.command()
    @has_perm(11)
    async def setscan(self, ctx):
        guild = ctx.guild

        category = discord.utils.get(guild.categories, name=SCAN_CATEGORY_NAME)
        if not category:
            category = await guild.create_category(SCAN_CATEGORY_NAME)

        channel = discord.utils.get(guild.channels, name=SCAN_CHANNEL_NAME)
        if not channel:
            channel = await guild.create_text_channel(SCAN_CHANNEL_NAME, category=category)

        embed = create_embed(
            title="📊 Scan automatique configuré",
            description="Le système de scan staff est maintenant actif.",
            color=0x2ecc71,
        )
        await ctx.send(embed=embed)

    # ============================
    # Comptage messages
    # ============================
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return

        staff_role = discord.utils.get(message.guild.roles, name=STAFF_SCAN_ROLE)
        if not staff_role or staff_role not in message.author.roles:
            return

        scan = load_scan()
        user_id = str(message.author.id)

        if user_id not in scan:
            scan[user_id] = {"messages": 0, "vocal": 0, "start": None}

        scan[user_id]["messages"] += 1
        save_scan(scan)

    # ============================
    # Comptage vocal
    # ============================
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member.bot or not member.guild:
            return

        staff_role = discord.utils.get(member.guild.roles, name=STAFF_SCAN_ROLE)
        if not staff_role or staff_role not in member.roles:
            return

        scan = load_scan()
        user_id = str(member.id)

        if user_id not in scan:
            scan[user_id] = {"messages": 0, "vocal": 0, "start": None}

        # Début vocal
        if before.channel is None and after.channel is not None:
            scan[user_id]["start"] = datetime.utcnow().timestamp()

        # Fin vocal
        if before.channel is not None and after.channel is None:
            start = scan[user_id].get("start")
            if start:
                duration = datetime.utcnow().timestamp() - start
                scan[user_id]["vocal"] += duration
                scan[user_id]["start"] = None

        save_scan(scan)

    # ============================
    # Boucle automatique (tous les jours)
    # ============================
    @tasks.loop(hours=24)
    async def scan_loop(self):
        now = datetime.utcnow()

        if SCAN_INTERVAL_DAYS <= 0:
            return

        # Scan tous les X jours
        if now.day % SCAN_INTERVAL_DAYS != 0:
            return

        for guild in self.bot.guilds:
            await self.run_scan(guild)

    # ============================
    # Scan complet
    # ============================
    async def run_scan(self, guild):
        scan_channel = discord.utils.get(guild.channels, name=SCAN_CHANNEL_NAME)
        staff_role = discord.utils.get(guild.roles, name=STAFF_SCAN_ROLE)
        absent_role = discord.utils.get(guild.roles, name=ABSENT_ROLE)

        if not staff_role:
            return

        scan = load_scan()

        # Sécurité anti-derank massif
        if not scan:
            embed = create_embed(
                title="⚠️ Scan annulé",
                description="Le fichier de scan est vide ou corrompu.\nAucun derank n'a été effectué.",
                color=0xe74c3c,
            )
            if scan_channel:
                await scan_channel.send(embed=embed)
            return

        embed = create_embed(
            title="📊 Résultats du Scan Staff",
            color=0x3498db,
        )

        for member in staff_role.members:
            user_id = str(member.id)

            # Protégé → ignoré
            if is_protected(member):
                embed.add_field(
                    name=member.name,
                    value="🛡️ Rôle protégé — Ignoré",
                    inline=False,
                )
                continue

            # Perm 11 → ignoré
            if get_member_perm_level(member) == 11:
                embed.add_field(
                    name=member.name,
                    value="👑 Perm 11 — Ignoré",
                    inline=False,
                )
                continue

            # Absent → ignoré
            if absent_role and absent_role in member.roles:
                embed.add_field(
                    name=member.name,
                    value="🚫 Absent — Ignoré",
                    inline=False,
                )
                continue

            # Pas dans le fichier → inactif
            if user_id not in scan:
                embed.add_field(
                    name=member.name,
                    value="❌ Aucun message / vocal — DERANK",
                    inline=False,
                )
                await self.derank_member(member)
                continue

            messages = scan[user_id].get("messages", 0)
            vocal_hours = round(scan[user_id].get("vocal", 0) / 3600, 2)

            if messages < 300 and vocal_hours < 1:
                embed.add_field(
                    name=member.name,
                    value=f"❌ Inactif — {messages} messages, {vocal_hours}h — DERANK",
                    inline=False,
                )
                await self.derank_member(member)
            else:
                embed.add_field(
                    name=member.name,
                    value=f"✅ Actif — {messages} messages, {vocal_hours}h — RANK UP",
                    inline=False,
                )
                await self.rank_member(member)

        save_scan({})

        if scan_channel:
            await scan_channel.send(embed=embed)

    # ============================
    # Rank automatique
    # ============================
    async def rank_member(self, member):
        current = get_member_perm_level(member)
        if current >= 11:
            return

        new_level = current + 1
        new_role = discord.utils.get(member.guild.roles, name=PERM_ROLES[new_level])

        if not new_role:
            return

        # Retirer anciens rôles Perm
        for lvl, name in PERM_ROLES.items():
            role = discord.utils.get(member.guild.roles, name=name)
            if role and role in member.roles:
                await member.remove_roles(role)

        await member.add_roles(new_role)

    # ============================
    # Derank automatique
    # ============================
    async def derank_member(self, member):
        if is_protected(member):
            return

        if get_member_perm_level(member) == 11:
            return

        role_perm1 = discord.utils.get(member.guild.roles, name=PERM_ROLES[1])

        for lvl, name in PERM_ROLES.items():
            role = discord.utils.get(member.guild.roles, name=name)
            if role and role in member.roles:
                await member.remove_roles(role)

        if role_perm1:
            await member.add_roles(role_perm1)


async def setup(bot):
    await bot.add_cog(ScanCog(bot))
