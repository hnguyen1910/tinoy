import nextcord
from gtts import gTTS
from nextcord.ext import commands
from nextcord import SelectOption
from nextcord.ui import View

class Drop(nextcord.ui.Select):
		def __init__(self):
			options = [SelectOption(label="RÁCCCCC!!!",description="Tin nhắn này rác quáaaaaaaaa,phải bỏ nó vào thùng rác thôiiiiiii"),SelectOption(label="I LOVE THIS WORLD uwu",description="Biến tin nhắn này thành UwU"),SelectOption(label="...",description="Tắt cái menu này...")]
			super().__init__(placeholder="Chọn đi bro",options=options)
		async def callback(self,interaction:nextcord.Interaction):
			await interaction.user.send(f"Bạn đã chọn {self.values[0]}")
	
class DropView(View):
	def __init__(self):
		super().__init__()
		self.add_item(Drop())

class Test(commands.Cog,command_attrs=dict(hidden=True)):
	def __init__(self,bot):
		self.bot = bot

			

	@commands.command()
	async def menu(self,ctx):
		view = DropView()
		await ctx.send(f"{ctx.author.mention}",view=view)
		


		

def setup(bot):
	bot.add_cog(Test(bot))
		
