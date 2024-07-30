import datetime
import os
from nextcord import Embed,Color,Message
from nextcord.ext import commands
from asyncio import sleep
from nextcord.ext.commands import Cog
from utils import get_prefix
import aiosqlite

event = Cog.listener
pf = os.getenv('prefix',".")

class Events(commands.Cog):
	def __init__(self,bot:commands.Bot):
		self.bot = bot
		
	@event()
	async def on_message(self,message:Message):
		try:
			custom_prefix = await get_prefix(message.guild.id)
		except:
			custom_prefix = pf
		if self.bot.user.mentioned_in(message):
			if message.author != self.bot.user:
				if not message.guild:
					if message.content.startswith(pf) != True:
						return await message.channel.send(f"Xin chào! Tôi là Tinoy,tôi có thể giúp bạn không?\n(prefix gốc là {pf})")
				elif message.content.startswith((pf,custom_prefix,)) != True:
					await message.channel.send(f"Xin chào! Tôi là Tinoy,tôi có thể giúp bạn không?\nHãy dùng {pf}help để nhận trợ giúp.\n-#(prefix gốc là {pf})")


	@event(name="on_command")
	async def command_logger(self,ctx):
		if not ctx.guild:
			return
		async with aiosqlite.connect("./databases/tinoy.db") as db:
			async with db.cursor() as cursor:
				await cursor.execute("SELECT log FROM guilds WHERE guild = ?",(ctx.guild.id,))
				data = await cursor.fetchone()
				if data and data[0] != None:
					channel_id = data[0]
					channel = self.bot.get_channel(int(channel_id))
					logem = Embed(title="Command log:",timestamp=datetime.datetime.utcnow())
					user = ctx.author
					channellog = ctx.channel.mention
					commandname = ctx.command
					logem.add_field(name="Chi tiết:",value=f"**{user}** đã dùng lệnh **{commandname}** trong kênh {channellog}",inline=False)
					await channel.send(embed=logem)


	# @commands.Cog.listener()
	# async def on_dbl_vote(self,data):
	# 	user = self.bot.get_user(data["user"])
	# 	await user.send("Cảm ơn vì đã vote cho bot <3,tôi đã thêm 1000 Ticoin vào tài khoản của bạn :D")
	# 	bal = await func.get_balance(user.id)
	# 	await func.update_balance(user.id,int(bal + 1000))

	@commands.Cog.listener()
	async def on_guild_channel_delete(self,channel):
		if not channel.guild:
			return
		async with aiosqlite.connect("./databases/tinoy.db") as db:
			async with db.cursor() as cs:
				await cs.execute("SELECT log FROM guilds WHERE guild = ?",(channel.guild.id,))
				data = await cs.fetchone()
				if data and data[0] != None:
					logchannelid = data[0]
					logem = Embed(description=f"Tên kênh: {channel.name}\nID: {channel.id}",color=Color.red())
					logem.set_author(name="Một kênh đã bị xoá!",icon_url="https://ik.imagekit.io/tcdn/cdn/trashcan_o0M5Vc7BS.png?ik-sdk-version=javascript-1.4.3&updatedAt=1648974850965")
					logchannel = self.bot.get_channel(logchannelid)
					await logchannel.send(embed=logem)
			
	@event()
	async def on_command_error(self,ctx, error):
		if isinstance(error, commands.errors.CommandNotFound):
			await ctx.send(f'Không tìm thấy lệnh :/ Bạn có chắc đã nhập đúng lệnh chưa?',mention_author=False)
		elif isinstance(error, commands.errors.CommandOnCooldown):
			await ctx.message.add_reaction("⏰")
			await ctx.send('{} Vui lòng chờ {:.2f} giây để dùng lệnh này'.format(ctx.author.mention,error.retry_after),delete_after=int(error.retry_after))
			await sleep(int(error.retry_after))
			await ctx.message.clear_reaction("⏰")
		elif isinstance(error,commands.MissingRequiredArgument):
			miss = str(error.param.name)
			await ctx.send(f"Bạn đã nhập thiếu **{miss}** rồi kìa")
		elif isinstance(error,commands.DisabledCommand):
			await ctx.send('Lệnh này đã bị tắt')
		elif isinstance(error,commands.MissingPermissions):
			roles = ','.join([e for e in error.missing_permissions])
			await ctx.send(f'Bạn đang thiếu quyền {roles}')
		elif isinstance(error,commands.PrivateMessageOnly):
			await ctx.send("Lệnh này chỉ được dùng trong DM")
		elif isinstance(error,commands.NoPrivateMessage):
			await ctx.send("Lệnh này không được dùng trong DM")
		elif isinstance(error,commands.NotOwner):
			return
		elif isinstance(error,commands.EmojiNotFound):
			await ctx.send(f"Tôi không tìm thấy emoji **{error.argument}** :/")
		else:
			print(error)
			await ctx.send("Đã xảy ra lỗi: {}".format(error))
			raise error

			


	@event()
	async def on_command(self,ctx):
		help_command = self.bot.get_command("help")
		if ctx.command == help_command:
			return
		elif ctx.message.content.endswith("-h"):
			await ctx.send_help(ctx.command)
		else:
			return

	@event()
	async def on_guild_join(self,guild):
		async with aiosqlite.connect("./databases/tinoy.db") as db:
			async with db.cursor() as cursor:
				await cursor.execute("INSERT INTO guilds (prefix,guild) VALUES(?,?)",(pf,guild.id))
			await db.commit()

	@event()
	async def on_guild_remove(self,guild):
		async with aiosqlite.connect("./databases/tinoy.db") as db:
			async with db.cursor() as cursor:
				await cursor.execute("DELETE FROM guilds WHERE guild = ?",(guild.id,))
			await db.commit()
			
	@event()
	async def on_message_delete(self,ctx):
		if ctx.author.bot is True:
			return
		if not ctx.guild:
			return
		async with aiosqlite.connect("./databases/tinoy.db") as db:
			async with db.cursor() as cs:
				await cs.execute("SELECT log FROM guilds WHERE guild = ?",(ctx.guild.id,))
				data = await cs.fetchone()
				if data and data[0] != None:
					channelid = data[0]
					logem = Embed(description=ctx.content,timestamp=ctx.created_at,color=Color.red())
					if ctx.attachments:
						logem.set_image(url=ctx.attachments[0].proxy_url)
					logem.set_author(name="Một tin nhắn đã bị xoá!",icon_url="https://ik.imagekit.io/tcdn/cdn/trashcan_o0M5Vc7BS.png?ik-sdk-version=javascript-1.4.3&updatedAt=1648974850965")
					logem.set_footer(text=f"Được gửi bởi {ctx.author} trong kênh {ctx.channel}",icon_url=ctx.author.avatar)
					channel = self.bot.get_channel(int(channelid))
					await channel.send(embed=logem)
			await db.commit()
		
		now = datetime.datetime.now(datetime.timezone.utc)
		lastest = self.bot.snipes.get(ctx.channel.id,None)
		if lastest != None:
			past:datetime.datetime = lastest[1]
			diff = now - past
			if diff.total_seconds() > 60:
				del self.bot.snipes[ctx.channel.id]
		self.bot.snipes[ctx.channel.id] = [ctx,lastest]
		
		
	@event()
	async def on_message_edit(self,ctx, now):
		if not ctx.guild:
			return
		elif ctx.content == now.content:
			return
		async with aiosqlite.connect("./databases/tinoy.db") as db:
			async with db.cursor() as cs:
				await cs.execute("SELECT log FROM guilds WHERE guild = ?",(now.guild.id,))
				data = await cs.fetchone()
				if data and data[0] != None:
					channelid = data[0]
					logchannel = self.bot.get_channel(channelid)
					logem = Embed(color=Color.blue())
					logem.add_field(name="Trước đó:", value=ctx.content, inline=False)
					logem.add_field(name="Bây giờ:", value=now.content, inline=False)
					logem.set_author(name="Một tin nhắn đã bị chỉnh sửa!",icon_url="https://ik.imagekit.io/tcdn/cdn/edit_q092KzY4B.png?ik-sdk-version=javascript-1.4.3&updatedAt=1648975233796")
					logem.set_footer(text=f"Được gửi và chỉnh sửa bởi {ctx.author} trong kênh {ctx.channel}")
					await logchannel.send(embed=logem)
			await db.commit()
			

		

def setup(bot):
	bot.add_cog(Events(bot))