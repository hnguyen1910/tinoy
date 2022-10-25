import func
from nextcord.ext import commands
import datetime

class Hook(commands.Cog,command_attrs=dict(hidden=True)):
	def __init__(self,bot):
		self.bot = bot

	@commands.command()
	async def create_hook(self,ctx):
		hook = await ctx.channel.create_webhook(name=f"{ctx.author.name}\'s webhook",reason=f"{ctx.author} đã yêu cầu tạo webhook")
		data = func.readjson("userdata/hook.json")
		if str(ctx.guild.id) not in data:
			data[str(ctx.guild.id)] = {}
		if str(ctx.author.id) not in data[str(ctx.guild.id)]:
			data[str(ctx.guild.id)][str(ctx.author.id)] = {}
		e = data[str(ctx.guild.id)][str(ctx.author.id)]
		if not e:
			e["url"] = str(hook.url)
			await ctx.send(hook.url)
		else:
			link = e["url"]
			await ctx.send(f"Bạn đã có webhook! Link:{link}")

	@commands.command()
	async def send(self,ctx,hookurl,*,content):
		await ctx.message.delete()
		await func.webhook_send(hookurl, content)

def setup(bot):
	bot.add_cog(Hook(bot))