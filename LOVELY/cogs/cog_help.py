# ============================
# cog_help.py — Version PRO
# ============================

import discord
from discord.ext import commands
from permissions import get_member_perm_level
from config import PREFIX


class HelpCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        # ============================
        # Commandes par permission
        # ============================
        self.commands_by_perm = {
            1: ["avatar", "banner", "serverinfo", "membercount", "rolelist", "emojis", "boosters", "poll", "permissions", "8ball", "coinflip", "rps", "choose", "hug", "rate", "help", "helpall", "joinage", "accountage", "whois", "mutelist", "abs"],
            2: ["roleinfo", "rolecount", "warn"],
            3: ["nick"],
            4: ["delwarn", "tempmute", "clear"],
            5: ["say", "delsanction", "addrole", "delrole"],
            6: ["shadowmute", "unmute", "sanctionlist", "clearmember"],
            7: ["kick", "announce", "lock", "purgecontains", "purgeimages", "purgebots", "kick", "rank", "derank"],
            8: ["unban", "ban", "renew", "scam", "nsfw"],
            9: ["unlock", "bl", "slowmode", "hide", "show"],
            10: ["stats", "topmessages", "compare", "history", "topvocal", "audit", "clone", "lockall", "unlockall"],
            11: ["setupall", "logsset", "settribunal", "setsanctions", "setscan", "roleall", "roleremoveall"],
        }

        # ============================
        # Catégories PRO (sans tickets)
        # ============================
        self.categories = {
            "📚 Aide": ["help", "helpall"],
            "🎉 Communauté & fun": ["avatar", "banner", "serverinfo", "membercount", "rolelist", "emojis", "boosters", "poll", "permissions", "8ball", "coinflip", "rps", "choose", "hug", "rate"],
            "📢 Communication": ["say", "announce"],
            "🎭 Rôles": ["addrole", "delrole", "rank", "derank", "roleinfo", "roleall", "roleremoveall", "rolecount"],
            "⚠️ Sanctions": ["warn", "delwarn", "delsanction", "sanctionlist", "kick", "unban"],
            "🔇 Mute": ["tempmute", "unmute", "mutelist", "shadowmute"],
            "🔨 Actions lourdes": ["ban", "bl", "scam"],
            "🧹 Messages": ["clear", "clearmember", "purgecontains", "purgeimages", "purgebots"],
            "🏠 Salons": ["lock", "unlock", "renew", "slowmode", "hide", "show", "clone", "nsfw", "lockall", "unlockall"],
            "👤 Infos membres": ["nick", "joinage", "accountage", "whois"],
            "📊 Statistiques": ["stats", "topmessages", "topvocal"],
            "🛑 Absence": ["abs"],
            "🧠 Analyse": ["compare", "history", "audit"],
            "📑 Logs": ["logsset"],
            "⚖️ Tribunal": ["settribunal"],
            "🧾 Sanctions (salon)": ["setsanctions"],
            "📊 Scan automatique": ["setscan"],
            "⚙️ Setup complet": ["setupall"],
        }

    # ============================
    # +help — commandes accessibles
    # ============================
    @commands.command()
    async def help(self, ctx):
        perm = get_member_perm_level(ctx.author)

        embed = discord.Embed(
            title="📘 Aide — Commandes disponibles",
            description=f"Voici les commandes que tu peux utiliser (Perm {perm})",
            color=0x3498db
        )

        allowed_cmds = self.get_allowed_commands(perm)

        for category, cmds in self.categories.items():
            visible = [c for c in cmds if c in allowed_cmds]
            if visible:
                embed.add_field(
                    name=category,
                    value="\n".join(f"`{PREFIX}{c}`" for c in visible),
                    inline=False
                )

        await ctx.send(embed=embed)

    # ============================
    # +helpall — toutes les commandes
    # ============================
    @commands.command()
    async def helpall(self, ctx):
        perm = get_member_perm_level(ctx.author)

        embed = discord.Embed(
            title="📘 Aide complète — Toutes les commandes",
            description="🔓 = accessible | 🔒 = verrouillé",
            color=0x2ecc71
        )

        allowed_cmds = self.get_allowed_commands(perm)

        for category, cmds in self.categories.items():
            lines = [
                f"{'🔓' if c in allowed_cmds else '🔒'} `{PREFIX}{c}`"
                for c in cmds
            ]

            embed.add_field(
                name=category,
                value="\n".join(lines),
                inline=False
            )

        await ctx.send(embed=embed)

    # ============================
    # Fonction utilitaire
    # ============================
    def get_allowed_commands(self, perm_level):
        allowed = []
        for level, cmds in self.commands_by_perm.items():
            if perm_level >= level:
                allowed.extend(cmds)
        return allowed


async def setup(bot):
    await bot.add_cog(HelpCog(bot))
