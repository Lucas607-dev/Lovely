import discord
from discord.ext import commands
from permissions import has_perm, can_act


class ExtraModerationCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="kick")
    @has_perm(7)
    async def kick(self, ctx, member: discord.Member, *, reason: str = "Aucune raison fournie"):
        ok, error = can_act(ctx.author, member, 7)
        if not ok:
            return await ctx.send(error)
        if member.top_role >= ctx.guild.me.top_role:
            return await ctx.send("❌ Mon rôle est trop bas pour expulser ce membre.")
        try:
            await member.kick(reason=f"{ctx.author} ({ctx.author.id}) : {reason}")
            await ctx.send(f"👢 {member} a été expulsé.\n**Raison :** {reason}")
        except discord.Forbidden:
            await ctx.send("❌ Je n'ai pas la permission Discord nécessaire.")

    @commands.command(name="unban")
    @has_perm(8)
    async def unban(self, ctx, user_id: int, *, reason: str = "Aucune raison fournie"):
        try:
            user = await self.bot.fetch_user(user_id)
            await ctx.guild.unban(user, reason=f"{ctx.author} : {reason}")
            await ctx.send(f"✅ **{user}** a été débanni. Raison : {reason}")
        except discord.NotFound:
            await ctx.send("❌ Cet utilisateur ne figure pas dans la liste des bannis.")
        except discord.Forbidden:
            await ctx.send("❌ Je n'ai pas la permission de débannir.")


async def setup(bot):
    await bot.add_cog(ExtraModerationCog(bot))
