"""
	Công cụ cần thiết.
"""
from time import time
from typing import Coroutine
from humanfriendly import parse_timespan

async def timed(coro:Coroutine) -> tuple:
        """Time the execution of a coroutine."""

        start = time()
        result = await coro
        end = time()

        return (result, f"{(end - start) * 1000:.2f}ms")

class convert:
	"""
	Một class dùng để chuyển hoá các kiểu
	"""
	def time(time):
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

	def timecall(time):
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