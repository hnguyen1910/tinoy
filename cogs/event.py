import json
import requests
import nextcord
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
		logchannelid = readjson("userdata/logchannel.json")
		if str(channel.guild.id) in logchannelid:
			logem = Embed(description=f"Tên kênh: {channel.name}\nID: {channel.id}",color=Color.red())
			logem.set_author(name="Một kênh đã bị xoá!",icon_url=channel.guild.icon)
			logchannelid2 = int(logchannelid[str(channel.guild.id)])
			logchannel = self.bot.get_channel(logchannelid2)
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
	async def on_voice_state_update(self, member:nextcord.Member, before, after):
		if member == self.bot.user:
			if not member.voice.self_mute or not member.voice.mute:
				voice_client = after.channel.guild.voice_client
				if not voice_client:
					return
				channelid = voice_client.channel.id
				await voice_client.main_ws.voice_state(after.channel.guild.id,channelid,self_mute=True)
				
		if not member == self.bot.user:
			return
		elif before.channel is None:
			voice = after.channel.guild.voice_client
			time = 0
			while True:
				await sleep(1)
				time = time + 1
				if voice.is_playing() and not voice.is_paused():
					time = 0
				if time == 600:
					await voice.disconnect()
				if not voice.is_connected():
					break
				memberlist = after.channel.members
				memberlist.remove(self.bot.user)
				if memberlist is None:
					await voice.disconnect()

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
	
def setup(bot):
	bot.add_cog(Event(bot))