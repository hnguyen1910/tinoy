import requests
from nextcord.ext import commands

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

def setup(bot):
	bot.add_cog(OwnerOnly(bot))