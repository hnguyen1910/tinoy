import nextcord
import func
import os
import re
from nextcord.ext import commands
from cogs.events import event
from nextcord import Embed,Color,Member
from typing import Union,Literal
import aiohttp

class OwnerOnly(commands.Cog,command_attrs=dict(hidden=True)):
	def __init__(self,bot):
		self.bot = bot
		
	@commands.command(aliases=['pbeta'])
	async def purge_beta(self,ctx, limit, member: Member = None):
		await ctx.message.delete()
		msg = []
		try:
			limit = int(limit)
		except:
			return await ctx.send("Hãy nhập một số tự nhiên >0")
		if member is None:
			await ctx.channel.purge(limit=limit)
			return await ctx.send(f"Đã xoá {limit} tin nhắn", delete_after=3)
		async for m in ctx.channel.history():
			if len(msg) == limit:
				break
			if m.author == member:
				msg.append(m)
		await ctx.channel.delete_messages(msg)
		await ctx.send(f"Đã xoá {limit} tin nhắn của {member.mention}",delete_after=3)
		
	@commands.command(aliases=['speak', 's'])
	async def say(self,ctx, *, text):
		if ctx.author.id == 834446726445269090:
			await ctx.message.delete()
			await ctx.send(f"{text}")
		else:
			raise commands.CommandNotFound(message=ctx.message)
	@commands.command(aliases=['sc'])
	async def s_(self,ctx,channel:commands.GuildChannelConverter, *, text):
		if ctx.author.id == 834446726445269090:
			await channel.send(f"{text}")
		else:
			raise commands.CommandNotFound(message=ctx.message)
	@commands.command()
	async def edit(self,ctx, msgID: int, *, msg):
		message = await ctx.fetch_message(msgID)
		await message.edit(content=msg)
		await ctx.message.delete()



	@commands.command()
	@commands.is_owner()
	async def api_test(self,ctx,*,mes):
		check= re.search('(?:[A-z0-9](?:[A-z0-9-]{0,61}[A-z0-9])?\.)+[A-z0-9][A-z0-9-]{0,61}[A-z0-9]',mes)
		if check is None:
			return await ctx.send('no link')
		try:
			url = "https://anti-fish.bitflow.dev/check"
			data = {"message":check.string}
			head = {"User-Agent":"Test Tinoy(https://example.com)"}

			async with aiohttp.ClientSession() as cs:
				async with cs.post(url=url,json=data,headers=head) as api:
					j= await api.json()
					await ctx.send(f"{j} | {api.status}")
		except Exception as e:
			await ctx.send(e)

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
			
	@commands.command(aliases=['rep'])
	async def reply(self,ctx, *, text):
		reference = ctx.message.reference
		if reference is None:
			return await ctx.reply("Bạn chưa trả lời tin nhắn nào cả!")
		await reference.resolved.reply(text)
		await ctx.message.delete()
	
	@commands.command()
	@commands.is_owner()
	async def addcash(self,ctx,user:nextcord.Member,num:Union[int,Literal['all']]):
		bal = await func.get_balance(user.id)
		await func.update_balance(user.id,bal+num)
	
	@commands.command()
	@commands.is_owner()
	async def delcash(self,ctx,user:nextcord.Member,num:Union[int,Literal['all']]):
		bal = await func.get_balance(user.id)
		await func.update_balance(user.id,bal-num)

	@commands.command(hidden=True)
	async def wanted_test(self,ctx,user:nextcord.Member=None):
		if user is None:
			user = ctx.author
		av = user.avatar.with_size(128)
		await av.save(f"image/temp/avatar-{user.id}.png")
		img = await func.make_wanted(user)
		img.save(f"image/temp/avatar-{user.id}.png")
		file = nextcord.File(f"image/temp/avatar-{user.id}.png")
		await ctx.send(file=file)
		os.unlink(f"image/temp/avatar-{user.id}.png")
				#390,196
		
	@commands.command(hidden=True)
	@commands.is_owner()
	async def commandslist(self,ctx):
		_list = []
		for command in self.bot.commands:
			_list.append(command.name)
		_list.sort()
		await ctx.send("\n".join(_list))

	# @commands.command()
	# @commands.is_owner()
	# async def april1(self,ctx):
	# 	for member in ctx.guild.members:
	# 		if member.bot != True:
	# 			em =Embed(title="Đã cấm",
	# 							 description=f"Bạn đã bị cấm khỏi server `{ctx.guild.name}` vì vi phạm điều luật `4.1.23`")
	# 			em.set_footer(text="chúc cá tháng tư(trễ) vui vẻ")
	# 			member.send(embed=em)

def setup(bot):
	bot.add_cog(OwnerOnly(bot))