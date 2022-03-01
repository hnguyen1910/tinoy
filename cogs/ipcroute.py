from nextcord.ext import commands,ipc
import func
import aiosqlite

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
			
		async with aiosqlite.connect("databases/prefixes.sqlite") as db:
			async with db.cursor() as cursor:
				await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild.id,))
				data = await cursor.fetchone()
				if data:
					prefix = str(data[0])
				else:
					await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",("t!",guild.id,))
					await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild.id))
					data = await cursor.fetchone()
					if data:
						prefix = str(data[0])
					else:
						prefix = "t!"
			await db.commit()
		guild_data = dict(name=guild.name,id=guild.id,prefix=prefix)
		return guild_data

	@ipc.server.route()
	async def send_logs(self,**kwargs):
		channel = self.bot.get_channel(924299120225681438)
		await channel.send(kwargs)

def setup(bot):
	bot.add_cog(IpcRoutes(bot))