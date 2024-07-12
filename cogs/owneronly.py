import re
import os
import aiohttp
import nextcord
from PIL import Image,ImageFont,ImageDraw
from nextcord.ext import commands
from nextcord import Embed,Color,Member


class OwnerOnly(commands.Cog,command_attrs=dict(hidden=True)):
	def __init__(self,bot):
		self.bot = bot
		self.folders = ["interaction","message"]

	@commands.command()
	@commands.is_owner()
	async def loadcogs(self,ctx,*,cogs:str):
		cogs = cogs.lower()
		cogs:list = cogs.split(" ")
		for cog in cogs:
			if cog == "owneronly":
				cogs.remove(cog)
				continue
			try:
				self.bot.load_extension(f'cogs.{cog}')
			except:
				for f in self.folders:
					try:
						self.bot.load_extension(f'cogs.{f}.{cog}')
					except:
						pass
		await ctx.send('Đã load các cog')

	@commands.command()
	@commands.is_owner()
	async def unloadcogs(self,ctx,*,cogs:str):
		cogs = cogs.lower()
		cogs:list = cogs.split(" ")
		for cog in cogs:
			if cog == "owneronly":
				cogs.remove(cog)
				continue
			try:
				self.bot.unload_extension(f'cogs.{cog}')
			except:
				for f in self.folders:
					try:
						self.bot.unload_extension(f'cogs.{f}.{cog}')
					except:
						pass
		await ctx.send('Đã unload các cog')
		
	@commands.command(aliases=['pbeta'])
	@commands.is_owner()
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
	@commands.is_owner()
	async def send(self,ctx, *, text):
		await ctx.message.delete()
		await ctx.send(f"{text}")

		
	@commands.command(aliases=['sc'])
	@commands.is_owner()
	async def sendchannel(self,ctx,channel:commands.GuildChannelConverter, *, text):
		await channel.send(f"{text}")
		
	@commands.command()
	@commands.is_owner()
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
			
	@commands.command(aliases=['rep'])
	@commands.is_owner()
	async def reply(self,ctx, *, text):
		reference = ctx.message.reference
		if reference is None:
			return
		await reference.resolved.reply(text)
		await ctx.message.delete()

	@commands.command(hidden=True)
	@commands.is_owner()
	async def wanted_test(self,ctx,user:nextcord.Member=None,money:str = "1,000,000"):
		if user is None:
			user = ctx.author
		av = user.avatar.with_size(128)
		await av.save(f"image/temp/avatar-{user.id}.png")
		fontwes50 = ImageFont.truetype("font/Western-Bang-Bang.ttf",50)
		fontwes60 = ImageFont.truetype("font/Western-Bang-Bang.ttf",60)
		img = Image.open("image/wanted.png").convert("RGBA")
		drawer = ImageDraw.Draw(img)
		avatar = Image.open(f"image/temp/avatar-{user.id}.png").convert("RGBA")
		avatar = avatar.resize((329,223))
		img.paste(avatar,(53,135))
		w,h = drawer.textsize(user.name,font=fontwes50)
		drawer.text(((img.size[0]-w/2)/2,410),user.name,fill="#472400",align="center",font=fontwes50)
		drawer.text((115,465),money,align="right",font=fontwes60,fill="#472400")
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

	async def cog_command_error(self,ctx,error):
		if isinstance(error,commands.NotOwner):
			raise commands.CommandNotFound(ctx.command.name)
		elif isinstance(error,commands.DisabledCommand):
			await ctx.send("Lệnh này đã bị tắt")
		else:
			raise error
			
	@commands.command(name="eval")
	@commands.is_owner()
	async def _eval(self,ctx,*,x):
		result = eval(x)
		return result

def setup(bot):
	bot.add_cog(OwnerOnly(bot))