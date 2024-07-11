"""
	Công cụ cần thiết.
"""

import os
import datetime
import aiosqlite
import googletrans
from time import time
from typing import Coroutine
from humanfriendly import parse_timespan
from nextcord import Interaction,Embed,Message,Color
from nextcord.ui import Modal,TextInput

pf = os.getenv("prefix",".")

async def timed(coro:Coroutine) -> tuple:
        """Tính thời gian chạy của một coroutine."""

        start = time()
        result = await coro
        end = time()

        return (result, f"{(end - start) * 1000:.2f}ms")

class convert:
	"""
	Class chứa các lệnh chuyển thời gian
	"""
	def timetosecs(time):
		"""
		Chuyển đổi thời gian từ thời gian viết tắt sang giây
		VD:
		1m = 60 (giây)
		2s = 2 (giây)
		...
		"""
		time = time.lower()
		afterconv = parse_timespan(time)
		return afterconv

	def timetocall(time):
		"""
		Chuyển thời gian viết tắt sang cách gọi của tiếng Việt
		"""
		time = time.lower()
		listtime = {'s':' giây','m':' phút','h':' giờ','d':' ngày'}
		count = len(time) - 1
		timecall = listtime.get(time[count])
		number = time[:-1]
		afterconv = str(number) + str(timecall)
		if afterconv is not None:
			return afterconv
		else:
			raise ValueError("Bạn đã nhập sai gi đó")
			
	def parse_duration(duration: int):
		"""
		Chuyển giây sang cách viết tắt
		"""
		minutes, seconds = divmod(duration, 60)
		hours, minutes = divmod(minutes, 60)
		days, hours = divmod(hours, 24)
		duration = []
		if days > 0:
			duration.append('{}d'.format(days))
		if hours > 0:
			duration.append('{}h'.format(hours))
		if minutes > 0:
			duration.append('{}m'.format(minutes))
		if seconds > 0:
			duration.append('{}s'.format(seconds))
		return ','.join(duration)
	
async def get_prefix(guild_id="DIRECT_MESSAGE"):
	"""
	Dùng để nhận custom prefix cho máy chủ bất kì
	"""
	if guild_id == "DIRECT_MESSAGE":
		return pf
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cursor:
			await cursor.execute("SELECT prefix FROM guilds WHERE guild = ?",(guild_id,))
			data = await cursor.fetchone()
			if data and data[0] != None:
				prefix = str(data[0])
				return prefix
			else:
				await cursor.execute("INSERT INTO guilds (prefix,guild) VALUES(?,?)",(pf,guild_id,))
				await cursor.execute("SELECT prefix FROM guilds WHERE guild = ?",(guild_id,))
				await db.commit()
				data = await cursor.fetchone()
				if data and data[0] != None:
					prefix = str(data[0])
					return prefix
				else:
					return pf
				
async def update_prefix(newprefix,guild_id):
	"""
	Đặt/Cập nhật prefix cho máy chủ 
	"""
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cs:
			await cs.execute("SELECT prefix FROM guilds WHERE guild = ?",(guild_id,))
			data = await cs.fetchone()
			if data and data[0] != None:
				await cs.execute("UPDATE guilds SET prefix = ? WHERE guild = ?",(newprefix,guild_id,))
			else:
				await cs.execute("INSERT INTO guilds (prefix,guild) VALUES (?,?)",(newprefix,guild_id,))
		await db.commit()

async def set_logging(channel_id,guild_id,bot=None):
	"""
	Đặt/Cập nhật kênh log cho máy chủ
	"""
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cursor:
			await cursor.execute("SELECT log FROM guilds WHERE guild = ?",(guild_id,))
			data = await cursor.fetchone()
			if data and data[0] != None:
				await cursor.execute("UPDATE guilds SET log = ? WHERE guild = ?",(channel_id,guild_id,))
				try:
					await cursor.execute("SELECT log FROM guilds WHERE guild = ?",(guild_id,))
					data = await cursor.fetchone()
					if bot != None and data[0]:
						channel = bot.get_channel(data[0])
						await channel.send("**TEST MESSAGE:** logging channel set successfully")
				except Exception as e:
					raise e
			else:
				await cursor.execute("INSERT INTO guilds (log,guild) VALUES (?,?)",(channel_id,guild_id,))
				try:
					await cursor.execute("SELECT log FROM guilds WHERE guild = ?",(guild_id,))
					data = await cursor.fetchone()
					if bot != None and data[0]:
						channel = bot.get_channel(data[0])
						await channel.send("**TEST MESSAGE:** logging channel set successfully")
				except Exception as e:
					raise e
		await db.commit()

class TransModal(Modal):
	def __init__(self,mes:Message):
		self.mes = mes
		super().__init__(title="Translator 101",timeout=60*5,auto_defer=False)
		self.lang = TextInput(label="Ngôn ngữ",placeholder="nhập 'help' để xem ds ngôn ngữ")
		self.add_item(self.lang)

	async def callback(self,inter:Interaction):
		lang = str(self.lang.value)
		if lang == "help":
			str_of_lang = ""
			for i in range(len(googletrans.LANGUAGES)):
				dict_lang = googletrans.LANGUAGES
				code = list(dict_lang.keys())[i]
				lang = list(dict_lang.values())[i]
				str_of_lang += f"{code}: {lang}\n"
			em = Embed(title="Các ngôn ngữ hiện đang hỗ trợ",description=str_of_lang)
			await inter.followup.send(embed=em,ephemeral=True)
			return
		else:
			try:
				trans = googletrans.Translator(raise_exception=True)
				try:
					k = trans.translate(text=str(self.mes.content),dest=lang)
				except Exception as e:
					await inter.followup.send(content='Bạn đã nhập sai ngôn ngữ! Để xem ngôn ngữ hỗ trợ,hãy nhập "help" vào khung "Ngôn ngữ" vào bảng | {}'.format(e),ephemeral=True)
					return
				transem = Embed(description=k.text,color=Color.blue(),timestamp=datetime.datetime.now(datetime.timezone.utc))
				transem.set_author(name=f'{inter.user.name} đã dùng lệnh dịch!',icon_url=inter.user.avatar.url)
				oritext = self.mes.content if len(self.mes.content) < 20 else self.mes.content[0:17] + '...'
				transem.set_footer(text=f'Được dịch từ *{oritext}*')
				await inter.followup.send(embed=transem,ephemeral=True)
			except Exception as e:
				print(e)
				await inter.followup.send(e,ephemeral=True)

def get_file_size(file_path):
	"""
	Dùng để tính toán kích cỡ tệp
	"""

	if not os.path.isfile(file_path):
		return
	file_info = os.stat(file_path)
	num = file_info.st_size

	for x in ['bytes', 'KB', 'MB', 'GB', 'TB']:
		if num < 1024.0:
			return "%3.1f %s" % (num, x)
		num /= 1024.0
