import nextcord
from asyncio import sleep
from nextcord import Embed,Color
from nextcord.ext import commands
from aiohttp import ClientSession
from io import BytesIO
from func import in_math


class Other(commands.Cog):
	def __init__(self,bot):
		self.bot = bot

	@commands.command()
	async def typing(self,ctx,time:int=10):
		await ctx.send("Tôi sẽ cố gõ hết sức!")

		async with ctx.typing():
			await sleep(time)
		await ctx.send("Xong")

	@commands.command(hidden=True)
	@commands.is_owner()
	async def listguild(self,ctx):
		message = []
		for guild in self.bot.guilds:
			message.append(f"{guild.name}:  {guild.id}")
			emguild = Embed(title="List Of Guilds",color=Color.random(),description="\n".join(message))
		await ctx.send(embed=emguild)

	@commands.command(aliases=["stealemo","cuopemoji","cuopemo","emoadd"])
	async def stealemoji(self,ctx,url,*,name):
		guild = ctx.guild
		async with ClientSession() as cs:
			async with cs.get(url) as r:
				try:
					convert = BytesIO(await r.read())
					evalue = convert.getvalue()
					if r.status in range(200,200):
						try:
							emoji = await guild.create_custom_emoji(name=name,image=evalue)
							await ctx.send(f"👍 | Đã thêm emoji thành công!Nó đây: {emoji}")
						except Exception as e:
							return await ctx.send(f"Hình như emoji của server đã đầy rồi :/ \nLỗi nè:{e}")
						await cs.close()
					else:
						await ctx.send(f"Link website không thể xử lý | Phản hồi: {r.status}")
				except nextcord.HTTPException as e:
						await ctx.send(f"Link này bị gì ấy | {e}")



	@commands.command()
	@commands.check(in_math)
	async def math(self,ctx,num1:int,math,num2:int):
		try:
			num1 = int(num1)
			num2 = int(num2)
		except:
			await ctx.send("Bạn đã nhập một số không hợp lệ,vui lòng thử lại")
			return
		if math == "+" :
			kq = str(num1+num2)
		elif math == "-":
			kq = str(num1 - num2)
		elif math == "x":
			kq = str(num1 * num2)
		elif math == ":":
			kq = str(num1 / num2)
		await ctx.send(f"Kết quả là: {kq}")
	@math.error
	async def math_error(self,ctx,error):
		if isinstance(error,commands.errors.CheckFailure):
			await ctx.send("Bạn đã nhập sai cú pháp hoặc phép tính!\nCú pháp: t!math <num1> <dấu> <num2>\n(Các dấu là : [+,-,x,:])")
		else:
			raise error

def setup(bot):
	bot.add_cog(Other(bot))