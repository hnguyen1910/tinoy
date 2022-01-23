import random
import datetime
import nextcord
import requests
import json
from nextcord.ext import commands
from nextcord import Member,Embed,Color
from asyncio import sleep

class Fun(commands.Cog,description="Những lệnh vui nhộn"):
	def __init__(self,bot):
		self.bot = bot
	@commands.command(aliases=['love'],description="Hai bạn có yêu nhau không?? ❤️")
	async def ship(self,ctx,member: Member = None,member2: Member = None):
		if member == None:
			await ctx.send('Vui lòng tag một hoặc hai người để ship!')
		elif member2 == None:
			member2 = ctx.author
		else:
			phantram = random.randint(0, 101)
			lem = Embed(title='Liệu hai bạn có hợp nhau?')
			lem.add_field(name='{} 💕{}'.format(member.name, member2.name),value='Đang phân tích dữ liệu...',inline=False)
			message = await ctx.send(embed=lem)
			loveem = Embed(title='Liệu hai bạn có hợp nhau không?',color=Color.from_rgb(252, 3, 169))
			loveem.add_field(name='{} 💕 {}'.format(member.name, member2.name),value='- - - - - - - - - -',inline=False)
			loveem.set_footer(text=f'Đã đo vào lúc {datetime.datetime.utcnow()}')
			if int(phantram) == 0:
				loveem.add_field(name='🖤🖤🖤🖤🖤',value='Tệ hại!Chỉ số của hai bạn là 0%',inline=False)
			elif int(phantram) <= 20:
				loveem.add_field(name='❤️🖤🖤🖤🖤',value='Có vẻ như hai bạn không hợp nhau lắm,chỉ số của hai bạn là {}%'.format(phantram),inline=False)
			elif int(phantram) <= 40:
				loveem.add_field(name='❤️❤️🖤🖤🖤',value='Hai bạn chỉ nên làm bạn thôi :(,chỉ số của hai bạn là {}%'.format(phantram),inline=False)
			elif int(phantram) <= 60:
				loveem.add_field(name='❤️❤️❤️🖤🖤',value='Ba trái tim!Hai bạn thật sự khá hợp nhau á,chỉ số của hai bạn là {}%'.format(phantram),inline=False)
			elif int(phantram) <= 80:
				loveem.add_field(name='❤️❤️❤️❤️🖤',value='Độ hợp nhau của hai bạn quá cao,đã gần chạm đến tuyệt đối! Ăn mừng đi, chỉ số của hai bạn là {}%'.format(phantram),inline=False)
			elif int(phantram) <= 100:
				loveem.add_field(name='❤️❤️❤️❤️❤️',value='UwU,hai bạn quá hợp nhau rồi,cưới luôn chờ chi nữa.Chỉ số của hai bạn là {}%'.format(phantram),inline=False)
			elif int(phantram) == 101:
				loveem.add_field(name='❤️‍🔥❤️‍🔥❤️‍🔥❤️‍🔥❤️‍🔥',value='ÓwÓ.Unbelivible,hai bạn đã chạm ngưỡng max của tình yêu!!!!.Chỉ số của hai bạn là 101%',inline=False)
			await sleep(5)
			await message.edit(embed=loveem)
				
	@commands.command(aliases=['random', 'rd'])
	async def randomn(ctx, num1: int):
		if num1 is None:
			num1 = 6
		await ctx.send('**Yay yay yay,số may mắn của bạn là** ' +str(random.randint(0, num1 + 1)))
			
	@commands.command(aliases=['howgay', 'gay', 'gr', 'bd', 'bede'])
	async def gayrate(self,ctx, member: nextcord.Member = None):
		if member == None:
			member = ctx.author
		gayrate = random.randint(0, 101)
		gayem = Embed(title="Cỗ máy đo độ bê đê",description=f"🏳️‍🌈Chỉ số gay của {member.name} là {gayrate}% 🏳️‍🌈")
		await ctx.send(embed=gayem)

	@commands.command(help="Chọn ra một người trong một reaction của một tin nhắn")
	async def randomuser(self,ctx,emoji,count:int,mesid:int):
		msg = ctx.fetch_message(mesid)
		for reaction in msg.reactions:
			if str(reaction.emoji) == str(emoji):
				reactions = reaction.users().flatten()
				mention = []
				for _ in range(count):
					winner = random.choice(reactions)
					reactions.remove(winner)
					mention.append(winner.mention)

				if mention is not None:
					wstring = ",".join(mention)
					await ctx.send("Tôi chọn...{}".format(wstring))

	@commands.command()
	async def sametag(self,ctx):
		embed = Embed(title="Những người cùng tag với bạn")
		embed.set_author(name=f"Tag của bạn là: #{ctx.author.discriminator}",icon_url=ctx.author.avatar)
		listfordes = []
		for member in ctx.guild.members:
			if member.discriminator == ctx.author.discriminator:
				listfordes.append(f"{member.name}#{member.discriminator}")
		listfordes.remove(f"{ctx.author.name}#{ctx.author.discriminator}")
		embed.description = "\n".join(listfordes) or "Không có ai cùng tag với bạn cả"
		await ctx.send(embed=embed)

	@commands.command()
	async def meme(self,ctx):
		url = "https://meme-api.herokuapp.com/gimme"
		api = requests.request("GET",url)
		j = api.json()
		poster = j["author"]
		memeurl = j["url"]
		title = j["title"]
		subreddit = j["subreddit"]
		link = j["postLink"]
		memeem = Embed(title=title,description=f"[Link]({link})")
		memeem.set_image(url=memeurl)
		memeem.set_author(name=poster)
		memeem.set_footer(text=f"Reddit:{subreddit} | API: {url}")
		await ctx.send(embed=memeem)
			

def setup(bot):
	bot.add_cog(Fun(bot))