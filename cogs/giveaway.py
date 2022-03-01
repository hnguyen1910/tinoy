import datetime
import random
import os
import nextcord
from asyncio import sleep
from nextcord import Embed,Color
from nextcord.ext import commands,tasks
from func import convert



class Giveaway(commands.Cog):
	def __init__(self,bot):
		self.bot = bot
		self.ended = {}

	def cog_unload(self):
		self.ended = {}

	@commands.group(aliases=["ga"])
	async def giveaway(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)
		
	@giveaway.command(name='start', aliases=["s"])
	async def start(self,ctx, time, sowin, *, prize):
		sowin = int(sowin.replace("w", " "))
		counter = convert.timecall(time)
		try:
			seconds = convert.time(time)
		except:
			return await ctx.send('Bạn đã nhập thời gian không hợp lệ!')
		await ctx.message.delete()
		giveawayembed = Embed(title="{}".format(prize),colour=Color.green())
		giveawayembed.add_field(name="Tổ chức bởi:",value=f"{ctx.author.mention}",inline=False)
		giveawayembed.set_footer(text="Kết thúc vào {}".format(counter))
		giveawayembed.set_author(name='Một giveaway mới đã được tạo!')
		if seconds < 5:
			await ctx.send("Thời gian giveaway tối thiểu là trên 5s,nếu dưới 5s sao tui pick ga đc >:(")
		elif seconds > 2592000:
			return await ctx.send("Thời gian giveaway tối đa là 30d")
		msg = await ctx.send(embed=giveawayembed)
		await msg.add_reaction("🎉")
		await sleep(seconds)
		if self.ended[msg.id] is True:
			return
		msg = await msg.channel.fetch_message(msg.id)
		url = msg.jump_url
		for reaction in msg.reactions:
			if reaction.emoji == "🎉":
				users = await reaction.users().flatten()
				users.remove(self.bot.user)
				mention = []
				try:
					for _ in range(sowin):
						winner = random.choice(users)
						users.remove(winner)
						mention.append(winner.mention)
						if mention is not None:
							winner_string = " ,".join(mention)
							endembed = Embed(title="{}".format(prize),color=Color.gold(),timestamp=datetime.datetime.utcnow())
							endembed.add_field(name=f"Người thắng cuộc: {winner_string}\n\nTổ chức bởi: {ctx.author.mention} ",value="- - - - - - - - - -",inline=False)
							endembed.set_author(name='Giveaway đã kết thúc')
							endembed.set_footer(text="Đã kết thúc vào {} trước".format(counter))
							await msg.edit(embed=endembed)
							jumpembed = Embed(description=f"[Link giveaway]({url})")
							await ctx.send("Chúc mừng {} đã thắng {} tổ chức bởi {2.author.mention}".format(winner_string, prize,ctx),embed=jumpembed)
							self.ended[msg.id] = True
				except:
					nowinembed = Embed(title='Giveaway đã kết thúc',description='Không có ai thắng cả',timestamp=datetime.datetime.utcnow())
					nowinembed.add_field(name="Tổ chức bởi {}".format(ctx.author.mention), value="- - - - - - - - - -", inline=False)
					nowinembed.set_footer(text=f"Giveaway đã kết thúc vào {counter} trước")
					await msg.edit(embed=nowinembed)
					jumpemnowin = Embed(description=f"[Link đến tin nhắn]({msg.jump_url})")
					await ctx.send("Giveaway tổ chức bởi {ctx.author.mention} đã kết thúc,không có người thắng",embed=jumpemnowin)
					self.ended[msg.id] = True
					
	@start.error
	async def ga_error(self,ctx, error):
		if isinstance(error, commands.MissingRequiredArgument):
			await ctx.send('Hình như bạn đã ghi thiếu gì đó :/')
		elif isinstance(error, commands.errors.BadArgument):
			await ctx.send('Có vẻ như bạn đã ghi sai gì đó,hãy nhớ là: \n **Cú pháp:** '+ctx.prefix+'ga <thoigian> <songuoithang><phanthuong> \n **Lưu ý:** <thoigian> phải là một số + [s,m,h,d],chữ khác và những kí tự khác sẽ dẫn đến lỗi này \n Mong bạn sài bot vui vẻ')
		else:
			raise error

	@giveaway.command(aliases=["rr"])
	async def reroll(self,ctx,id,channel:nextcord.TextChannel=None):
		if channel is None:
			channel = ctx.channel
		try:
			message=await channel.fetch_message(id)
		except:
			await ctx.send("Đã xảy ra lỗi,có thể bạn đã nhập sai ID tin nhắn hoặc tin nhắn ấy không ở trong kênh này.")
			return
		if message.author != self.bot.user:
			await ctx.send("Đây không phải là tin nhắn của bot!")
			return
		if self.ended[message.id] is not False:
			await ctx.send("GA này chưa kết thúc")
			return
		for reaction in message.reactions:
			if str(reaction.emoji) == "🎉":
				users = await reaction.users().flatten()
				users.remove(self.bot.user)
				uhwinner = random.choice(users)
				winner = uhwinner.mention
				link = message.jump_url
				em = Embed(description=f"[Link tới tin nhắn]({link})")
				em.set_author(name=f"Reroll bởi {ctx.author}",icon_url=ctx.author.avatar)
				em.set_footer(text=f"Reroll lúc {nextcord.utils.utcnow()}",icon_url=ctx.guild.icon)
				await ctx.send(f"Người thắng mới là: {winner}",embed=em)


	@giveaway.command()
	async def end(self,ctx,id,channel:nextcord.TextChannel=None):
		if channel is None:
			channel = ctx.channel
		await ctx.send("Lệnh còn thử nghiệm,vui lòng thử lại sau")
		try:
			msg = channel.fetch_message(id)
		except:
			await ctx.send("Không thể fetch ID hoặc tin nhắn đó không có trong channel này")
			return
		if self.ended[msg.id] is True:
			await ctx.send("GA này đã kết thúc rồi")
			return
		url = msg.jump_url
		for reaction in msg.reactions:
			if reaction.emoji == "🎉":
				users = await reaction.users().flatten()
				users.remove(self.bot.user)
				mention = []
				try:
					for _ in range(sowin):
						winner = random.choice(users)
						users.remove(winner)
						mention.append(winner.mention)
						if mention is not None:
							winner_string = " ,".join(mention)
							endembed = Embed(title="{}".format(prize),color=Color.gold(),timestamp=datetime.datetime.utcnow())
							endembed.add_field(name=f"Người thắng cuộc: {winner_string}\n\nTổ chức bởi: {ctx.author.mention} ",value="- - - - - - - - - -",inline=False)
							endembed.set_author(name='Giveaway đã kết thúc')
							endembed.set_footer(text="Đã kết thúc vào {} trước".format(counter))
							await msg.edit(embed=endembed)
							jumpembed = Embed(description=f"[Link giveaway]({url})")
							await ctx.send("Chúc mừng {} đã thắng {} tổ chức bởi {2.author.mention}".format(winner_string, prize,ctx),embed=jumpembed)
							self.ended[msg.id] = True

def setup(bot):
	bot.add_cog(Giveaway(bot))
