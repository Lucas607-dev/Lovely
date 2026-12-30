# ============================
# cog_setupall.py — Version PRO corrigée
# ============================

import discord
from discord.ext import commands

from permissions import get_member_perm_level
from config import (
    PERM_ROLES,
    PROTECTED_ROLES,
    ABSENT_ROLE,
    STAFF_SCAN_ROLE,
    LOGS_CATEGORY_NAME,
    LOGS_CHANNELS,
    TRIBUNAL_CATEGORY_NAME,
    TRIBUNAL_CHANNEL_NAME,
    SANCTIONS_CHANNEL_NAME,
    SCAN_CATEGORY_NAME,
    SCAN_CHANNEL_NAME,
)


# ============================
# Accès à -setupall
# ============================
async def setupall_access(ctx: commands.Context) -> bool:
    """Autorise le propriétaire du serveur ou un membre de niveau 11+."""
    if ctx.guild is None:
        return False

    # Le propriétaire du serveur peut effectuer la configuration initiale,
    # même si les rôles Perm n'ont pas encore été créés.
    if ctx.author.id == ctx.guild.owner_id:
        return True

    # Les membres ayant déjà le niveau 11 conservent leur accès.
    perm_level = get_member_perm_level(ctx.author)
    return (perm_level or 0) >= 11


class SetupAllCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ============================
    # -setupall — configuration complète
    # ============================
    @commands.command(name="setupall")
    @commands.guild_only()
    @commands.check(setupall_access)
    async def setupall(self, ctx: commands.Context):
        guild = ctx.guild
        if guild is None:  # Sécurité supplémentaire pour le typage et le runtime.
            return

        bot_member = guild.me
        if bot_member is None:
            return await ctx.send("❌ Impossible de récupérer le membre du bot sur ce serveur.")

        if not bot_member.guild_permissions.manage_roles:
            return await ctx.send("❌ Je n'ai pas la permission **Gérer les rôles**.")

        if not bot_member.guild_permissions.manage_channels:
            return await ctx.send("❌ Je n'ai pas la permission **Gérer les salons**.")

        created_roles = []
        created_channels = []
        created_categories = []

        try:
            # ============================
            # Création des rôles Perm
            # ============================
            for role_name in PERM_ROLES.values():
                role = discord.utils.get(guild.roles, name=role_name)
                if role is None:
                    role = await guild.create_role(
                        name=role_name,
                        reason="Configuration initiale du bot"
                    )
                    created_roles.append(role)

            # ============================
            # Rôles protégés
            # ============================
            for role_name in PROTECTED_ROLES:
                role = discord.utils.get(guild.roles, name=role_name)
                if role is None:
                    role = await guild.create_role(
                        name=role_name,
                        reason="Configuration initiale du bot"
                    )
                    created_roles.append(role)

            # ============================
            # Rôle Absent
            # ============================
            role_abs = discord.utils.get(guild.roles, name=ABSENT_ROLE)
            if role_abs is None:
                role_abs = await guild.create_role(
                    name=ABSENT_ROLE,
                    reason="Configuration initiale du bot"
                )
                created_roles.append(role_abs)

            # ============================
            # Rôle Staff Scan
            # ============================
            role_scan = discord.utils.get(guild.roles, name=STAFF_SCAN_ROLE)
            if role_scan is None:
                role_scan = await guild.create_role(
                    name=STAFF_SCAN_ROLE,
                    reason="Configuration initiale du bot"
                )
                created_roles.append(role_scan)

            # ============================
            # Catégorie Logs
            # ============================
            logs_category = discord.utils.get(
                guild.categories,
                name=LOGS_CATEGORY_NAME
            )
            if logs_category is None:
                logs_category = await guild.create_category(
                    LOGS_CATEGORY_NAME,
                    reason="Configuration initiale du bot"
                )
                created_categories.append(logs_category)

            for channel_name in LOGS_CHANNELS.values():
                channel = discord.utils.get(guild.text_channels, name=channel_name)
                if channel is None:
                    channel = await guild.create_text_channel(
                        channel_name,
                        category=logs_category,
                        reason="Configuration initiale du bot"
                    )
                    created_channels.append(channel)

            # ============================
            # Catégorie Tribunal
            # ============================
            tribunal_category = discord.utils.get(
                guild.categories,
                name=TRIBUNAL_CATEGORY_NAME
            )
            if tribunal_category is None:
                tribunal_category = await guild.create_category(
                    TRIBUNAL_CATEGORY_NAME,
                    reason="Configuration initiale du bot"
                )
                created_categories.append(tribunal_category)

            tribunal_channel = discord.utils.get(
                guild.text_channels,
                name=TRIBUNAL_CHANNEL_NAME
            )
            if tribunal_channel is None:
                tribunal_channel = await guild.create_text_channel(
                    TRIBUNAL_CHANNEL_NAME,
                    category=tribunal_category,
                    reason="Configuration initiale du bot"
                )
                created_channels.append(tribunal_channel)

            # ============================
            # Salon Sanctions
            # ============================
            sanctions_channel = discord.utils.get(
                guild.text_channels,
                name=SANCTIONS_CHANNEL_NAME
            )
            if sanctions_channel is None:
                sanctions_channel = await guild.create_text_channel(
                    SANCTIONS_CHANNEL_NAME,
                    reason="Configuration initiale du bot"
                )
                created_channels.append(sanctions_channel)

            # ============================
            # Catégorie Scan
            # ============================
            scan_category = discord.utils.get(
                guild.categories,
                name=SCAN_CATEGORY_NAME
            )
            if scan_category is None:
                scan_category = await guild.create_category(
                    SCAN_CATEGORY_NAME,
                    reason="Configuration initiale du bot"
                )
                created_categories.append(scan_category)

            scan_channel = discord.utils.get(
                guild.text_channels,
                name=SCAN_CHANNEL_NAME
            )
            if scan_channel is None:
                scan_channel = await guild.create_text_channel(
                    SCAN_CHANNEL_NAME,
                    category=scan_category,
                    reason="Configuration initiale du bot"
                )
                created_channels.append(scan_channel)

        except discord.Forbidden:
            return await ctx.send(
                "❌ Discord refuse une opération. Vérifie mes permissions **Gérer les rôles** "
                "et **Gérer les salons**, ainsi que la hiérarchie de mes rôles."
            )
        except discord.HTTPException as error:
            print(f"[SETUPALL] Erreur Discord : {error!r}")
            return await ctx.send(
                "❌ Discord a refusé une opération pendant la configuration. "
                "Consulte le terminal pour le détail."
            )

        # ============================
        # Résumé final
        # ============================
        embed = discord.Embed(
            title="⚙️ Configuration terminée",
            description="Les rôles, catégories et salons système manquants ont été créés.",
            color=discord.Color.green()
        )

        embed.add_field(
            name=f"🎭 Rôles créés ({len(created_roles)})",
            value="\n".join(f"• {role.name}" for role in created_roles)
            or "Aucun — ils existaient déjà.",
            inline=False
        )
        embed.add_field(
            name=f"📁 Catégories créées ({len(created_categories)})",
            value="\n".join(f"• {category.name}" for category in created_categories)
            or "Aucune — elles existaient déjà.",
            inline=False
        )
        embed.add_field(
            name=f"💬 Salons créés ({len(created_channels)})",
            value="\n".join(channel.mention for channel in created_channels)
            or "Aucun — ils existaient déjà.",
            inline=False
        )

        await ctx.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(SetupAllCog(bot))
