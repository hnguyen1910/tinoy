import os
import json
import random
import nextcord
import aiosqlite
import asyncio
import datetime
from asyncio import sleep
from nextcord.ext import commands
from random import randint as randomer
from random import choice,randint
from nextcord import Embed,Color
import func
#from func import randomer
from image.data.dice import dice
from typing import Literal,Optional

cur = os.getenv('currency','NC0in')
min_cur = 100
max_cur = 50000

class TaixiuView(nextcord.ui.View):
	def __init__(self,ctx):
		super().__init__()
		self.value = None
		self.context = ctx

	@nextcord.ui.button(label="Tài (>10)")
	async def cb1(self,button,interaction):
		ctx = self.context
		if interaction.user != ctx.author:
			await interaction.send(f"Đây là màn chơi của {ctx.author.mention}!!!",ephemeral=True)
			return
		self.value = "tài"
		self.stop()
		await interaction.send("Bạn đã chọn **tài**,đang lắc xúc sắc...",ephemeral=True)

	@nextcord.ui.button(label="Xỉu (<=10)")
	async def cb2(self,button,interaction):
		ctx = self.context
		if interaction.user != ctx.author:
			await interaction.send(f"Đây là màn chơi của {ctx.author.mention}!!!",ephemeral=True)
			return
		self.value = "xỉu"
		self.stop()
		await interaction.send("Bạn đã chọn **xỉu**,đang lắc xúc sắc...",ephemeral=True)

	async def on_timeout(self):
		self.stop()


