from nextcord.ext import commands
from nextcord import Member,Embed,Color


class Emotes(commands.Cog):
	def __init__(self,bot):
		self.bot = bot

	@commands.command(aliases=["hpbd","háp_pi_bớt_đây","chúc_mừng_sinh_nhật","cmsn"],description="Chúc mừng sinh nhật ai đó")
	async def happybirthday(self,ctx,member:Member):
		membername = "bản thân :(("if member == ctx.author else member
		hpbdem = Embed(title="Chúc mừng sinh nhật! | Happy Birthday!")
		hpbdem.set_author(name= f"{ctx.author} đã chúc mừng sinh nhật {membername}!" ,icon_url=ctx.author.avatar)
		hpbdem.set_footer(text="Cre:Tiktok",icon_url=member.avatar )
		hpbdem.set_image(url="https://files.fm/down.php?cf&i=3dx87s858&n=IMG_0461.MP4")
		await ctx.send(embed=hpbdem)

	@happybirthday.error
	async def hpbd_error(self,ctx,error):
		if isinstance(error,commands.MissingRequiredArgument):
			await ctx.send("Bạn phải tag ai đó để chúc mừng sinh nhật họ ")
		else:
			raise error
			
	@commands.command(aliases=['buon'])
	async def sad(self,ctx):
		await ctx.message.delete()
		await ctx.send('Buồn quá 😭')
		
	@commands.command(aliases=['laugh'])
	async def cuoi(self,ctx):
		await ctx.message.delete()
		await ctx.send('Mé nó mắc cười 🤣🤣🤣🤣🤣🤣')

	@commands.command(aliases=["hny","fw"],description="Bắn pháo hoa nào!")
	async def fireworks(self,ctx):
		e = Embed(title="Happy New Year!")
		e.set_image(url="https://ik.imagekit.io/tcdn/cdn/fireworks.gif?ik-sdk-version=javascript-1.4.3&updatedAt=1674318501773")
		await ctx.send(embed=e)

def setup(bot):
	bot.add_cog(Emotes(bot))
