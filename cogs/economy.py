import os
import json
import random
import nextcord
from aiosqlite import connect
from asyncio import sleep
from nextcord.ext import commands
from random import randint,choice
from nextcord import Embed,Color
import func




class Economy(commands.Cog,description="Các lệnh liên quan đến Ticoin"):
	def __init__(self, bot):
		self.bot = bot
		
	cashdata = {}

	def savecash():
		with open("userdata/cash.json", "w+") as f:
			json.dump(cashdata, f)

	@commands.Cog.listener()
	async def on_ready(self):
		global cashdata
		await func.create_table("money"," user INTEGER money_count INTEGER")
		try:
			with open('userdata/cash.json') as f:
				cashdata = json.load(f)
		except FileNotFoundError:
			print('Lỗi hệ thống tiện tệ!\nLời nhắn: Cái file cash.json đâu rồi :/')
			cashdata = {}
		
	@commands.command(aliases=['money', 'cash', 'balance', 'tien'],description="Xem ví tiền của bản thân hoặc người khác")
	async def bal(self,ctx, mem: nextcord.Member = None):
		id = str(ctx.author.id)
		if id not in cashdata:
			await ctx.send('Bạn chưa mở tài khoản!Hãy dùng lệnh {}motaikhoan để mở tài khoản!'.format(ctx.prefix))
		elif mem == None:
			id = str(ctx.author.id)
			await ctx.send('💵 || Bạn đang có **{} Ticoin** trong tài khoản '.format(cashdata[id]))
		else:
			id = str(mem.id)
			await ctx.send('💵 || **{}** đang có **{} Ticoin** trong tài khoản '.format(mem.name, cashdata[id]))
			
	@commands.command(description="Dùng lệnh này để gia nhập vào nơi kì diệu của Ticoin")
	async def motaikhoan(self,ctx):
		id = str(ctx.author.id)
		if id not in cashdata:
			cashdata[id] = 0
			message = await ctx.send('Đang mở tài khoản...')
			await sleep(5)
			await message.edit(content='Bạn đã mở tài khoản thành công!')
			self.savecash()
		else:
			message1 = await ctx.send('Đang mở tài khoản...')
			await sleep(5)
			await message1.edit(content='Khoan đã,bạn đã có tài khoản rồi mà :/')
			
	@commands.command(aliases=['chuyentien', 'give'],description="Chuyển Ticoin cho người khác")
	async def transfer(self,ctx, other: nextcord.Member, amounts: int):
		this = str(ctx.author.id)
		that = str(other.id)
		if this not in cashdata:
			await ctx.send('Bạn chưa mở tài khoản!Vui lòng mở bằng lệnh {}motaikhoan'.format(ctx.prefix))
		elif that not in cashdata:
			await ctx.send('Người bạn chuyển vẫn chưa mở tài khoản :/')
		elif cashdata[this] < amounts:
			await ctx.send('Bạn không có đủ Ticoin để chuyển!')
		else:
			cashdata[this] -= amounts
			cashdata[that] += amounts
			await ctx.send('💳 || Đã chuyển thành công **{} Ticoin** cho **{}**'.format(amounts, other.name))
			self.savecash()
			


	@commands.command(aliases=['lamviec', 'dilam', 'lv', 'dl', 'kiemtien', 'kt'],description="Làm việc chăm chỉ để có Ticoin")
	@commands.cooldown(1, 10, commands.BucketType.user)
	async def work(self,ctx):
		cashdata = self.cashdata
		id = str(ctx.author.id)
		if id not in cashdata:
			await ctx.send('Bạn chưa có tài khoản!Hãy mở bằng lệnh {}motaikhoan'.format(ctx.prefix))
		else:
			listwork = [
            'đi nhổ cỏ và được trả', 'đi chơi và lụm được',
            'móc túi quần cũ và lấy được', 'đi làm việc và nhận được',
            'đập ống heo và lấy được', 'đánh bài và thắng được',
            'làm việc nhà và được mẹ thưởng'
        ]
			ranwork = choice(listwork)
			ranmoney = randint(0, 100)
			await ctx.send('Bạn đã {} {} Ticoin'.format(ranwork, ranmoney))
			cashdata[id] += ranmoney
			self.savecash()
			
	@commands.command(aliases=['anxin', 'ax'],description="Không làm mà đòi có ăn thì đi ăn xin đi :))")
	@commands.cooldown(1, 10, commands.BucketType.user)
	async def beg(self,ctx):
		cashdata = self.cashdata
		id = str(ctx.author.id)
		if id not in cashdata:
			await ctx.send('Bạn chưa có tài khoản,vui lòng dùng lệnh {}motaikhoan để mở '.format(ctx.prefix))
		else:
			luckybag = ['normal', 'many', 'nothing']
			choibeg = random.choices(luckybag, weights=[5,2,1],k=1)
			if choibeg == "normal":
				ranbeg = randint(1, 100)
				await ctx.send('Bạn đã đi ăn xin và nhận được {} Ticoin'.format(ranbeg))
				cashdata[id] += ranbeg
				self.savecash()
			elif choibeg == "many":
				begem = Embed(title='HẢO THẬT ĐẤY!')
				begem.add_field(name='- - - - - - - - - -',value='Bạn đi ăn xin và gặp chủ bot và nhận được 1000 Ticoin!Cơ hội gặp là 10%,bạn rất may mắn đấy :D',inline=False)
				await ctx.send('Hảo hán!', embed=begem)
				cashdata[id] += 1000
				self.savecash()
			else:
				await ctx.send('Đỉnh cao của sự xui xẻo đây roài! Bạn đi ăn xin và thu về tay trắng :/')

	@commands.command(aliases=["chơi bài","cards"])
	async def choibai(self,ctx,tiencuoc=None):
		if tiencuoc == "all":
			if 10000 > cashdata[str(ctx.author.id)]:
				tiencuoc = cashdata[str(ctx.author.id)]
			else:
				tiencuoc = 10000
		if tiencuoc == None:
			tiencuoc = 1
		id = str(ctx.author.id)
		try:
			tiencuoc = int(tiencuoc)
		except:
			await ctx.send("Bạn phải nhập một số tự nhiên hoặc 'all'" )
			return
		if id not in cashdata:
			await ctx.send("Bạn chưa mở tài khoản :/ ")
		elif tiencuoc > int(cashdata[id]):
			await ctx.send("Bạn làm gì có nhiều tiền như thế :v")
		elif tiencuoc < 100:
			await ctx.send("Cược ít quá,chơi lớn hơn đi :)")
		elif tiencuoc > 10000:
			await ctx.send("Úi giồi ôi,cược nhiều quá sao tui trả nổi :/")
		else:
			me = []
			dealer = []
			while len(dealer) != 3:
				dealer.append(int(randint(0,10)))
			while len(me) != 3:
				me.append(int(randint(0,10)))
			sumd = sum(dealer)
			summ = sum(me)
			summ1 = int(me[0]) + int(me[1])
			if sum(dealer) >= 10:
				sumd = sum(dealer)- 10
			if sum(me) >= 10: 
				summ = sum(me) - 10
			if sum(dealer) >= 20:
				sumd = sum(dealer) - 20
			if sum(me) >= 20:
				summ = sum(me) - 20
			if summ1 >= 10:
				summ1 = int(summ1) - 10
			if summ1 >= 20:
				summ1 = int(summ1) - 20
			if sum(dealer) >= 30:
				sumd = sum(dealer) - 30
			if sum(me) >= 30:
				summ = sum(me) - 30
			if dealer[0] == 0:
				choice = ["J","Q","K"]
				dealer[0] = random.choice(choice)
			elif dealer[1] == 0:
				choice = ["J","Q","K"]
				dealer[1] = random.choice(choice)
			elif dealer[2] == 0:
				choice = ["J","Q","K"]
				dealer[2] = random.choice(choice)
			elif me[0] == 0:
				choice = ["J","Q","K"]
				me[0] = random.choice(choice)
			elif me[1] == 0:
				choice = ["J","Q","K"]
				me[1] = random.choice(choice)
			elif me[2] == 0:
				choice = ["J","Q","K"]
				me[2] = random.choice(choice)
			elif dealer[0] == 1:
				dealer[0] = "A"
			elif dealer[1] == 1:
				dealer[1] = "A"
			elif dealer[2] == 1:
				dealer[2] = "A"
			elif me[0] == 1:
				me[0] = "A"
			elif me[1] == 1:
				me[1] = "A"
			elif me[2] == 1:
				me[2] = "A"
			embed = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ")
			embed.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
			embed.add_field(name=f"Đối thủ:?", value="?,?,?", inline=False)
			embed.add_field(name=f"Bạn: {summ1}", value=f"{me[0]},{me[1]},?", inline=False)
			embed.set_footer(text="Ván bài vẫn đang diễn ra...Cược x2 bằng 👊")
			msg = await ctx.send(embed=embed)
			await msg.add_reaction("👊")
			await msg.add_reaction("❌")
			def check(reaction,user):
				return user == ctx.author and str(reaction.emoji) in ["👊","❌"]
			reaction,user = await self.bot.wait_for("reaction_add",check=check)
			if str(reaction.emoji) == "👊":
				if int(tiencuoc) * 2 > cashdata[id]:
					await ctx.send("Rất tiếc...Bạn không đủ Ticoin để cược x2 ")
				else:
					tiencuoc = int(tiencuoc) * 2
					
			if summ < sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ",color=Color.red())
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
				embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}",inline=False)
				embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
				embed1.set_footer(text='Bạn đã thua trận đấu này')
				cashdata[id] -= tiencuoc
				self.savecash()
			elif summ > sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ",color=Color.green())
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
				embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}")
				embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
				embed1.set_footer(text='Bạn đã thắng trận đấu này')
				cashdata[id] += tiencuoc
				self.savecash()
			elif summ == sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ")
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
				embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}")
				embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
				embed1.set_footer(text="Trận đấu này kết quả là HOÀ")
			await msg.edit(embed=embed1)
				
	@choibai.error
	async def cb_error(self,ctx,error):
		if isinstance(error,commands.MissingRequiredArgument):
			await ctx.send("Bạn đang ghi thiếu một thử gì đó (: (tiền cược)")
		else:
			raise error

def setup(bot):
	bot.add_cog(Economy(bot))
