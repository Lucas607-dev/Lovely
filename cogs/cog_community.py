import discord
from discord.ext import commands
from datetime import datetime, timezone
from config import (
    EMBED_COLOR, WELCOME_MESSAGE, GOODBYE_MESSAGE,
    WELCOME_CHANNEL_NAME, GOODBYE_CHANNEL_NAME,
    RULES_CHANNEL_NAME, INTRO_CHANNEL_NAME, SUGGESTIONS_CHANNEL_NAME
)

class CommunityCog(commands.Cog):
    """Fonctions communautaires SHIBUYA."""

    def __init__(self, bot):
        self.bot = bot

    def channel(self, guild, name):
        return discord.utils.get(guild.text_channels, name=name)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        channel = self.channel(member.guild, WELCOME_CHANNEL_NAME)
        if channel:
            text = WELCOME_MESSAGE.format(member=member.mention, name=member.display_name)
            embed = discord.Embed(
                title="🌸 Bienvenue à SHIBUYA",
                description=text + f"\n\nCommence par consulter <#{getattr(self.channel(member.guild, RULES_CHANNEL_NAME), 'id', channel.id)}> et présente-toi dans {getattr(self.channel(member.guild, INTRO_CHANNEL_NAME), 'mention', '#présentations')}.",
                color=EMBED_COLOR, timestamp=datetime.now(timezone.utc)
            )
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_footer(text="SHIBUYA • Community")
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        channel = self.channel(member.guild, GOODBYE_CHANNEL_NAME)
        if channel:
            await channel.send(embed=discord.Embed(
                title="🌙 Départ",
                description=GOODBYE_MESSAGE.format(name=discord.utils.escape_markdown(member.display_name)),
                color=EMBED_COLOR, timestamp=datetime.now(timezone.utc)
            ))

    @commands.command(name="setupcommu")
    @commands.guild_only()
    @commands.has_guild_permissions(manage_channels=True)
    async def setupcommu(self, ctx):
        """Crée les salons communautaires de base."""
        layout = {
            "・✦・ ACCUEIL": [WELCOME_CHANNEL_NAME, GOODBYE_CHANNEL_NAME, RULES_CHANNEL_NAME],
            "・✦・ COMMUNAUTÉ": [GENERAL_CHANNEL_NAME, INTRO_CHANNEL_NAME, SUGGESTIONS_CHANNEL_NAME],
        }
        created = []
        for category_name, channels in layout.items():
            category = discord.utils.get(ctx.guild.categories, name=category_name)
            if category is None:
                category = await ctx.guild.create_category(category_name, reason="Installation SHIBUYA")
            for name in channels:
                if discord.utils.get(ctx.guild.text_channels, name=name) is None:
                    ch = await ctx.guild.create_text_channel(name, category=category, reason="Installation SHIBUYA")
                    created.append(ch.mention)
        embed = discord.Embed(title="🌸 SHIBUYA • Espace communautaire", description="La structure communautaire est prête.", color=EMBED_COLOR)
        embed.add_field(name="Salons créés", value="\n".join(created) if created else "Tous les salons existaient déjà.", inline=False)
        await ctx.send(embed=embed)

    @commands.command(name="reglement")
    @commands.guild_only()
    @commands.has_guild_permissions(manage_messages=True)
    async def reglement(self, ctx):
        """Publie un modèle de règlement dans le salon règlement."""
        channel = self.channel(ctx.guild, RULES_CHANNEL_NAME)
        if channel is None:
            return await ctx.send(f"❌ Salon `{RULES_CHANNEL_NAME}` introuvable. Lance d'abord `+setupcommu`.")
        embed = discord.Embed(
            title="🌸 SHIBUYA — Règlement",
            description=(
                "**01 · Respect**\nRespecte chaque membre. Aucune insulte, intimidation ou discrimination.\n\n"
                "**02 · Discussions**\nPas de spam, flood, publicité ou contenu inapproprié.\n\n"
                "**03 · Vie privée**\nNe partage jamais les informations personnelles d'autrui.\n\n"
                "**04 · Salons**\nUtilise chaque salon selon son thème et respecte les consignes affichées.\n\n"
                "**05 · Modération**\nRespecte les décisions du staff. En cas de problème, contacte l'équipe calmement.\n\n"
                "**06 · Esprit SHIBUYA**\nParticipe dans la bonne humeur et contribue à une communauté accueillante."
            ), color=EMBED_COLOR
        )
        embed.set_footer(text="En rejoignant SHIBUYA, tu acceptes ce règlement.")
        await channel.send(embed=embed)
        await ctx.send(f"✅ Règlement publié dans {channel.mention}.")

    @commands.command(name="suggest")
    @commands.guild_only()
    @commands.cooldown(2, 60, commands.BucketType.user)
    async def suggest(self, ctx, *, idea: str):
        """Envoie une suggestion à l'équipe."""
        channel = self.channel(ctx.guild, SUGGESTIONS_CHANNEL_NAME)
        if channel is None:
            return await ctx.send(f"❌ Salon `{SUGGESTIONS_CHANNEL_NAME}` introuvable.")
        if len(idea) > 900:
            return await ctx.send("❌ Ta suggestion est trop longue (900 caractères maximum).")
        embed = discord.Embed(title="💡 Nouvelle suggestion", description=idea, color=EMBED_COLOR, timestamp=datetime.now(timezone.utc))
        embed.set_author(name=ctx.author.display_name, icon_url=ctx.author.display_avatar.url)
        msg = await channel.send(embed=embed)
        for emoji in ("👍", "👎"):
            await msg.add_reaction(emoji)
        await ctx.send(f"✨ Suggestion envoyée dans {channel.mention} !", delete_after=8)

    @commands.command(name="serveur")
    async def serveur(self, ctx):
        """Affiche les informations du serveur."""
        g = ctx.guild
        embed = discord.Embed(title="🌸 SHIBUYA — La communauté", description=g.description or "Un espace pour discuter, partager et rencontrer du monde.", color=EMBED_COLOR)
        embed.add_field(name="👥 Membres", value=str(g.member_count), inline=True)
        embed.add_field(name="📅 Créé le", value=discord.utils.format_dt(g.created_at, style="D"), inline=True)
        embed.add_field(name="💬 Salons", value=str(len(g.text_channels)), inline=True)
        if g.icon:
            embed.set_thumbnail(url=g.icon.url)
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(CommunityCog(bot))
