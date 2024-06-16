import os
import sys
import nextcord
import aiosqlite
from nextcord import Embed,Color,Permissions
from nextcord.ext import commands
from psutil import virtual_memory as ram
from func import convert,timed

pf = os.getenv("prefix")
client_id = os.getenv("client_id")

class InfoBot(commands.Cog,description="Lệnh về thông tin của bot"):
	def __init__(self,bot):
		self.bot = bot

	@commands.command(description="Xem độ trễ của bot")
	async def ping(self, ctx):
		"""Get the bot's websocket and HTTP ping."""

		send = await self.timed(ctx.send("Đang thử gửi tin nhắn..."))
		msg = send[0]
		edit = await self.timed(msg.edit(content="Đang thử sửa tin nhắn..."))
		delete = await self.timed(msg.delete())

		results = Embed(
			colour=0x87CEEB,
			title="Ping của Tinoy",
			description=f"🌐 Ping Websocket: {self.bot.latency * 1000:.2f}ms\n▶️ Gửi tin nhắn: {send[1]}\n🔄 Sửa tin nhắn: {edit[1]}\n🚫 Xoá tin nhắn: {delete[1]}"
			)
		await ctx.reply(embed=results)
		
	@commands.command(name='invite', aliases=['iv'],description="Mời bot và server")
	async def invite(self,ctx):
		iv = str(nextcord.utils.oauth_url(client_id=client_id,scopes=('bot','applications.commands',)))+"&permissions=8"
		invembed = Embed(description=f'<:addbot:959043465663119360> Add bot: [Link]({iv})',color=Color.blue())
		await ctx.send(embed=invembed)
		
	@commands.command()
	async def vote(self,ctx):
		await ctx.invoke(self.invite)
		
	@commands.command()
	async def infobot(self,ctx):
		app = await self.bot.application_info()
		inbot =Embed(title='Một số thông tin về bot',color=Color.red(),description=f"**Owner**: [{app.owner}](https://discordapp.com/users/{app.owner.id})\n```Nextcord: {nextcord.__version__}({nextcord.version_info.releaselevel})\nBuild: {sys.version}```")
		inbot.set_author(name=self.bot.user,icon_url=self.bot.user.avatar)
		inbot.add_field(name="Phiên bản Bot",value=f'{self.bot.version} ({self.bot.vername})',inline=False)
		inbot.add_field(name='Tên của bot',value='{0.user}'.format(self.bot),inline=False)
		inbot.add_field(name="Ngày sinh", value=nextcord.utils.format_dt(self.bot.user.created_at), inline=False)
		inbot.add_field(name="Nơi sinh", value="Việt Nam (Vietnamese) 🇻🇳", inline=False)
		inbot.add_field(name="Ping",value=f"{round(self.bot.latency * 1000)}ms",inline=False)
		on = round((nextcord.utils.utcnow() - self.bot.on_time).total_seconds())
		ontime = convert.parse_duration(on)
		inbot.add_field(name="Thời gian bot đã online",value=ontime,inline=False)
		inbot.add_field(name="Tổng người dùng",value=self.bot.user_count,inline=False)
		inbot.add_field(name="Tổng máy chủ",value=self.bot.guild_count,inline=False)
		inbot.add_field(name="RAM",value=f"{ram().percent}%")
		inbot.add_field(name="Hosted w/ ",value="fly.io (not sponsored)")
		await ctx.send(embed=inbot)
		
	@commands.command()
	async def prefix(self,ctx):
		if not ctx.guild:
			return await ctx.send("Bạn đã quên prefix rồi à? Đừng lo,prefix của tôi tại máy chủ này là: `{}`\nBạn luôn có thể dùng prefix gốc: `{}`".format(pf,pf))
		async with aiosqlite.connect("databases/prefixes.sqlite") as db:
			async with db.cursor() as cursor:
				await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(ctx.guild.id,))
				data = await cursor.fetchone()
				if data:
					prefix = data[0]
					return await ctx.send("Bạn đã quên prefix rồi à? Đừng lo,prefix của tôi tại máy chủ này là: `{}`\nBạn luôn có thể dùng prefix gốc: `{}`".format(prefix,pf))
				else:
					await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",(pf,ctx.guild.id,))
					await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(ctx.guild.id,))
					await db.commit()
					data = await cursor.fetchone()
					if data:
						prefix = data[0]
						return await ctx.send("Bạn đã quên prefix rồi à? Đừng lo,prefix của tôi tại máy chủ này là: `{}`\nBạn luôn có thể dùng prefix gốc: `{}`".format(prefix,pf))
					else:
						return await ctx.send("Bạn đã quên prefix rồi à? Đừng lo,prefix của tôi tại máy chủ này là: `{}`\nBạn luôn có thể dùng prefix gốc: `{}`".format(pf,pf))

	@commands.command(aliases=["ver"])
	async def version(self,ctx):
		await ctx.send(f"Current version: {self.bot.version}:{self.bot.vername}")

						

def setup(bot):
	bot.add_cog(InfoBot(bot))