import json
import requests
import nextcord
import datetime
from googletrans import Translator
from nextcord import Embed,Color
from nextcord.ext import commands
from asyncio import sleep
from nextcord.ext.commands import Cog
event = Cog.listener
from func import readjson
import aiosqlite
 

class Event(commands.Cog):
	def __init__(self,bot:commands.Bot):
		self.bot = bot

	@commands.Cog.listener()
	async def on_guild_channel_delete(self,channel):
		async with aiosqlite.connect("databases/logging.sqlite") as db:
			async with db.cursor() as cs:
				await cs.execute("SELECT channel FROM logging WHERE guild = ?",(channel.guild.id,))
				data = await cs.fetchone()
				if data:
					logchannelid = data[0]
					logem = Embed(description=f"Tên kênh: {channel.name}\nID: {channel.id}",color=Color.red())
					logem.set_author(name="Một kênh đã bị xoá!",icon_url=channel.guild.icon)
					logchannel = self.bot.get_channel(logchannelid)
					await logchannel.send(embed=logem)
			
	@event()
	async def on_command_error(self,ctx, error):
		if isinstance(error, commands.errors.CommandNotFound):
			await ctx.send('Không tìm thấy lệnh :/ Bạn có chắc đã nhập đúng lệnh chưa?')
		elif isinstance(error, commands.errors.CommandOnCooldown):
			await ctx.message.add_reaction("⏰")
			message = await ctx.send(
            'Vui lòng chờ {:.2f} giây để dùng lệnh này'.format(
                error.retry_after))
			await sleep(int(error.retry_after))
			await ctx.message.clear_reaction("⏰")
			await message.delete()
		elif isinstance(error,commands.MissingRequiredArgument):
			miss = str(error.param)
			await ctx.send(f"Bạn đã nhập thiếu **{miss}** rồi kìa")
		else:
			print(error)
			raise error

	@commands.Cog.listener()
	async def on_message(self,ctx):
		channelids = readjson("userdata/aichannel.json")
		if ctx.author == self.bot.user:
			return
		if str(ctx.guild.id) in channelids:
			if str(ctx.channel.id) == str(channelids[str(ctx.guild.id)]):
				trans = Translator()
				content = trans.translate(ctx.content,dest="en")
				url = f"http://api.brainshop.ai/get?bid=162891&key=SKTtDY8wlBGW7dQx&uid={str(ctx.author.id)}&msg={content.text}"
				response = requests.request("GET",url)
				r = response.text[8:-2]
				text = trans.translate(r,dest="vi")
				await ctx.channel.send(text.text)
				


	@event()
	async def on_command(self,ctx):
		help_command = self.bot.get_command("help")
		if ctx.command == help_command:
			return
		if "-h" in ctx.message.content:
			await ctx.send_help(ctx.command)

	@event()
	async def on_guild_join(self,guild):
		self.bot.guild_count += 1
		self.bot.user_count += 1
		async with aiosqlite.connect("databases/prefixes.sqlite") as db:
			async with db.cursor() as cursor:
				await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",("t!",guild.id))
			await db.commit()

	@event()
	async def on_guild_remove(self,guild):
		self.bot.guild_count -= 1
		self.bot.user_count -= 1
		async with aiosqlite.connect("databases/prefixes.sqlite") as db:
			async with db.cursor() as cursor:
				await cursor.execute("DELETE FROM prefixes WHERE guild = ?",(guild.id,))
			await db.commit()
			
	@event()
	async def on_message_delete(self,ctx):
		if ctx.author.bot is True:
			return
		async with aiosqlite.connect("databases/logging.sqlite") as db:
			async with db.cursor() as cs:
				await cs.execute("SELECT channel FROM logging WHERE guild = ?",(ctx.guild.id,))
				data = await cs.fetchone()
				if data:
					channelid = data[0]
					logem = Embed(description=ctx.content,timestamp=ctx.created_at,color=Color.red())
					logem.set_author(name="Một tin nhắn đã bị xoá!")
					logem.set_footer(text=f"Được gửi bởi {ctx.author} trong kênh {ctx.channel}",icon_url=ctx.author.avatar)
					channel = self.bot.get_channel(int(channelid))
					await channel.send(embed=logem)
			await db.commit()
		
	@event()
	async def on_message_edit(self,ctx, now):
		if ctx.author.bot is True:
			return
		elif ctx.content == now.content:
			return
		async with aiosqlite.connect("databases/logging.sqlite") as db:
			async with db.cursor() as cs:
				await cs.execute("SELECT channel FROM logging WHERE guild = ?",(now.guild.id,))
				data = await cs.fetchone()
				if data:
					channelid = data[0]
					logchannel = self.bot.get_channel(channelid)
					logem = Embed(color=Color.blue())
					logem.add_field(name="Trước đó:", value=ctx.content, inline=False)
					logem.add_field(name="Bây giờ:", value=now.content, inline=False)
					logem.set_author(name="Một tin nhắn đã bị chỉnh sửa!")
					logem.set_footer(text=f"Được chỉnh sửa bởi {ctx.author} trong kênh {ctx.channel}")
					await logchannel.send(embed=logem)
			await db.commit()
			

		

def setup(bot):
	bot.add_cog(Event(bot))