import func
import nextcord
import datetime
from humanfriendly import parse_timespan
from nextcord.ext import commands
from nextcord.ext.commands import BotMissingPermissions,bot_has_permissions,has_permissions,MissingPermissions,Greedy,BucketType
from typing import Literal,Union,Optional
from help import INVIS_CHAR

class Moderator(commands.Cog,description="Những lệnh dùng để quản lý server"):
	def __init__(self,bot):
		self.bot = bot
		
	@commands.command(aliases=['del','delete'],help='Xoá tin nhắn')
	@commands.cooldown(1,5,BucketType.user)
	@has_permissions(manage_messages=True)
	async def purge(self,ctx, limit:Union[int,Literal['all']], members: Greedy[nextcord.Member] = None):
		await ctx.message.delete()
 
		try:
			limit = int(limit)
		except:
			if limit == 'all':
				await ctx.channel.purge()
				await ctx.send('Đã xoá tất cả tin nhắn', delete_after=5)
				return
			return await ctx.send("Hãy nhập một số tự nhiên")
		if not limit > 0:
			return await ctx.send("Hãy nhập một số tự nhiên lớn hơn 0")
		if member is None:
			await ctx.channel.purge(limit=limit)
			return await ctx.send(f"Đã xoá {limit} tin nhắn", delete_after=5)
		
		msg = []
		async for m in ctx.channel.history():
			if len(msg) == limit:
				break
			for member in members:
				if m.author == member:
					msg.append(m)
		await ctx.channel.delete_messages(msg)
		await ctx.send(f"Đã xoá {limit} tin nhắn của {member.mention}",delete_after=5)

	@commands.command(aliases=["timeout"],help='Bịt miệng')
	@has_permissions(moderate_members=True)
	@commands.cooldown(1,5,BucketType.user)
	async def mute(self,ctx,members:Greedy[nextcord.Member],time,*,reason='không có lý do nào cả'):
		muteem = nextcord.Embed(title=f"Bạn đã bị bịt miệng trong server {ctx.guild}",description=f'Lý do: {reason}',timestamp=datetime.datetime.utcnow())
		muteem.set_author(name=self.bot.user,icon_url=self.bot.user.avatar.url)
		muteem.set_footer(text=ctx.guild.name,icon_url=ctx.guild.icon.url)
		muted = []
		mute = []
		for member in members:
			muted.append(member) if member.communication_disabled_until is not None else mute.append(member)
		mutemember = ','.join([member.mention for member in mute])
		mutedmember = ','.join([member.mention for member in muted])

		if len(members) == len(muted):
			return await ctx.send(f"{mutedmember} đã bị mute sẵn rồi!")
		
		second = func.convert.time(time)
		timefortimeout = datetime.datetime.utcnow() + datetime.timedelta(seconds=second)

		for member in mute:
			await member.timeout(timeout=timefortimeout,reason=reason)
			await member.send(embed=muteem)

		time = func.convert.timecall(time)

		await ctx.send(f"Đã bịt miệng {mutemember} vì **{reason}**!Tôi sẽ tháo nó ra vào {time}\n{mutedmember} đã bị mute sẵn rồi")



	@commands.command(aliases=['untimeout'],help='Gỡ bịt miệng')
	@has_permissions(moderate_members=True)
	@commands.cooldown(1,5,BucketType.user)
	async def unmute(self,ctx,members:Greedy[nextcord.Member],*,reason='không có'):
		unmuteem = nextcord.Embed(title=f"Bạn đã được gỡ bịt miệng trong server {ctx.guild}",description=f'Lý do: {reason}',timestamp=datetime.datetime.utcnow())
		unmuteem.set_author(name=self.bot.user,icon_url=self.bot.user.avatar.url)
		unmuteem.set_footer(text=ctx.guild.name,icon_url=ctx.guild.icon.url)
		unmuted = []
		unmute = []
		for member in members:
			unmuted.append(member) if member.communication_disabled_until is None else unmute.append(member)
		unmutemember = ','.join([member.mention for member in unmute])
		unmutedmember = ','.join([member.mention for member in unmuted])

		if len(members) == len(unmuted):
			return await ctx.send(f"{unmutedmember} đã được unmute sẵn rồi!")

		for member in unmute:
			await member.timeout(timeout=None,reason=reason)
			await member.send(embed=unmuteem)

		time = func.convert.timecall(time)

		await ctx.send(f"Đã tháo bịt miệng khỏi {unmutemember} vì **{reason}**!\n{unmutedmember} đã được mute sẵn rồi")

	@commands.command(help='Xem danh sách những người đang bị bịt miệng')
	@commands.cooldown(1,5,BucketType.user)
	@has_permissions(moderate_members=True)
	async def mutelist(self,ctx):
		em = nextcord.Embed(color=nextcord.Color.dark_gray,title='Những người bị bịt miệng')
		_mutelist = []
		for member in ctx.guild.members:
			if member.communication_disabled_until is not None:
				_mutelist.append(member)
		if _mutelist == []:
			em.description = 'Không có'
		else:
			em.add_field(name=INVIS_CHAR,value='\n'.join([f'{member.mention} ({member.id})' for member in _mutelist]))
		await ctx.send(embed=em)

	@mute.error
	@unmute.error
	async def mute_error(self,ctx,error):
		if isinstance(error,BotMissingPermissions):
			await ctx.send("Bot thiếu quyền **Moderate Members** rồi :v")
		elif isinstance(error,MissingPermissions):
			await ctx.send("Bạn ít nhất phải có quyền **Moderate Members** để mute mọi người")
		elif isinstance(error.__cause__,nextcord.Forbidden):
			await ctx.send("Bot đã thiếu quyền **Moderate Members**,hoặc role của bot thấp hơn role của người cần mute,unmute!")
		else:
			raise error

	@commands.command()
	@commands.cooldown(1,10,BucketType.user)
	@has_permissions(kick_members=True)
	async def kick(self,ctx,members:Greedy[nextcord.Member],*,reason='không có'):
		kickem = nextcord.Embed(title=f"Bạn đã bị đá khỏi server {ctx.guild}",description=f'Lý do: {reason}',timestamp=datetime.datetime.utcnow())
		kickem.set_author(name=self.bot.user,icon_url=self.bot.user.avatar.url)
		kickem.set_footer(text=ctx.guild.name,icon_url=ctx.guild.icon.url)
		for member in members:
			await member.send(embed=kickem)
			await member.kick(reason=reason)
		memstr= ','.join([f'{member.name}({member.id})'for member in members])
		await ctx.send(f"{memstr} đã bị kick khỏi server! 😑")
			
	@commands.command()
	@commands.cooldown(1,15,BucketType.user)
	@has_permissions(ban_members=True)
	async def ban(self,ctx, members: Greedy[nextcord.Member],delete_days: Optional[Literal[0,1,2,3,4,5,6,7]] = 0, *,reason='không có'):
		banem = nextcord.Embed(title=f"Bạn đã bị ban khỏi server {ctx.guild.name}",description=f'Lý do: {reason}',timestamp=datetime.datetime.utcnow())
		banem.set_author(name=ctx.guild.name,icon_url=ctx.guild.icon)
		banem.set_footer(text=ctx.guild.name,icon_url=ctx.guild.icon.url)

		for member in members:
			await member.send(embed=banem)
			await member.ban(delete_message_days=delete_days, reason=reason)
		memstr= ','.join([f'{member.name}({member.id})'for member in members])
		await ctx.send(f"Đã ban {memstr} và xoá tất cả tin nhắn trong vòng {delete_days} ngày ")
	
	@commands.command()
	@commands.cooldown(1,15,BucketType.user)
	@has_permissions(ban_members=True)
	async def unban(self,ctx,ids:Greedy[int],*,reason=None):
		em = nextcord.Embed(title=f"Bạn đã được unban khỏi server {ctx.guild.name}",description=f'Lý do: {reason}',timestamp=datetime.datetime.utcnow())
		em.set_author(name=ctx.guild.name,icon_url=ctx.guild.icon)
		em.set_footer(text=self.bot.user,icon_url=self.bot.user.avatar.url)
		async for ban_entry in ctx.guild.bans():
			for id in ids:
				if ban_entry.user.id == id:
					await ctx.guild.unban(ban_entry.user,reason=reason)
					await ctx.send(f"Đã unban {ban_entry.user}")
					await ban_entry.user.send(embed=em)

	@ban.error
	@unban.error
	async def ban_unban_error(self,ctx,error):
		if isinstance(error,MissingPermissions):
			await ctx.send("Bạn đang thiếu quyền **Ban Members** để dùng lệnh này")
		elif isinstance(error,BotMissingPermissions):
			await ctx.send("Bot đã bị thiểu quyền **Ban Members** để ban ")
		elif isinstance(error,nextcord.errors.Forbidden):
			await ctx.send("Hình như role của bot thấp hơn role của người cần ban/unban.Vui lòng kéo role bot cao hơn người cần ban và thử lại")


def setup(bot):
	bot.add_cog(Moderator(bot))