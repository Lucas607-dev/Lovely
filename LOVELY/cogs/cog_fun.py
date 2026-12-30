import random
import discord
from discord.ext import commands


class FunCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="8ball")
    async def eightball(self, ctx, *, question: str):
        answers = ["Oui, clairement.", "C'est très probable.", "Les signes sont positifs.", "Je ne peux pas le confirmer.", "Réessaie plus tard.", "Cela semble peu probable.", "Non."]
        await ctx.send(f"🎱 **Question :** {question}\n**LOVELY répond :** {random.choice(answers)}")

    @commands.command(name="coinflip", aliases=["pileouface"])
    async def coinflip(self, ctx):
        await ctx.send(f"🪙 **{random.choice(['Pile', 'Face'])} !**")

    @commands.command(name="rps")
    async def rps(self, ctx, choice: str):
        aliases = {"p": "pierre", "f": "feuille", "c": "ciseaux"}
        choice = aliases.get(choice.lower(), choice.lower())
        options = ["pierre", "feuille", "ciseaux"]
        if choice not in options:
            return await ctx.send("Utilisation : `+rps pierre`, `+rps feuille` ou `+rps ciseaux`.")
        bot_choice = random.choice(options)
        if choice == bot_choice:
            result = "Égalité !"
        elif (choice, bot_choice) in (("pierre", "ciseaux"), ("feuille", "pierre"), ("ciseaux", "feuille")):
            result = "Tu as gagné ! 🎉"
        else:
            result = "J'ai gagné ! 🤖"
        await ctx.send(f"✊ **Toi :** {choice}\n🤖 **LOVELY :** {bot_choice}\n**{result}**")

    @commands.command(name="choose")
    async def choose(self, ctx, *, options: str):
        choices = [x.strip() for x in options.split("|") if x.strip()]
        if len(choices) < 2:
            return await ctx.send("Donne au moins deux choix séparés par `|`. Exemple : `+choose pizza | sushi`.")
        await ctx.send(f"🤔 Je choisis : **{random.choice(choices)}**")

    @commands.command(name="hug")
    async def hug(self, ctx, member: discord.Member):
        await ctx.send(f"🤗 {ctx.author.mention} envoie un câlin amical à {member.mention} !")

    @commands.command(name="rate")
    async def rate(self, ctx, *, subject: str):
        await ctx.send(f"⭐ LOVELY attribue **{random.randint(0, 10)}/10** à **{subject[:150]}** (pour rire !)")


async def setup(bot):
    await bot.add_cog(FunCog(bot))
