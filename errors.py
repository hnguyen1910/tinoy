import nextcord
import asyncio
import requests

class MainError(Exception):
	def __init__(self,message):
		self.mess = message
		super().__init__(message)

	@property
	def message(self):
		return self.mess

	def __str__(self):
		return f"Đã xảy ra lỗi: {self.mess}"

class WebServerError(MainError):
	pass

class VoiceError(Exception):
	pass


class ContextError(nextcord.DiscordException):
	def __init__(self,ctx:nextcord.ext.commands.Context,message:str=None):
		self.msg = message
		self._ctx = ctx
		super().__init__(message)
		asyncio.run(self.send_error)

	def __str__(self):
		return f"Đã có lỗi xảy ra: {self.msg}"

	async def send_error(self):
		await self._ctx.send(f"Đã có lỗi xảy ra: {self.msg}")

class LowPermission(ContextError):
	async def send_error(self):
		await self._ctx.send(f"Bot thiếu quyền hoặc role của bot thấp hơn role của người dùng")

class MissingPermission(LowPermission):
	pass

class MustStop(Exception):
	pass

class RateLimited(MainError):
	def __init__(self):
		r = requests.head(url="https://discord.com/api/v1")
		try:
			time = round(int(r.headers["Retry-After"]) / 60)
		except:
			return
		super().__init__(f"Bạn đã bị rate limit,thử lại sau {time} phút")


from nextcord.ext.commands import CommandError

class ExistsTrigger(CommandError):
	def __init__(self):
		self.message="Trigger đã có sẵn"
		super().__init__(self.message)