class Economy(commands.Cog,description=f"Các lệnh liên quan đến {cur}"):
	def __init__(self, bot):
		self.bot = bot

	async def cog_before_invoke(self,ctx):
		await ctx.send("⚠️**TẤT CẢ MỌI TÀI SẢN ĐỀU LÀ ẢO.CHỈ ĐỂ GIẢI TRÍ**⚠️")

		
	@commands.command(aliases=['money', 'cash', 'balance', 'tien'],help="Xem ví tiền của bản thân")
	@commands.cooldown(1,5,commands.BucketType.user)
	async def bal(self,ctx, mem: nextcord.Member = None):
		id = ctx.author.id
		bal = await func.get_balance(id)
		await ctx.send(f'💵 || Bạn đang có **{bal} {cur}** trong tài khoản ')

		# * DISABLED 
		# if mem == None:
		# 	id = ctx.author.id
		# 	bal = await func.get_balance(id)
		# 	await ctx.send(f'💵 || Bạn đang có **{bal} {cur}** trong tài khoản ')
		# else:
		# 	id = mem.id
		# 	bal = await func.get_balance(id)
		# 	await ctx.send(f'💵 || **{mem.name}** đang có **{bal} {cur}** trong tài khoản ')

	@commands.command(aliases=['chuyentien', 'give'],description=f"Chuyển {cur} cho người khác")
	@commands.cooldown(1,5,commands.BucketType.user)
	async def transfer(self,ctx, other: nextcord.Member, amounts: int):
		this = ctx.author.id
		that = other.id
		mybal = await func.get_balance(this)
		otherbal = await func.get_balance(that)
		if mybal < amounts:
			await ctx.send(f'Bạn không có đủ {cur} để chuyển!')
			return
		else:
			await func.update_balance(this,int(mybal - amounts))
			await func.update_balance(that,int(otherbal + amounts))
			await ctx.send('💳 || Đã chuyển thành công **{} {}** cho **{}**'.format(amounts,cur, other.name))
			


	@commands.command(aliases=['lamviec', 'dilam', 'lv', 'dl', 'kiemtien', 'kt'],help=f"Làm việc chăm chỉ để có {cur}")
	@commands.cooldown(1, 10, commands.BucketType.user)
	async def work(self,ctx):
		id = ctx.author.id
		mybal = await func.get_balance(id)
		listwork = [ 'đi nhổ cỏ và được trả', 'đi chơi và lụm được','móc túi quần cũ và lấy được', 'đi làm việc và nhận được','đập ống heo và lấy được', 'đánh bài và thắng được','làm việc nhà và được mẹ thưởng',"đòi nợ và đòi thành công được",'bán acc phi phai và nhận được',"bán acc bờ lóc phờ rút và nhận được"]
		ranwork = choice(listwork)
		ranmoney = randint(0,200)
		await ctx.send('Bạn đã {} {} {}'.format(ranwork, ranmoney,cur))
		await func.update_balance(id,int(mybal + ranmoney))
			
	@commands.command(aliases=['anxin', 'ax'],help="Không làm mà đòi có ăn thì đi ăn xin đi :))")
	@commands.cooldown(1, 10, commands.BucketType.user)
	async def beg(self,ctx):
		id = ctx.author.id
		mybal = await func.get_balance(id)
		luckybag = ['normal', 'nothing','many',"ohno"]
		choibeg = random.choices(luckybag, weights=[50,10,5,1],k=1)[0]
		if choibeg == "normal":
			ranbeg = randint(1, 200)
			await ctx.send('Bạn đã đi ăn xin và nhận được {} {}'.format(ranbeg,cur))
			await func.update_balance(id,int(mybal + ranbeg))
		elif choibeg == "many":
			begem = Embed(title='HẢO THẬT ĐẤY!')
			begem.add_field(name='- - - - - - - - - -',value=f'Bạn đi ăn xin và gặp chủ bot và nhận được 1500 {cur}!Cơ hội gặp là 10%,bạn rất may mắn đấy :D',inline=False)
			await ctx.send('Hảo hán!', embed=begem)
			await func.update_balance(id,int(mybal + 1000))
		elif choibeg == "ohno":
			ran = random.randint(0,100)
			await ctx.send(f"Oh no,bạn đã bị cướp **{ran} {cur}** trong lúc ăn xin rồi!")
			await func.update_balance(id,int(mybal - ran))
		else:
			await ctx.send('Đỉnh cao của sự xui xẻo đây roài! Bạn đi ăn xin và thu về tay trắng :/')

	@commands.command(aliases=["gamble","bc"],help="Muốn làm giàu nhanh? Hãy cờ bạc (: (không khuyến khích)")
	@commands.cooldown(1,5,commands.BucketType.user)
	async def baicao(self,ctx,tiencuoc=None):
		mybal = await func.get_balance(ctx.author.id)
		if tiencuoc == "all":
			if max_cur < mybal:
				tiencuoc = max_cur
			else:
				tiencuoc = int(mybal)
		if tiencuoc is None:
			tiencuoc = 100
		try:
			tiencuoc = int(tiencuoc)
		except:
			await ctx.send("Bạn phải nhập một số tự nhiên hoặc 'all'" )
			return
		if tiencuoc > mybal:
			await ctx.send("Bạn làm gì có nhiều tiền như thế :v")
			return
		elif tiencuoc < min_cur:
			await ctx.send(f"Cược ít quá,chơi lớn hơn đi :).Tối thiểu đặt cược {min_cur} {cur}")
			return
		elif tiencuoc > max_cur:
			await ctx.send(f"Úi giồi ôi,cược nhiều quá sao tui trả nổi :/.Tối đa đặt cược là {max_cur} {cur}")
			return
		else:
			me = []
			dealer = []
			while len(dealer) != 3:
				dealer.append(func.randomer(0,10))
			while len(me) != 3:
				me.append(func.randomer(0,10))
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
			embed.set_author(name=f"{ctx.author} đã cược {tiencuoc} {cur} để cờ bạc!",icon_url=ctx.author.avatar)
			embed.add_field(name=f"Đối thủ:?", value="?,?,?", inline=False)
			embed.add_field(name=f"Bạn: {summ1}", value=f"{me[0]},{me[1]},?", inline=False)
			embed.set_footer(text="Ván bài vẫn đang diễn ra...Cược x2 bằng 👊")
			msg = await ctx.send(embed=embed)
			await msg.add_reaction("👊")
			await msg.add_reaction("❌")
			def check(reaction,user):
				return user == ctx.author and str(reaction.emoji) in ["👊","❌"]
			try:
				reaction,user = await self.bot.wait_for("reaction_add",check=check,timeout=180)
			except asyncio.TimeoutError:
				await msg.edit(content="Bạn đã mất quá lâu để phản hồi.Bạn sẽ không bị **Mất tiền** cho trận đấu này")
				return
			if str(reaction.emoji) == "👊":
				if int(tiencuoc) * 2 > mybal:
					await ctx.send("Rất tiếc...Bạn không đủ {cur} để cược x2 ")
				else:
					tiencuoc = int(tiencuoc) * 2
					
			if summ < sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ",color=Color.red())
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} {cur} để cờ bạc!",icon_url=ctx.author.avatar)
				embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}",inline=False)
				embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
				embed1.set_footer(text='Bạn đã thua trận đấu này')
				await func.update_balance(ctx.author.id, int(mybal - tiencuoc))
			elif summ > sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ",color=Color.green())
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} {cur} để cờ bạc!",icon_url=ctx.author.avatar)
				embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}")
				embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
				embed1.set_footer(text='Bạn đã thắng trận đấu này')
				await func.update_balance(ctx.author.id,int(mybal + tiencuoc))
			elif summ == sumd:
				embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ")
				embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} {cur} để cờ bạc!",icon_url=ctx.author.avatar)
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

	@commands.command(aliases=["dice","xucsac","xúc_sắc"])
	@commands.cooldown(1,5,commands.BucketType.user)
	async def chanle(self,ctx,tiencuoc):
		mybal = await func.get_balance(ctx.author.id)
		if tiencuoc == "all":
			if max_cur < mybal:
				tiencuoc = max_cur
			else:
				tiencuoc = int(mybal)
		if tiencuoc is None:
			tiencuoc = 100
		try:
			tiencuoc = int(tiencuoc)
		except:
			await ctx.send("Bạn phải nhập một số tự nhiên hoặc 'all'" )
			return
		if tiencuoc > mybal:
			await ctx.send("Bạn làm gì có nhiều tiền như thế :v")
			return
		elif tiencuoc < min_cur:
			await ctx.send(f"Không có tiền bài đặt cờ bạc.(:")
			return
		elif tiencuoc > max_cur:
			await ctx.send(f"Úi giồi ôi,cược nhiều quá sao tui trả nổi :/.Tối đa đặt cược là {max_cur} {cur}")
			return
		em = Embed(description="Đang lắc xúc sắc...",timestamp=datetime.datetime.utcnow())
		em.set_author(name=f"Xúc sắc của {ctx.author.name}",icon_url=ctx.author.avatar.url)
		em.set_image(url="https://ik.imagekit.io/tcdn/cdn/diceroll_ymcpaZ97r.gif?ik-sdk-version=javascript-1.4.3&updatedAt=1648643216756")
		em.set_footer(text="Chẵn: thắng, lẻ: thua")
		msg = await ctx.send(embed=em)
		await sleep(5)
