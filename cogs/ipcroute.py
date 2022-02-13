from nextcord.ext import commands,ipc
import func

class IpcRoutes(commands.Cog):
	def __init__(self,bot:commands.Bot):
		self.bot = bot

	@ipc.server.route()
	async def get_user_count(self,abc="abc"):
		users = self.bot.users
		count = len(users)
		return count
		
	@ipc.server.route()
	async def get_guild_count(self,abc="abc"):
		guilds = self.bot.guilds
		count = len(guilds)
		return count

	@ipc.server.route()
	async def get_member_count(self,guild_id:int):
		guild = self.bot.get_guild(guild_id)
		count = guild.member_count
		return count

	@ipc.server.route()
	async def get_guild_ids(self,data=None):
		guilds = []
		for guild in self.bot.guilds:
			guilds.append(guild.id)
		return guilds

	@ipc.server.route()
	async def get_guild_data(self,data):
		guild = self.bot.get_guild(data.guild_id)
		if guild is None:
			return None
		data = func.readjson("userdata/prefix.json")
		if str(guild.id) not in data:
			prefix = "t!"
		else:
			prefix= str(data[str(guild.id)])
		guild_data = {
			"name":guild.name,
			"id":guild.id
		}
		return guild_data


def setup(bot):
	bot.add_cog(IpcRoutes(bot))