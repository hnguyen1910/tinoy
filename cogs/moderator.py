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
		
	@commands.command(aliases=['delete', 'dm'])
	@has_permissions(kick_members=True)
	async def purge(self,ctx, amount):
		if amount == 'all':
			await ctx.channel.purge()
			await ctx.send('Đã xoá tất cả tin nhắn', delete_after=5)
		else:
			await ctx.channel.purge(limit=int(amount) + 1)
			await ctx.send(f"Đã xoá {amount} tin nhắn", delete_after=5)
			
	@purge.error
	async def purge_error(ctx, error):
		if isinstance(error, MissingPermissions):
			await ctx.send('Nói đơn giản là bạn thiếu quyền đấy :)')
		else:
			raise error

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
	@commands.cooldown(1,10,cdtype.user)
	@has_permissions(ban_members=True)
	@bot_has_permissions(kick_members=True)
	async def kick(self,ctx,member:nextcord.Member,*,reason=None):
		await member.kick(reason=reason)
		kickem = Embed(title=f"Bạn đã bị đá khỏi server {ctx.guild}",timestamp=utcnow())
		kickem.set_author(name=self.bot.user,icon_url=self.bot.user.avatar)
		kickem.set_footer(icon_url=ctx.guild.name)
		await member.send(embed=kickem)
		await ctx.send(f"{member} đã bị kick khỏi server! 😑")
			
	@commands.command()
	@commands.cooldown(1,15,cdtype.user)
	@has_permissions(administrator=True)
	@bot_has_permissions(ban_members=True)
	async def ban(self,ctx,user:Member,*,reason=None):
		await ctx.guild.ban(user,reason=reason,delete_message_days=7)
		try:
			em = Embed(title=f"Bạn đã bị ban khỏi server {ctx.guild.name}")
			em.set_author(name=ctx.guild.name,icon_url=ctx.guild.icon)
			em.set_footer(text=self.bot.user,icon_url=self.bot.user.avatar.url)
			await user.send(embed=em)
		except:
			pass
		await ctx.send(f"Đã ban {user.mention} và xoá tất cả tin nhắn trong vòng 7 ngày của {user.mention}")
	
	@commands.command()
	@commands.cooldown(1,15,cdtype.user)
	@has_permissions(administrator=True)
	@bot_has_permissions(ban_members=True)
	async def unban(self,ctx,id:int,*,reason=None):
		bans = await ctx.guild.bans().flatten()
		for ban_entry in bans:
			if ban_entry.user.id == id:
				await ctx.guild.unban(ban_entry.user,reason=reason)
				await ctx.send(f"Đã unban {ban_entry.user}")

	@ban.error
	@unban.error
	async def ban_unban_error(self,ctx,error):
		if isinstance(error,MissingPermissions):
			await ctx.send("Bạn đang thiếu quyền **Administrator** để dùng lệnh này")
		elif isinstance(error,BotMissingPermissions):
			await ctx.send("Bot đã bị thiểu quyền **Ban Members** để ban ")
		elif isinstance(error,nextcord.errors.Forbidden):
			await ctx.send("Hình như role của bot thấp hơn role của người cần ban/unban.Vui lòng kéo role bot cao hơn người cần ban và thử lại")


def setup(bot):
	bot.add_cog(Moderator(bot))