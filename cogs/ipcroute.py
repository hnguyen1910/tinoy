from nextcord.ext import commands,ipc
import os
import aiosqlite

dprefix = str(os.getenv("prefix"))


class IpcRoutes(commands.Cog):
	def __init__(self,bot:commands.Bot):
		self.bot = bot

	@ipc.server.route()
	async def get_command_count(self,abc="abc"):
		commands = self.bot.commands
		return len(commands)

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
			
		async with aiosqlite.connect("./databases/tinoy.db") as db:
			async with db.cursor() as cursor:
				await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild.id,))
				data = await cursor.fetchone()
				if data:
					prefix = str(data[0])
				else:
					await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",(dprefix,guild.id,))
					await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild.id,))
					data = await cursor.fetchone()
					if data:
						prefix = str(data[0])
					else:
						prefix = dprefix
			await db.commit()
		ic = guild.icon.url if guild.icon else "https://ik.imagekit.io/tcdn/cdn/noimagesv"
		gsn = (guild.name[:25] + '...') if len(guild.name) > 28 else guild.name
		guild_data = {"name":guild.name,"shortname":gsn,"id":guild.id,"prefix":prefix,"icon":ic}
		print(guild_data)
		return dict(guild_data)
	
	@ipc.server.route()
	async def fetch_guild_data(self,data):
		guild = await self.bot.fetch_guild(data.guild_id)
		if guild is None:
			return None
			
		async with aiosqlite.connect("./databases/tinoy.db") as db:
			async with db.cursor() as cursor:
				await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild.id,))
				data = await cursor.fetchone()
				if data:
					prefix = str(data[0])
				else:
					await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",(dprefix,guild.id,))
					await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild.id,))
					data = await cursor.fetchone()
					if data:
						prefix = str(data[0])
					else:
						prefix = dprefix
			await db.commit()
		ic = guild.icon.url if guild.icon is not None else "https://ik.imagekit.io/tcdn/cdn/noimagesv"

		guild_data = {"name":guild.name,"id":guild.id,"prefix":prefix,"icon":ic}
		return dict(guild_data)


def setup(bot):
	bot.add_cog(IpcRoutes(bot))