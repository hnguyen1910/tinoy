import func
from func import readjson,dumpjson
from humanfriendly import parse_timespan
from nextcord.utils import utcnow
from nextcord.ext import commands
from nextcord import Member,Embed
from datetime import timedelta
from nextcord.ext.commands import BotMissingPermissions,bot_has_permissions,has_permissions,MissingPermissions
from nextcord.ext.commands import BucketType as cdtype

class Moderator(commands.Cog):
	def __init__(self,bot):
		self.bot = bot

	@commands.command(aliases=["timeout"])
	@bot_has_permissions(moderate_members=True)
	@has_permissions(kick_members=True)
	async def mute(self,ctx,member:Member,time,*,reason=None):
		second = func.convert.time(time)
		timefortimeout = utcnow() + timedelta(seconds=second)
		await member.edit(timeout=timefortimeout,reason=reason)
		time = func.convert.timecall(time)
		await ctx.send(f"Đã bịt miệng {member.mention} vì **{reason}**!Tôi sẽ tháo nó ra vào {time}")



	@commands.command()
	@bot_has_permissions(moderate_members=True)
	@has_permissions(kick_members=True)
	async def unmute(self,ctx,member:Member,*,reason=None):
		await member.edit(timeout=None,reason=reason)
		await ctx.send(f"Đã gỡ bịt miệng cho {member.mention} vì **{reason}**")

	@mute.error
	@unmute.error
	async def mute_error(self,ctx,error):
		if isinstance(error,BotMissingPermissions):
			await ctx.send("Bot thiếu quyền **Moderate Members** rồi :v")
		elif isinstance(error,MissingPermissions):
			await ctx.send("Bạn ít nhất phải có quyền **Kick members** để mute mọi người")
		else:
			raise error



def setup(bot):
	bot.add_cog(Moderator(bot))