import os
import sys
import nextcord
import datetime
from nextcord.ext import commands,ipc,tasks
from help import TinoyHelp
from itertools import cycle

pf = os.getenv("prefix",".")


class Tinoy(commands.Bot):
	def __init__(self,prefix,*args,**kwargs):
		super().__init__(command_prefix=prefix,*args,**kwargs)
		self.ipc = ipc.Server(self,host="0.0.0.0",port=8081,secret_key="tinoy")
		self.ipc_client = ipc.Client(secret_key="tinoy")
		self.help_command = TinoyHelp()
		self.on_time = datetime.datetime.now(datetime.timezone.utc)
		self.voice_states = {}
		self.guild_count = 0
		self.user_count = 0
		self.displaying = cycle([
			f"❓ Quên prefix? Hãy dùng prefix gốc: '{pf}'",
			f"💼 Đang quản lí {self.guild_count} máy chủ",
			f"🟢 Đang phục vụ {self.user_count} người dùng",
			"🥱 Chán quáaaaaaaaaaaaa",
			"💻 Xem anime :>"
			"📖 Đọc manga",
			"🍗 Đăng ăn "
			])

			
	@tasks.loop(minutes=10)
	async def change_status(self):
		await self.change_presence(activity=nextcord.CustomActivity(name=next(self.displaying)),status=nextcord.Status.idle)
		
	@tasks.loop(minutes=5)
	async def bot_update(self):
		self.guild_count = len((self.guilds))
		self.user_count =  len((self.users))



	@change_status.before_loop
	@bot_update.before_loop
	async def wait(self):
		await self.wait_until_ready()

	async def on_ready(self):
		print('Bot đang đăng nhập vào {0.user}'.format(self))
		print("Bot có lỗi không? :0")
		print("===========================")

		self.guild_count = len((self.guilds))
		self.user_count =  len((self.users))
		self.change_status.start()
		self.bot_update.start()
		self.ipc.update_endpoints()
		

		#self.pinging.start()

	async def on_disconnect(self):
		self.bot_update.stop()
		self.on_time = None
		self.change_status.stop()

	async def on_ipc_ready(self):
		print("Ipc đang chạy...")

	async def on_ipc_error(self,endpoint,error):
		print(f"{endpoint} đã xảy ra lỗi: {error}")


