print("running in Test mode...")

import nextcord
print(nextcord.__version__)
print(nextcord.version_info)

class Convert:
	def __init__(self,join,created):
		self.join = join
		self.created = created

	@classmethod
	async def convert(cls,ctx,argument):
		member = await nextcord.ext.commands.MemberConvert(ctx,argument)
		return cls(member.joined_at,member.created_at)

	@property
	def delta(self):
		return self.created - self.join

join = "john"
created = "jojo"
print(Convert(join,created).delta)