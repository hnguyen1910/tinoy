import os
import aiosqlite
import nextcord
from nextcord.ext import commands

pf = os.getenv("prefix",".")

class Config(commands.Cog,description="Các lệnh dùng để chỉnh sửa (VD: prefix)"):
	def __init__(self,bot):
		self.bot = bot
		
	@commands.command(aliases=["setlog","setlogchannel","logging"])
	@commands.has_permissions(administrator=True)
	async def logchannel(self,ctx, channel: nextcord.TextChannel):
		async with aiosqlite.connect("databases/logging.sqlite") as db:
			async with db.cursor() as cursor:
				await cursor.execute("SELECT channel FROM logging WHERE guild = ?",(ctx.guild.id,))
				data = await cursor.fetchone()
				if data:
					await cursor.execute("UPDATE logging SET channel = ? WHERE guild = ?",(channel.id,ctx.guild.id,))
					try:
						await cursor.execute("SELECT channel FROM logging WHERE guild = ?",(ctx.guild.id,))
						data = await cursor.fetchone()
						channel = self.bot.get_channel(data[0])
						await channel.send("test")
						await ctx.send(f"Đã đặt kênh log thành {channel.mention}")
					except Exception as e:
						await ctx.send("Đã xảy ra lỗi trong khi channel log")
						raise e
				else:
					await cursor.execute("INSERT INTO logging (channel,guild) VALUES (?,?)",(channel.id,ctx.guild.id,))
					try:
						await cursor.execute("SELECT channel FROM logging WHERE guild = ?",(ctx.guild.id,))
						data = await cursor.fetchone()
						channel = self.bot.get_channel(data[0])
						await channel.send("test")
						await ctx.send(f"Đã đặt kênh log thành {channel.mention}")
					except Exception as e:
						await ctx.send("Đã xảy ra lỗi trong khi set channellog")
						raise e
			await db.commit()

		
	@commands.command(aliases=['sp'])
	@commands.has_permissions(administrator=True)
	async def setprefix(self,ctx, *, newprefix):
		async with aiosqlite.connect("databases/prefixes.sqlite") as db:
			async with db.cursor() as cursor:
				await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(ctx.guild.id,))
				data = await cursor.fetchone()
				if data:
					await cursor.execute("UPDATE prefixes SET prefix = ? WHERE guild = ?",(newprefix,ctx.guild.id,))
					await ctx.send('{} là prefix mới của server!'.format(newprefix))
				else:
					await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES (?,?)",(newprefix,ctx.guild.id,))
					await ctx.send('{} là prefix mới của server!'.format(newprefix))
			await db.commit()
	
	@commands.command()
	async def fixguild(self,ctx):
		async with aiosqlite.connect("databases/prefixes.sqlite") as db:
			async with db.cursor() as cursor:
				await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",(pf,ctx.guild.id))
			await db.commit()

	

def setup(bot):
	bot.add_cog(Config(bot))