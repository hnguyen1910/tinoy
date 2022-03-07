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