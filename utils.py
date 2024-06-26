"""
	Công cụ cần thiết.
"""
import os
import aiosqlite
from time import time
from typing import Coroutine
from humanfriendly import parse_timespan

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
	if guild_id == "DIRECT_MESSAGE":
		return pf
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cursor:
			await cursor.execute("SELECT prefix FROM guilds WHERE guild = ?",(guild_id,))
			data = await cursor.fetchone()
			if data:
				prefix = str(data[0])
				return prefix
			else:
				await cursor.execute("INSERT INTO guilds (prefix,guild) VALUES(?,?)",(pf,guild_id,))
				await cursor.execute("SELECT prefix FROM guilds WHERE guild = ?",(guild_id,))
				await db.commit()
				data = await cursor.fetchone()
				if data:
					prefix = str(data[0])
					return prefix
				else:
					return pf
				
async def update_prefix(newprefix,guild_id):
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cs:
			await cs.execute("SELECT prefix FROM guilds WHERE guild = ?",(guild_id,))
			data = await cs.fetchone()
			if data:
				await cs.execute("UPDATE guilds SET prefix = ? WHERE guild = ?",(newprefix,guild_id,))
			else:
				await cs.execute("INSERT INTO guilds (prefix,guild) VALUES (?,?)",(newprefix,guild_id,))
		await db.commit()

async def set_logging(channel_id,guild_id,bot=None):
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cursor:
			await cursor.execute("SELECT channel FROM logging WHERE guild = ?",(guild_id,))
			data = await cursor.fetchone()
			if data:
				await cursor.execute("UPDATE logging SET channel = ? WHERE guild = ?",(channel_id,guild_id,))
				try:
					await cursor.execute("SELECT channel FROM logging WHERE guild = ?",(guild_id,))
					data = await cursor.fetchone()
					if bot != None:
						channel = bot.get_channel(data[0])
						await channel.send("**TEST MESSAGE:** logging channel set successfully")
				except Exception as e:
					raise e
			else:
				await cursor.execute("INSERT INTO logging (channel,guild) VALUES (?,?)",(channel_id,guild_id,))
				try:
					await cursor.execute("SELECT channel FROM logging WHERE guild = ?",(guild_id,))
					data = await cursor.fetchone()
					if bot != None:
						channel = bot.get_channel(data[0])
						await channel.send("**TEST MESSAGE:** logging channel set successfully")
				except Exception as e:
					raise e
		await db.commit()