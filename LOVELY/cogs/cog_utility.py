import discord
from discord.ext import commands
from datetime import datetime, timezone
from permissions import has_perm


class UtilityCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="avatar")
    async def avatar(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        embed = discord.Embed(title=f"Avatar de {member.display_name}", color=0x5865F2)
        embed.set_image(url=member.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.command(name="banner")
    async def banner(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        user = await self.bot.fetch_user(member.id)
        if not user.banner:
            return await ctx.send("❌ Ce membre n'a pas de bannière visible.")
        embed = discord.Embed(title=f"Bannière de {member}", color=0x5865F2)
        embed.set_image(url=user.banner.url)
        await ctx.send(embed=embed)

    @commands.command(name="serverinfo")
    async def serverinfo(self, ctx):
        g = ctx.guild
        embed = discord.Embed(title=f"🏠 {g.name}", color=0x5865F2)
        embed.add_field(name="Identifiant", value=g.id)
        embed.add_field(name="Membres", value=g.member_count or "Inconnu")
        embed.add_field(name="Salons", value=f"{len(g.text_channels)} textuels\n{len(g.voice_channels)} vocaux")
        embed.add_field(name="Rôles", value=len(g.roles))
        embed.add_field(name="Création", value=discord.utils.format_dt(g.created_at, style="D"))
        if g.owner:
            embed.add_field(name="Propriétaire", value=g.owner.mention)
        if g.icon:
            embed.set_thumbnail(url=g.icon.url)
        await ctx.send(embed=embed)

    @commands.command(name="membercount")
    async def membercount(self, ctx):
        g = ctx.guild
        await ctx.send(f"👥 **{g.name}** compte actuellement **{g.member_count} membres**.")

    @commands.command(name="rolelist")
    async def rolelist(self, ctx):
        roles = [r for r in reversed(ctx.guild.roles) if r != ctx.guild.default_role]
        lines = [f"{r.mention} — `{len(r.members)}` membre(s)" for r in roles[:40]]
        embed = discord.Embed(title="🎭 Rôles du serveur", description="\n".join(lines) or "Aucun rôle.", color=0x5865F2)
        if len(roles) > 40:
            embed.set_footer(text=f"Affichage des 40 premiers rôles sur {len(roles)}.")
        await ctx.send(embed=embed)

    @commands.command(name="emojis")
    async def emojis(self, ctx):
        emojis = ctx.guild.emojis
        if not emojis:
            return await ctx.send("Aucun emoji personnalisé sur ce serveur.")
        pages = [emojis[i:i+50] for i in range(0, len(emojis), 50)]
        for page_no, page in enumerate(pages, 1):
            await ctx.send(" ".join(str(e) for e in page) + f"\nPage {page_no}/{len(pages)}")

    @commands.command(name="boosters")
    async def boosters(self, ctx):
        boosters = [m for m in ctx.guild.members if m.premium_since]
        desc = "\n".join(m.mention for m in boosters[:50]) or "Aucun booster pour le moment."
        await ctx.send(embed=discord.Embed(title=f"💎 Boosters ({len(boosters)})", description=desc, color=0xF47FFF))

    @commands.command(name="poll")
    async def poll(self, ctx, *, question: str):
        if len(question) > 250:
            return await ctx.send("❌ La question doit faire 250 caractères maximum.")
        embed = discord.Embed(title="📊 Sondage", description=question, color=0x5865F2)
        embed.set_footer(text=f"Sondage lancé par {ctx.author}")
        message = await ctx.send(embed=embed)
        for emoji in ("👍", "👎"):
            await message.add_reaction(emoji)
        try:
            await ctx.message.delete()
        except discord.Forbidden:
            pass

    @commands.command(name="say")
    @has_perm(5)
    async def say(self, ctx, *, message: str):
        if len(message) > 1800:
            return await ctx.send("❌ Message trop long (1800 caractères maximum).")
        await ctx.message.delete()
        await ctx.send(message, allowed_mentions=discord.AllowedMentions.none())

    @commands.command(name="announce")
    @has_perm(7)
    async def announce(self, ctx, *, message: str):
        embed = discord.Embed(title="📢 Annonce LOVELY", description=message[:4000], color=0x5865F2, timestamp=datetime.now(timezone.utc))
        embed.set_footer(text=f"Annonce publiée par {ctx.author.display_name}")
        await ctx.send(embed=embed, allowed_mentions=discord.AllowedMentions.none())

    @commands.command(name="permissions")
    async def permissions(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        p = member.guild_permissions
        active = [name.replace('_', ' ').title() for name, enabled in p if enabled]
        embed = discord.Embed(title=f"🔐 Permissions — {member.display_name}", description=", ".join(active) or "Aucune permission spéciale.", color=0x5865F2)
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(UtilityCog(bot))
