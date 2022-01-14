import nextcord
from nextcord.ext import commands
from nextcord import slash_command,SlashOption,Interaction,user_command

class Slash(commands.Cog):
	def __init__(self,bot):
		self.bot = bot

	guildsid = 916933498500153414

	@user_command(guild_ids=[guildsid])
	async def test(self,interaction:Interaction,user):
		await interaction.response.send_message("Testing "+user.mention)
		
	@slash_command(description="Lặp lại bất cứ thứ gì mà bạn nói :v")
	async def repeat(self,interaction:Interaction,message):
		await interaction.response.send_message(message)
		
	@slash_command(name="ping",description="Pong!Show ping của bot")
	async def ping(self,interaction:Interaction):
		latency = round(self.bot.latency * 1000)
		await interaction.send("Pong!!! \n"+str(latency)+"ms" )
		

def setup(bot):
	bot.add_cog(Slash(bot))