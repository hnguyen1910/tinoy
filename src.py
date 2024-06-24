import os
import aiosqlite
import nextcord
import datetime
from nextcord.ext import commands,ipc,tasks
from help import TinoyHelp
from itertools import cycle

pf = os.getenv("prefix",".")
ipcport = os.getenv("IPC_PORT",8081)

async def get_prefix(bot, message):
	if not message.guild:
		return commands.when_mentioned_or(pf)(bot, message)
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cursor:
			await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(message.guild.id,))
			data = await cursor.fetchone()
			if data:
				prefix = data[0]
				return commands.when_mentioned_or(pf,prefix)(bot,message)
			else:
				await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",(pf,message.guild.id,))
				await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(message.guild.id,))
				await db.commit()
				data = await cursor.fetchone()
				if data:
					prefix = data[0]
					return commands.when_mentioned_or(pf,prefix)(bot,message)
				else:
					return commands.when_mentioned_or(pf)(bot,message)

class Tinoy(commands.Bot):
	def __init__(self,*args,**kwargs):
		super().__init__(
			command_prefix=get_prefix,
			intents=nextcord.Intents.all(),
			*args,
			**kwargs
			)
		self.ipc = ipc.Server(self,host="0.0.0.0",port=ipcport,secret_key="tinoy")
		self.voice_states = {}
		self.guild_count = len((self.guilds))
		self.user_count = len((self.users))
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
		self.guild_count = len((self.guilds))
		self.user_count = len((self.users))
		await self.change_presence(activity=nextcord.CustomActivity(name=next(self.displaying)),status=nextcord.Status.online)

	@change_status.before_loop
	async def wait(self):
		await self.wait_until_ready()

	async def on_ready(self):
		print('Bot đang đăng nhập vào {0.user}'.format(self))
		print("Bot có lỗi không? :0")
		print("===========================")
		self.on_time = (datetime.datetime.now(datetime.timezone.utc))
		
		self.remove_command("help")
		helpcog = self.get_cog("InfoBot")
		self.help_command = TinoyHelp(helpcog=helpcog)

		self.change_status.start()
		self.ipc.update_endpoints()

	async def on_disconnect(self):
		self.on_time = None
		self.change_status.stop()

	async def on_ipc_ready(self):
		print("Ipc đang chạy...")

	async def on_ipc_error(self,endpoint,error):
		print(f"{endpoint} đã xảy ra lỗi: {error}")