#		all_num = [1,2,3,4,5,6]
#		num = random.choices(all_num,weights=[1,2,1,2,1,2],k=1)[0]
		num = randomer(1,6)
		emoji = dice[num]
		if num in [2,4,6]:
			em0 = Embed(timestamp=datetime.datetime.utcnow())
			em0.set_author(name=f"Xúc sắc của {ctx.author.name}",icon_url=ctx.author.avatar.url)
			em0.add_field(name=f"{emoji}-{num}",value=f"Bạn đã thắng {tiencuoc} {cur}",inline=False)
			em0.set_footer(text="Chẵn: thắng, lẻ: thua")
			await msg.edit(embed=em0)
			await func.update_balance(ctx.author.id,mybal + tiencuoc)
		elif num in [1,3,5]:
			em0 = Embed(timestamp=datetime.datetime.utcnow())
			em0.set_author(name=f"Xúc sắc của {ctx.author.name}",icon_url=ctx.author.avatar.url)
			em0.add_field(name=f"{emoji}-{num}",value=f"Bạn đã thua {tiencuoc} {cur}",inline=False)
			em0.set_footer(text="Chẵn: thắng, lẻ: thua")
			await func.update_balance(ctx.author.id,mybal - tiencuoc)
			await msg.edit(embed=em0)
			
	@commands.command(aliases=["tx","dice1"])
	async def taixiu(self,ctx,tiencuoc):
		mybal = await func.get_balance(ctx.author.id)
		if tiencuoc == "all":
			if max_cur < mybal:
				tiencuoc = max_cur
			else:
				tiencuoc = int(mybal)
		if tiencuoc is None:
			tiencuoc = 100
		try:
			tiencuoc = int(tiencuoc)
		except:
			await ctx.send("Bạn phải nhập một số tự nhiên hoặc 'all'" )
			return
		if tiencuoc > mybal:
			await ctx.send("Bạn làm gì có nhiều tiền như thế :v")
			return
		elif tiencuoc < min_cur:
			await ctx.send(f"Cược ít quá,chơi lớn hơn đi :).Tối thiểu đặt cược {min_cur} {cur}")
			return
		elif tiencuoc > max_cur:
			await ctx.send(f"Úi giồi ôi,cược nhiều quá sao tui trả nổi :/.Tối đa đặt cược là {max_cur} {cur}")
			return
		view = TaixiuView(ctx)
		msg = await ctx.send(f"Bạn đã đặt cược {tiencuoc} {cur}\nVui lòng chọn tài hoặc xỉu",view=view)
		await view.wait()
		if not view.is_finished():
			await view.wait()
		if view.value is None:
			await msg.edit("Hết giờ! Bạn đã không chọn gì trong 180 giây")
			return
		view.clear_items()
		await msg.edit(" <a:xucsac_roll:960161282693156895> <a:xucsac_roll:960161282693156895> <a:xucsac_roll:960161282693156895>",view=view)
		await sleep(2)
		num1 = randomer(1,6)
		await msg.edit(f"{dice[num1]} <a:xucsac_roll:960161282693156895> <a:xucsac_roll:960161282693156895>")
		await sleep(2)
		num2 = randomer(1,6)
		await msg.edit(f"{dice[num1]} {dice[num2]} <a:xucsac_roll:960161282693156895>")
		await sleep(2)
		num3 = randomer(0,6)
		await msg.edit(f"{dice[num1]} {dice[num2]} {dice[num3]}")
		total_num = num1 + num2 + num3
		async with ctx.channel.typing():
			await ctx.send(f"Tổng: {total_num}")
			await asyncio.sleep(1.5)
			if total_num <= 10:
				#xỉu
				if view.value.lower() == "xỉu":
					await ctx.send(f"Kết quả là **Xỉu**,chúc mừng bạn đã thắng `{tiencuoc}` {cur}")
					await func.update_balance(ctx.author.id,int(mybal + tiencuoc))
				else:
					await ctx.send(f"Kết quả là **Xỉu**,bạn đã mất `{tiencuoc}` {cur}")
					await func.update_balance(ctx.author.id,int(mybal - tiencuoc))
			elif total_num > 10:
				if view.value.lower() == "tài":
					await ctx.send(f"Kết quả là **Tài**,chúc mừng bạn đã thắng `{tiencuoc}` {cur}")
					await func.update_balance(ctx.author.id,int(mybal + tiencuoc))
				else:
					await ctx.send(f"Kết quả là **Tài**,bạn đã mất `{tiencuoc}` {cur}")
					await func.update_balance(ctx.author.id,int(mybal - tiencuoc))

	@commands.command(aliases=["cf","tungxu"])
	async def coinflip(self,ctx,head_or_tail:Literal["head","tail","h","t"],tiencuoc):
		mybal = await func.get_balance(ctx.author.id)
		if tiencuoc == "all":
			if max_cur < mybal:
				tiencuoc = max_cur
			else:
				tiencuoc = int(mybal)
		if tiencuoc is None:
			tiencuoc = 100
		try:
			tiencuoc = int(tiencuoc)
		except:
			await ctx.send("Bạn phải nhập một số tự nhiên hoặc 'all'" )
			return
		if tiencuoc > mybal:
			await ctx.send("Bạn làm gì có nhiều tiền như thế :v")
			return
		elif tiencuoc < min_cur:
			await ctx.send(f"Cược ít quá,chơi lớn hơn đi :).Tối thiểu đặt cược {min_cur} {cur}")
			return
		elif tiencuoc > max_cur:
			await ctx.send(f"Úi giồi ôi,cược nhiều quá sao tui trả nổi :/.Tối đa đặt cược là {max_cur} {cur}")
			return
		if head_or_tail == "head" or head_or_tail == "h":
			cuoc = "head"
		elif head_or_tail == "tail" or head_or_tail == "t":
			cuoc = "tail"
		await ctx.send(f"Bạn đã cược `{tiencuoc}` {cur} và chọn {cuoc}")
		msg = await ctx.send("<a:coinflip:960913814113615912>")
		await sleep(3)
		h = choice(["head","tail"])
		if cuoc == "head":
			if h == "head":
				await msg.edit(content="<:coinhead:960915467189497986>")
				await func.update_balance(ctx.author.id,int(mybal + tiencuoc))
				await ctx.send(f"Kết quả là **{h}**! Bạn đã thắng `{tiencuoc}` {cur}")
			else:
				await msg.edit(content="<:cointail:960915518334857316>")
				await func.update_balance(ctx.author.id,int(mybal - tiencuoc))
				await ctx.send(f"Kết quả là **{h}**! Bạn đã mất `{tiencuoc}` {cur}")
		elif cuoc == "tail":
			if h == "tail":
				await msg.edit(content="<:cointail:960915518334857316>")
				await func.update_balance(ctx.author.id,int(mybal + tiencuoc))
				await ctx.send(f"Kết quả là **{h}**! Bạn đã thắng `{tiencuoc}` {cur}")
			else:
				await msg.edit(content="<:coinhead:960915467189497986>")
				await func.update_balance(ctx.author.id,int(mybal - tiencuoc))
				await ctx.send(f"Kết quả là **{h}**! Bạn đã mất `{tiencuoc}` {cur}")

	@coinflip.error
	async def cf_error(self,ctx,error):
		if isinstance(error,commands.BadLiteralArgument):
			await ctx.send("Bạn phải chọn head(h) hoặc tail(t)")
		else:
			raise error

	@commands.command()
	async def top(self,ctx,mode:Optional[Literal["global","server","g","s"]]="s",limit:Optional[int]=5):
		if mode == "global" or mode == "g":
			top = await func.get_global_leaderboard(self.bot,limit=limit)
			await ctx.send(top)
		elif mode == "server" or mode == "s":
			top = await func.get_server_leaderboard(self.bot,ctx.guild,limit=limit)
			await ctx.send(top)
		await ctx.send(f"**Lệnh vẫn còn trong quá trình thử nghiệm! {ctx.author.mention}**")
		
	@commands.command()
	@commands.cooldown(1, 10, commands.BucketType.user)
	async def baicao(self,ctx,tiencuoc:int):
		mybal = await func.get_balance(ctx.author.id)
		if tiencuoc == "all":
			if max_cur < mybal:
				tiencuoc = max_cur
			else:
				tiencuoc = int(mybal)
		if tiencuoc is None:
			tiencuoc = 100
		try:
			tiencuoc = int(tiencuoc)
		except:
			await ctx.send("Bạn phải nhập một số tự nhiên hoặc 'all'" )
			return
		if tiencuoc > mybal:
			await ctx.send("Bạn làm gì có nhiều tiền như thế :v")
			return
		elif tiencuoc < min_cur:
			await ctx.send(f"Cược ít quá,chơi lớn hơn đi :).Tối thiểu đặt cược {min_cur} {cur}")
			return
		elif tiencuoc > max_cur:
			await ctx.send(f"Úi giồi ôi,cược nhiều quá sao tui trả nổi :/.Tối đa đặt cược là {max_cur} {cur}")
			return
		bcembedcb = Embed(title='Đang phát bài... \n - - - - - - - - - -',description='Số tiền cược: Đang tải...')
		mes = await ctx.send(content='Đang bắt đầu ván bài mới...',embed=bcembedcb)
		await sleep(2)
		bot0 = []
		me = []
		bcembeds = Embed(title='Bấm 👊 để cược gấp 2 lần cho ván này, \n ⛔️ để từ chối',description='Số tiền cược: {}'.format(tiencuoc),color=Color.from_rgb(48,48,48))
		bcembeds.set_author(name='{} đã bỏ {} để chơi bài cào!'.format(ctx.author,tiencuoc), icon_url=ctx.author.avatar.url)
		bcembeds.set_footer(text="JUST FOR FUN")
		while len(bot0) != 3:
			bot0.append(randint(1,10))
			if len(bot0) == 3:
				bcembeds.add_field(name='Đối thủ:', value='X,X,X \n Tổng cộng: ?', inline=False)
		while len(me) != 3:
			me.append(randint(1,10))
			if len(me) == 3:
				bcembeds.add_field(name='Bạn:', value='{},{},X \n Tổng cộng: {}'.format(me[0],me[1],sum(me[0],me[1])), inline=False)
				mess = await mes.edit(embed=bcembeds)
				mess.add_reaction("👊")
				mess.add_reaction("⛔️")
				def check(reaction,user):
					return user == ctx.author and str(reaction.emoji) in ['👊','⛔️']
				try:
					reaction,user = await self.bot.wait_for('reaction_add',check=check,timeout=120)
					if str(reaction.emoji) == '👊':
						mess.clear_reaction()
						x2tien = int(tiencuoc) * 2
						if mybal < x2tien:
							await ctx.send('Bạn không có đủ tiền để cược gấp đôi!!!',delete_after=2)
						else:
							bcembed1 = Embed(title='Bạn đã chọn cược gấp đôi!!!',description='Số tiền cược hiện tại: {}({} x 2 = {})'.format(x2tien,tiencuoc,x2tien))
							bcembed1.set_author(name='{} đã cược {} để chơi bài cào!'.format(ctx.author,tiencuoc), icon_url=ctx.author.avatar.url)
							if sum(me) < sum(bot0):
								bcembed1.add_field(name='Đối thủ đã thắng!', value='{} \n Tổng cộng: {}'.format(bot0,sum(bot0)), inline=False)
								bcembed1.add_field(name=f'Bạn đã thua :/ và mất {x2tien} {cur}', value='{} \n Tổng cộng: {}'.format(me,sum(me)), inline=False)
								func.update_balance(ctx.author.id,int(mybal - x2tien))
								
								await mess.edit(embed=bcembed1)
							elif sum(me) > sum(bot0):
								bcembed1.add_field(name='Đối thủ đã thua', value='{} \n Tổng cộng: {}'.format(bot0,sum(bot0)), inline=False)
								bcembed1.add_field(name=f'Bạn đã thắng và nhận được {x2tien} {cur}'.format(x2tien), value='{} \n Tổng cộng: {}'.format(me,sum(me)), inline=False)
								await mes.edit(embed=bcembed1)
								func.update_balance(ctx.author.id,int(mybal + x2tien))
					else:
						bcembed1 = Embed(title='Bạn đã không chọn cược gấp đôi!!!',description='Số tiền cược hiện tại: {}'.format(tiencuoc,tiencuoc))
						bcembed1.set_author(name='{} đã cược {} để chơi bài cào!'.format(ctx.author,tiencuoc), icon_url=ctx.author.avatar.url)
						if sum(me) < sum(bot0):
							bcembed1.add_field(name='Đối thủ đã thắng!', value='{} \n Tổng cộng: {}'.format(bot0,sum(bot0)), inline=False)
							bcembed1.add_field(name=f'Bạn đã thua :/ và mất {tiencuoc} {cur}', value='{} \n Tổng cộng: {}'.format(me,sum(me)), inline=False)
							func.update_balance(ctx.author.id,int(mybal - tiencuoc))
							
							await mess.edit(embed=bcembed1)
						elif sum(me) > sum(bot0):
							bcembed1.add_field(name='Đối thủ đã thua', value='{} \n Tổng cộng: {}'.format(bot0,sum(bot0)), inline=False)
							bcembed1.add_field(name=f'Bạn đã thắng và nhận được {tiencuoc} {cur}', value='{} \n Tổng cộng: {}'.format(me,sum(me)), inline=False)
							await mes.edit(embed=bcembed1)
							func.update_balance(ctx.author.id,int(mybal + tiencuoc))
				except asyncio.TimeoutError:
					bcembed1 = Embed(title='Bạn đã không chọn cược gấp đôi!!!',description='Số tiền cược hiện tại: {}'.format(tiencuoc,tiencuoc))
					bcembed1.set_author(name='{} đã cược {} để chơi bài cào!'.format(ctx.author,tiencuoc), icon_url=ctx.author.avatar.url)
					if sum(me) < sum(bot0):
						bcembed1.add_field(name='Đối thủ đã thắng!', value='{} \n Tổng cộng: {}'.format(bot0,sum(bot0)), inline=False)
						bcembed1.add_field(name=f'Bạn đã thua :/ và mất {tiencuoc} {cur}', value='{} \n Tổng cộng: {}'.format(me,sum(me)), inline=False)
						func.update_balance(ctx.author.id,int(mybal - tiencuoc))
						
						await mess.edit(embed=bcembed1)
					elif sum(me) > sum(bot0):
						bcembed1.add_field(name='Đối thủ đã thua', value='{} \n Tổng cộng: {}'.format(bot0,sum(bot0)), inline=False)
						bcembed1.add_field(name=f'Bạn đã thắng và nhận được {tiencuoc} {cur}', value='{} \n Tổng cộng: {}'.format(me,sum(me)), inline=False)
						await mes.edit(embed=bcembed1)
						func.update_balance(ctx.author.id,int(mybal + tiencuoc))



def setup(bot):
	bot.add_cog(Economy(bot))

