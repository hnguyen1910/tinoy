import nextcord
from nextcord.ext import commands
from nextcord import slash_command,SlashOption,Interaction,user_command

class Slash(commands.Cog):
	def __init__(self,bot):
		self.bot = bot

	guildsid = 916933498500153414
		
	@slash_command(description="Lặp lại bất cứ thứ gì mà bạn nói :v")
	async def repeat(self,interaction:Interaction,message):
		await interaction.response.send_message(message)
		
	@slash_command(name="ping",description="Pong!Show ping của bot")
	async def ping(self,interaction:Interaction):
		latency = round(self.bot.latency * 1000)
		await interaction.send("Pong!!! \n"+str(latency)+"ms" )
		
	@slash_command(name="whatttttt",description="UwU lệnh gì đây")
	async def hidden(self,inter:Interaction):
		await inter.send("ÓwÒ Bạn đã tìm ra lệnh hidden của bot vì tin nhắn này chỉ có bạn thấy thôi :D",ephemeral=True)
		

def setup(bot):
	bot.add_cog(Slash(bot))