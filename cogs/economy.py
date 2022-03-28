import os
import json
import random
import nextcord
import aiosqlite
from asyncio import sleep
from nextcord.ext import commands
from random import randint,choice
from nextcord import Embed,Color
import func




class Economy(commands.Cog,description="Các lệnh liên quan đến Ticoin"):
	def __init__(self, bot):
		self.bot = bot

	def savecash():
		return
		
	@commands.command(aliases=['money', 'cash', 'balance', 'tien'],help="Xem ví tiền của bản thân hoặc người khác")
	@commands.cooldown(1,5,commands.BucketType.user)
	async def bal(self,ctx, mem: nextcord.Member = None):
		if mem == None:
			id = ctx.author.id
			bal = await func.get_balance(id)
			await ctx.send('💵 || Bạn đang có **{} Ticoin** trong tài khoản '.format(bal))
		else:
			id = mem.id
			bal = await func.get_balance(id)
			await ctx.send('💵 || **{}** đang có **{} Ticoin** trong tài khoản '.format(mem.name, bal))

	@commands.command(aliases=['chuyentien', 'give'],help="Chuyển Ticoin cho người khác")
	@commands.cooldown(1,5,commands.BucketType.user)
	async def transfer(self,ctx, other: nextcord.Member, amounts: int):
		this = ctx.author.id
		that = other.id
		mybal = await func.get_balance(this)
		otherbal = await func.get_balance(that)
		if mybal < amounts:
			await ctx.send('Bạn không có đủ Ticoin để chuyển!')
			return
		else:
			await func.update_balance(this,int(mybal - amounts))
			await func.update_balance(that,int(otherbal + amounts))
			await ctx.send('💳 || Đã chuyển thành công **{} Ticoin** cho **{}**'.format(amounts, other.name))
			


	@commands.command(aliases=['lamviec', 'dilam', 'lv', 'dl', 'kiemtien', 'kt'],help="Làm việc chăm chỉ để có Ticoin")
	@commands.cooldown(1, 10, commands.BucketType.user)
	async def work(self,ctx):
		id = ctx.author.id
		mybal = await func.get_balance(id)
		listwork = [ 'đi nhổ cỏ và được trả', 'đi chơi và lụm được','móc túi quần cũ và lấy được', 'đi làm việc và nhận được','đập ống heo và lấy được', 'đánh bài và thắng được','làm việc nhà và được mẹ thưởng']
		ranwork = choice(listwork)
		ranmoney = randint(0, 100)
		await ctx.send('Bạn đã {} {} Ticoin'.format(ranwork, ranmoney))
		await func.update_balance(id,int(mybal + ranmoney))
			
	@commands.command(aliases=['anxin', 'ax'],help="Không làm mà đòi có ăn thì đi ăn xin đi :))")
	@commands.cooldown(1, 10, commands.BucketType.user)
	async def beg(self,ctx):
		id = ctx.author.id
		mybal = await func.get_balance(id)
		luckybag = ['normal', 'nothing','many',"ohno"]
		choibeg = random.choices(luckybag, weights=[50,10,5,1],k=1)[0]
		if choibeg == "normal":
			ranbeg = randint(1, 100)
			await ctx.send('Bạn đã đi ăn xin và nhận được {} Ticoin'.format(ranbeg))
			await func.update_balance(id,int(mybal + ranbeg))
		elif choibeg == "many":
			begem = Embed(title='HẢO THẬT ĐẤY!')
			begem.add_field(name='- - - - - - - - - -',value='Bạn đi ăn xin và gặp chủ bot và nhận được 1000 Ticoin!Cơ hội gặp là 10%,bạn rất may mắn đấy :D',inline=False)
			await ctx.send('Hảo hán!', embed=begem)
			await func.update_balance(id,int(mybal + 1000))
		elif choibeg == "ohno":
			ran = random.randint(0,100)
			await ctx.send(f"Oh no,bạn đã bị cướp **{ran} Ticoin** trong lúc ăn xin rồi!")
			await func.update_balance(id,int(mybal - ran))
		else:
			await ctx.send('Đỉnh cao của sự xui xẻo đây roài! Bạn đi ăn xin và thu về tay trắng :/')

	@commands.command(aliases=["gamble","bc"],help="Muốn làm giàu nhanh? Hãy cờ bạc (:")
	@commands.cooldown(1,5,commands.BucketType.user)
	async def baicao(self,ctx,tiencuoc=None):
		id = ctx.author.id
		bal = await func.get_balance(id)
		if tiencuoc == "all":
			if 10000 > bal:
				tiencuoc = bal
			else:
				tiencuoc = 10000
		if tiencuoc is None:
			tiencuoc = 100
		try:
			tiencuoc = int(tiencuoc)
		except:
			await ctx.send("Bạn phải nhập một số tự nhiên hoặc 'all'" )
			return
		if tiencuoc > bal:
			await ctx.send("Bạn làm gì có nhiều tiền như thế :v")
		elif tiencuoc <= 1:
			await ctx.send("Cược ít quá,chơi lớn hơn đi :)")
		elif tiencuoc >= 10000:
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
				if int(tiencuoc) * 2 > bal:
					await ctx.send("Rất tiếc...Bạn không đủ Ticoin để cược x2 ")
				else:
					tiencuoc = int(tiencuoc) * 2
					
			if summ < sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ",color=Color.red())
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
				embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}",inline=False)
				embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
				embed1.set_footer(text='Bạn đã thua trận đấu này')
				await func.update_balance(id, int(bal - tiencuoc))
			elif summ > sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ",color=Color.green())
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
				embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}")
				embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
				embed1.set_footer(text='Bạn đã thắng trận đấu này')
				await func.update_balance(id,int(bal + tiencuoc))
			elif summ == sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ")
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
				embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}")
				embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
				embed1.set_footer(text="Trận đấu này kết quả là HOÀ")
			await msg.edit(embed=embed1)
				
	@baicao.error
	async def cb_error(self,ctx,error):
		if isinstance(error,commands.MissingRequiredArgument):
			await ctx.send("Bạn đang ghi thiếu một thử gì đó (: (tiền cược)")
		else:
			raise error

def setup(bot):
	bot.add_cog(Economy(bot))

