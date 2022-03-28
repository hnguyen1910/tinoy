import func
import nextcord
from func import readjson,dumpjson
from humanfriendly import parse_timespan
from nextcord.utils import utcnow
from nextcord.ext import commands
from nextcord import Member,Embed
from datetime import timedelta
from nextcord.ext.commands import BotMissingPermissions,bot_has_permissions,has_permissions,MissingPermissions
from nextcord.ext.commands import BucketType as cdtype

class Moderator(commands.Cog,description="Những lệnh dùng để quản lý server"):
	def __init__(self,bot):
		self.bot = bot

	@commands.command(aliases=["timeout"])
	@bot_has_permissions(moderate_members=True)
	@has_permissions(kick_members=True)
	async def mute(self,ctx,member:Member,time,*,reason=None):
		if member.timeout is not None:
			await ctx.send("{} đã bị mute sẵn rồi!".format(member.mention))
			return
		second = func.convert.time(time)
		timefortimeout = utcnow() + timedelta(seconds=second)

		await member.edit(timeout=timefortimeout,reason=reason)
		reason = reason if reason is not None else "không có lý do nào cả"
		time = func.convert.timecall(time)
		await ctx.send(f"Đã bịt miệng {member.mention} vì **{reason}**!Tôi sẽ tháo nó ra vào {time}")



	@commands.command()
	@bot_has_permissions(moderate_members=True)
	@has_permissions(kick_members=True)
	async def unmute(self,ctx,member:Member,*,reason=None):
		if member.timeout is None:
			await ctx.send("{} không bị mute :/".format(member.mention))
			return
		await member.edit(timeout=None,reason=reason)
		reason = reason if reason is not None else "không có lý do nào cả"
		await ctx.send(f"Đã gỡ bịt miệng cho {member.mention} vì **{reason}**")

	@mute.error
	@unmute.error
	async def mute_error(self,ctx,error):
		if isinstance(error,BotMissingPermissions):
			await ctx.send("Bot thiếu quyền **Moderate Members** rồi :v")
		elif isinstance(error,MissingPermissions):
			await ctx.send("Bạn ít nhất phải có quyền **Kick members** để mute mọi người")
		elif isinstance(error.__cause__,nextcord.Forbidden):
			await ctx.send("Bot đã thiếu quyền **Moderate Members**,hoặc role của bot thấp hơn role của người cần mute,unmute!")
		else:
			raise error

	@commands.command()
	@commands.cooldown(1,30,cdtype.user)
	@has_permissions(ban_members=True)
	@bot_has_permissions(kick_members=True)
	async def kick(self,ctx,member:nextcord.Member,*,reason):
		await member.kick(reason=reason)
		kickem = Embed(title=f"Bạn đã bị đá khỏi server {ctx.guild}",timestamp=utcnow())
		kickem.set_author(name=self.bot.user,icon_url=self.bot.user.avatar)
		kickem.set_footer(icon_url=ctx.guild.name)
		await member.send(embed=kickem)
		await ctx.send(f"{member} đã bị kick khỏi server! 😑")
			
			



def setup(bot):
	bot.add_cog(Moderator(bot))