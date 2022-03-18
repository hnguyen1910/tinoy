import random
import datetime
import nextcord
import requests
import datetime
import json
import os
from nextcord.ext import commands,activities
from nextcord import Member,Embed,Color,File
from asyncio import sleep
from cogs.event import event
import func
import aiohttp
from PIL import Image,ImageFont,ImageDraw
import textwrap
from test import Act
async def mobile_check(ctx):
	return True

class DABtn(nextcord.ui.View):
	def __init__(self,embed:Embed):
		super().__init__()
		self.embed = embed

	@nextcord.ui.button(label="Avatar máy chủ",style=nextcord.ButtonStyle.secondary,emoji="📁")
	async def callback(self,button,interaction):
		if button.label == "Avatar máy chủ":
			self.embed.set_image(url=self.embed.user.display_avatar.url)
			await interaction.message.edit(embed=self.embed)
			button.label = "Avatar cá nhân"
		else:
			button.label = "Avatar máy chủ"
			self.embed.set_image(url=self.embed.user.avatar.url)
			await interaction.message.edit(embed=self.embed)


class Fun(commands.Cog,description="Những lệnh vui nhộn"):
	def __init__(self,bot:commands.Bot):
		self.bot = bot
		self.session = aiohttp.ClientSession()
		self.bot.snipe = {}

	def cog_unload(self):
		self.bot.loop.create_task(self.session.close())

	def cog_check(self,ctx):
		return True

		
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
	async def randomn(self,ctx, num: int):
		if num is None:
			num = 6
		await ctx.send('**Yay yay yay,số may mắn của bạn là** ' +str(random.randint(0, num + 1)))
			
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
		
	@event()
	async def on_message_delete(self,ctx):
		time1 = ctx.created_at
		time9 = time1.tzinfo
		time2 = datetime.datetime.now(time9)
		time3= time2 - time1
		time4 = round(time3.total_seconds())
		time5 = func.convert.parse_duration(time4)	
		time0 = str(time5) + " trước"
		if ctx.attachments:
			image = ctx.attachments[0]
			self.bot.snipe[str(ctx.channel.id)] = ctx.content,ctx.author,time0,image.proxy_url,ctx.id
		else:
			self.bot.snipe[str(ctx.channel.id)] = ctx.content,ctx.author,time0,ctx.id

			
	@commands.command()
	async def snipe(self,ctx):
		have_image = False
		try:
			try:
				content, author, time, image,id= self.bot.snipe[str(ctx.channel.id)]
				have_image= True
			except:
				content,author,time,id = self.bot.snipe[str(ctx.channel.id)]
		except:
			await ctx.send("Không tìm thấy tin nhắn hay hình ảnh đã xoá nào ở đây cả ")
			return
		if have_image == True:
			snem = Embed(description=f"{content}\n[Link ảnh]({image})")
			snem.set_footer(text=" | ID tin nhắn: {0}\nID người gửi {1}".format(id,author.id))
			snem.set_author(name=f"Gửi bởi {author} lúc {time}", icon_url=author.avatar)
			snem.set_image(url=image)	
			await ctx.send(embed=snem)
		else:
			snem = Embed(description=content)
			snem.set_footer(text="ID tin nhắn: {0}\nID người gửi {1}".format(id,author.id))
			snem.set_author(name=f"Gửi bởi {author} vào {time}", icon_url=author.avatar)
			await ctx.send(embed=snem)

	@commands.group()
	async def keobuabao(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send("Có hai cách chơi:\n-r(bot chọn giùm bạn)\n-p <player1> <player2>(bạn và đối thủ tự chọn)")

	@keobuabao.command()
	async def r(self,ctx):
		list= ["kéo ✌️","búa ✊","bao✋"]
		k = random.choice(list)
		await ctx.send(f"{ctx.author.mention} đã ra **{k}**")

	@keobuabao.command()
	async def p(self,ctx,player1:Member,player2:Member):
		pem = Embed(title="Chọn thứ bạn muốn ra")
		pem.set_footer(text="✌️:kéo | ✊:búa | ✋:bao")
		pem.set_author(name=f"Yêu cầu từ server {ctx.guild.name}",icon_url=ctx.guild.icon)
		def check(reaction,user):
			return user
		
		try:
			mes1 = await player1.send(f"{player1.mention}",embed=pem)
		except:
			pass

	@commands.command()
	async def choose(self,ctx,soluong,*,choices:str):
		try:
			soluong = int(soluong)
		except:
			await ctx.send("Lỗi,vui lòng nhập số chứ không phải là chữ")
			return 
		choices = func.str_to_list(choices,",")
		k = random.choices(choices,k=soluong)
		ak = ",".join(k)
		await ctx.send(f"Tôi chọn {ak}")

	@commands.command()
	async def gif(self,ctx,*,search=None):
		apikey = os.getenv("gipfy_api")
		embed = Embed(color=Color.random())
		if search is None:
			url = f"https://api.giphy.com/v1/gifs/random?api_key={apikey}"
			async with self.session.get(url) as response:
				data = json.loads(await response.text())
				embed.set_image(url=data['data']['images']['original']['url'])
		else:
			search.replace(' ', '+')
			async with self.session.get('http://api.giphy.com/v1/gifs/search?q=' + search + '&api_key=' + apikey + '&limit=10') as response:
				data = json.loads(await response.text())
				gif_choice = random.randint(0, 9)
				embed.set_image(url=data['data'][gif_choice]['images']['original']['url'])
		await ctx.send(embed=embed)
				
	@commands.command(aliases=['av', 'ava'])
	async def avatar(self,ctx, user:nextcord.User = None):
		if user is None:
			user = ctx.author
		in_guild = True
		try:
			if type(user) != nextcord.Member:
				member = await commands.MemberConverter.convert(ctx,user)
		except Exception as e:
			in_guild = False
			raise e
		if in_guild:
			name = f"{member.display_name}({member.name})" if member.display_name != member.name else member.name
			em = Embed(timestamp=nextcord.utils.utcnow())
			em.set_author(name=f"Avatar của {name}")
			em.set_image(url=member.avatar.url)
			em.user = member
			await ctx.send(embed=em,view=DABtn(em))

			
		else:await ctx.send("Rơi vào trường hợp 2")
		await ctx.send("Đang thử nghiệm lệnh...")

	@commands.group()
	async def dog(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)
		
	@dog.command(name="speak")
	async def dog_speak(self,ctx,*,msg):
		font = ImageFont.truetype("PatrickHand-Regular.ttf", 50)
		img = Image.open("image/dog.jpeg")
		cx, cy = (350, 230)
		lines = textwrap.wrap(msg, width=20)
		w, h = font.getsize(msg)
		y_offset = (len(lines)*h)/2
		y_text = cy-(h/2) - y_offset
		for line in lines:
			draw = ImageDraw.Draw(img)
			w, h = font.getsize(line)
			draw.text((cx-(w/2), y_text), line, (0, 0, 0), font=font)
			img.save(f"image/users/dog-{ctx.author.id}.jpg")
			y_text += h
		with open(f"image/users/dog-{ctx.author.id}.jpg", "rb") as f:
			img = File(f)
			await ctx.send(file=img)
			import os
			os.unlink(f"image/users/dog-{ctx.author.id}.jpg")

	@dog.command(name="pic")
	async def dog_pic(self,ctx):
		async with aiohttp.ClientSession() as cs:
			key = os.getenv("dog_api_key")
			header = {"x-api-key":key}
			param = {"size":"full","format":"json"}
			async with cs.get("https://api.thedogapi.com/v1/images/search",headers=header,params=param) as r:
				j = await r.json()
				em = Embed(title="Một chú chó cho bạn đây!",timestamp=datetime.datetime.utcnow())
				em.set_image(url=j[0]["url"])
				await ctx.send(embed=em)

	@commands.group(name="playvc")
	@commands.guild_only()
	@commands.check(mobile_check)
	async def play_in_vc(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)

	@play_in_vc.command(name="youtube")
	async def act_ytb(self,ctx,channel:nextcord.VoiceChannel=None):
		if channel is None:
			if not ctx.author.voice or not ctx.author.voice.channel:
				await ctx.send("Vui lòng vào một kênh voice hoặc tag một kênh voice nào đó để tạo game")
				return
			else:
				channel = ctx.author.voice.channel
		try:
			inv_link = await channel.create_activity_invite(activities.Activity.youtube)
			
		except Exception as e:
			await ctx.send(e)
			return
		em = Embed(title="UwU!!!!!",description=f"{ctx.author.mention} đã bắt đầu Watch Together")
		em.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/ytb.jpg?ik-sdk-version=javascript-1.4.3&updatedAt=1647142470778")
		em.set_footer(text="Lưu ý: Có thể chức năng này sẽ không thể hoạt động trên điện thoại")
		em.set_author(name=ctx.author,icon_url=ctx.author.avatar.url)
		em.add_field(name="Cách tham gia?",value="Nhấn vào nút bên dưới! 👇",inline=False)
		view = nextcord.ui.View(timeout=180)
		view.add_item(nextcord.ui.Button(label="Vào game",style=nextcord.ButtonStyle.link,url=str(inv_link)))
		await ctx.send(embed=em,view=view)

	@play_in_vc.command(name="sketch")
	async def act_sketch(self,ctx,channel:nextcord.VoiceChannel=None):
		if channel is None:
			if not ctx.author.voice or not ctx.author.voice.channel:
				await ctx.send("Vui lòng vào một kênh voice hoặc tag một kênh voice nào đó để tạo game")
				return
			else:
				channel = ctx.author.voice.channel
		try:
			inv_link = await channel.create_activity_invite(activities.Activity.sketch)
		except Exception as e:
			await ctx.send(e)
			return

		em = Embed(title="UwU!!!!!",description=f"{ctx.author.mention} đã bắt đầu Sketch Heads")
		em.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/sketch.png?ik-sdk-version=javascript-1.4.3&updatedAt=1647144533238")
		em.set_author(name=ctx.author,icon_url=ctx.author.avatar.url)
		em.add_field(name="Cách tham gia?",value="Nhấn vào nút bên dưới! 👇",inline=False)
		em.set_footer(text="Lưu ý: Có thể chức năng này sẽ không thể hoạt động trên điện thoại")
		view = nextcord.ui.View(timeout=180)
		view.add_item(nextcord.ui.Button(label="Vào game",style=nextcord.ButtonStyle.link,url=str(inv_link)))
		await ctx.send(embed=em,view=view)

	@play_in_vc.command(name="")
	async def act_sketch(self,ctx,channel:nextcord.VoiceChannel=None):
		if channel is None:
			if not ctx.author.voice or not ctx.author.voice.channel:
				await ctx.send("Vui lòng vào một kênh voice hoặc tag một kênh voice nào đó để tạo game")
				return
			else:
				channel = ctx.author.voice.channel
		try:
			inv_link = await channel.create_activity_invite(activities.Activity.sketch)
		except Exception as e:
			await ctx.send(e)
			return

		em = Embed(title="UwU!!!!!",description=f"{ctx.author.mention} đã bắt đầu Sketch Heads")
		em.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/sketch.png?ik-sdk-version=javascript-1.4.3&updatedAt=1647144533238")
		em.set_author(name=ctx.author,icon_url=ctx.author.avatar.url)
		em.add_field(name="Cách tham gia?",value="Nhấn vào nút bên dưới! 👇",inline=False)
		em.set_footer(text="Lưu ý: Có thể chức năng này sẽ không thể hoạt động trên điện thoại")
		view = nextcord.ui.View(timeout=180)
		view.add_item(nextcord.ui.Button(label="Vào game",style=nextcord.ButtonStyle.link,url=str(inv_link)))
		await ctx.send(embed=em,view=view)
	
	@commands.group()
	async def cat(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)


def setup(bot):
	bot.add_cog(Fun(bot))