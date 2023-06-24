from nextcord.ext import commands
import nextcord

class NSFW(commands.Cog,description="Bạn phải trên 18+ mới được xem cái này >:("):
	def __init__(self,bot):
		self.bot = bot
		
	@commands.command()
	@commands.is_nsfw()
	async def nsfw(self,ctx):
		import aiohttp
		url = "https://neko-love.xyz/api/v1/nekolewd"
		async with aiohttp.ClientSession() as cs:
			async with cs.get(url) as r:
				j = await r.json()
				em = nextcord.Embed()
				em.set_image(url=j["url"])
				await ctx.send(embed=em)

	@nsfw.error
	async def nsfw_error(self,ctx,error):
		if isinstance(error,commands.NSFWChannelRequired):
			await ctx.send("Lệnh này chỉ được đung trong kênh NSFW")
		else:
			await ctx.send("Đã có lỗi xảy ra...")
			raise error

def setup(bot):
	bot.add_cog(NSFW(bot))
