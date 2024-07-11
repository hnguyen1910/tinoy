import os
import sys
import nextcord
import datetime
from nextcord import Embed,Color,Interaction,slash_command
from nextcord.ext import commands
from psutil import virtual_memory,cpu_percent,disk_usage
from utils import convert,timed

pf = os.getenv("prefix")
client_id = os.getenv("CLIENT_ID")

class SInfoBot(commands.Cog,description="Các lệnh về bot"):
	def __init__(self,bot):
		self.bot = bot

	@slash_command(description="Xem độ trễ của bot")
	async def ping(self, ctx:Interaction):

		send = await timed(ctx.channel.send("Đang thử gửi tin nhắn..."))
		msg = send[0]
		edit = await timed(msg.edit(content="Đang thử sửa tin nhắn..."))
		await msg.edit("Đang thử xoá tin nhắn...")
		delete = await timed(msg.delete())

		results = Embed(
			colour=0x87CEEB,
			title="Ping của Tinoy",
			description=f"🌐 Ping Websocket: {self.bot.latency * 1000:.2f}ms\n▶️ Gửi tin nhắn: {send[1]}\n🔄 Sửa tin nhắn: {edit[1]}\n🚫 Xoá tin nhắn: {delete[1]}"
			)
		await ctx.send(embed=results)
		
	@slash_command(name='invite',description="Mời bot vào server")
	async def invite(self,ctx):
		iv = str(nextcord.utils.oauth_url(client_id=client_id,scopes=('bot','applications.commands',)))+"&permissions=8"
		invembed = Embed(description=f'<:addbot:959043465663119360> Add bot: [Link]({iv})',color=Color.blue())
		await ctx.send(embed=invembed)
		
	# @slash_command()
	# async def vote(self,ctx):
	# 	await ctx.invoke(self.invite)
		
	@slash_command(description = "Xem thông tin về bot")
	async def infobot(self,ctx):
		app = await self.bot.application_info()
		inbot =Embed(title='Một số thông tin về bot',color=Color.red(),description=
			   f"**Owner**: [{app.owner}](https://discordapp.com/users/{app.owner.id})\n"
			   f"```Nextcord: {nextcord.__version__}({nextcord.version_info.releaselevel})\n"
			   f"Build: {sys.version}```")
		inbot.add_field(name="Phiên bản Bot",value=f'{self.bot.version} ({self.bot.vername})',inline=False)
		inbot.add_field(name='Tên của bot',value='{0.user}'.format(self.bot),inline=False)
		inbot.add_field(name="Ngày sinh", value=nextcord.utils.format_dt(self.bot.user.created_at), inline=True)
		inbot.add_field(name="Nơi sinh", value="🇻🇳", inline=False)
		on = round(((datetime.datetime.now(datetime.timezone.utc)) - self.bot.on_time).total_seconds())
		ontime = convert.parse_duration(on)
		inbot.add_field(name="Về bot",value=
				  f"*Ping:* {round(self.bot.latency * 1000)}ms\n"
				  f"*Thời gian bot đã online:* {ontime}\n"
				  f"*Tổng máy chủ:* {len(self.bot.guilds)}\n"
				  f"*Tổng người dùng:* {len(self.bot.users)}")
		inbot.add_field(name="Về tài nguyên",value=
				  f"*CPU:* {cpu_percent()}%\n"
				  f"*RAM:* {virtual_memory().percent}%\n"
				  f"*Bộ nhớ:* {disk_usage('/').percent}%"
				  )	
		inbot.set_author(name=self.bot.user,icon_url=self.bot.user.avatar)	
		inbot.set_footer(text="Hosted w/ fly.io (not sponsored)")
		await ctx.send(embed=inbot)

def setup(bot):
	bot.add_cog(SInfoBot(bot))