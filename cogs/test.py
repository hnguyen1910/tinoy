import nextcord
from gtts import gTTS
from nextcord.ext import commands


class Test(commands.Cog,command_attrs=dict(hidden=True)):
	def __init__(self,bot):
		self.bot = bot

def setup(bot):
	bot.add_cog(Test(bot))
		
