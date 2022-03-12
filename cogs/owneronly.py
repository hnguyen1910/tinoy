import requests
from nextcord.ext import commands
from cogs.event import event
from nextcord import Embed,Color

class OwnerOnly(commands.Cog,command_attrs=dict(hidden=True)):
	def __init__(self,bot):
		self.bot = bot

	@commands.command()
	@commands.is_owner()
	async def api_test(self,ctx,*,link):
		url = "https://anti-fish.bitflow.dev/check"
		data = {"message":link}
		head = {"user-agent":"!Tins#3306"}
		api = requests.request("POST",url,data=data,headers=head)
		await ctx.send(f"{api.text or api.content} | {api.status_code}")

	@commands.command(hidden=True)
	@commands.is_owner()
	async def listguild(self,ctx):
		message = []
		for guild in self.bot.guilds:
			message.append(f"{guild.name}:  {guild.id}")
			emguild = Embed(title="List Of Guilds",color=Color.random(),description="\n".join(message))
		await ctx.send(embed=emguild)
		
	@commands.command()
	@commands.is_owner()
	async def toggle(self,ctx,*,command):
		command = self.bot.get_command(command)
		if command is None:
			await ctx.send("Không tìm thấy lệnh đó")
		elif command == ctx.command:
			await ctx.send("Bạn không thể tắt lệnh này được")
		else:
			command.enabled = not command.enabled
			onoff = "bật" if command.enabled else "tắt"
			await ctx.send(f"Lệnh {command.qualified_name} đã bị {onoff}")

	@event()
	async def on_command_error(self,ctx,error):
		if isinstance(error,commands.DisabledCommand):
			await ctx.send("Lệnh này đã bị tắt")
		else:
			raise error

				
				

def setup(bot):
	bot.add_cog(OwnerOnly(bot))