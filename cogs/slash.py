import nextcord
from nextcord.ext import commands
from nextcord import slash_command,SlashOption,Interaction,user_command
from nextcord.interactions import Interaction as intcontext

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

	@slash_command(guild_ids=[guildsid])
	async def test(self,interaction:Interaction,number:str=SlashOption(description="Hãy chọn một số!",choices=["1","2","3","4","5"]),hidden:str=SlashOption(description="Nếu bạn muốn tin nhắn này được ẩn,chọn Có",choices=["có","không"],required=False)):
		if hidden is None:
			hidden = "không"
		list = {"có":True,"không":False}
		hidden = list.get(hidden)
		await interaction.response.send_message(f"Số bạn chọn là : {number}",ephemeral=hidden)

	@slash_command(guild_ids=[guildsid])
	async def love(self,interaction:Interaction,member:nextcord.Member):
		await interaction.response.send_message(f"Bạn yêu {member.name}!")
		

def setup(bot):
	bot.add_cog(Slash(bot))