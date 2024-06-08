import random
import datetime
import nextcord
import datetime
import json
import os
from googlesearch import search
from nextcord.ext import commands
from nextcord import Member,Embed,Color,File
from asyncio import sleep
import func
import aiohttp
from PIL import Image,ImageFont,ImageDraw
import textwrap
from func import lock_channel,unlock_channel
from typing import Optional

giphy = os.getenv('giphy_apikey')
# rsa_authkey = os.getenv("rsa_authkey")
prefix = os.getenv("prefix")

class gtnView(nextcord.ui.View):
	def __init__(self):
		super().__init__()

	@nextcord.ui.button(emoji="🗑",style=nextcord.ButtonStyle.red)
	async def gtndel(self,button,inter):
		await inter.channel.purge()
		await inter.delete_original_message()
		self.stop()

	@nextcord.ui.button(emoji="❌")
	async def gtnno(self,button,inter):
		self.stop()

class AVEmbed(Embed):
	def __init__(self,user,*args,**kwargs):
		self.user = user
		super().__init__(*args,**kwargs)

	
async def mobile_check(ctx):
	return True

class DABtn(nextcord.ui.View):
	def __init__(self,embed:Embed):
		super().__init__()
		self.embed = embed

	@nextcord.ui.button(label="Avatar máy chủ",style=nextcord.ButtonStyle.secondary,emoji="📁")
	async def callback(self,button,interaction):
		if button.label == "Avatar máy chủ":
			button.label = "Avatar cá nhân"
			button.emoji = "👥"
			newtitle = self.embed.author.name.replace("cá nhân","máy chủ")
			self.embed.author.name = newtitle
			await interaction.response.edit_message(embed=self.embed)

		else:
			button.label = "Avatar máy chủ"
			button.emoji = "📁"
			self.embed.set_image(url=self.embed.user.avatar.url)
			newtitle = self.embed.author.name.replace("máy chủ","cá nhân")
			self.embed.author.name = newtitle
			await interaction.response.edit_message(embed=self.embed)


class Fun(commands.Cog,description="Những lệnh vui nhộn"):
	def __init__(self,bot:commands.Bot):
		self.bot = bot
		self.bot.snipe = {}

	def cog_check(self,ctx):
		return True
	
	# @commands.command(description='chat với ai')
	# async def ai(self,ctx,*,mes):
	# 	headers = {'Authorization': rsa_authkey}
	# 	async with ctx.typing():
	# 		async with aiohttp.ClientSession(headers=headers) as cs:
	# 			api = f'https://v6.rsa-api.xyz/ai/response?user_id={ctx.user.id}&message={mes}'
	# 			async with cs.get(api) as r:
	# 				j = await r.json()
	# 				await ctx.send(j['message'])
				

	# @commands.command(aliases=["aniart"],description="Gửi cho bạn bức ảnh anime")
	# async def animeart(self,ctx):
	# 	headers = {'Authorization': rsa_authkey}
	# 	async with aiohttp.ClientSession(headers=headers) as cs:

	# 		async with cs.get("https://v6.rsa-api.xyz/anime/art") as r:
	# 			j = await r.json()
	# 			image = j['image']
	# 			if image is None:
	# 				async with cs.get("https://v6.rsa-api.xyz/anime/art") as r2:
	# 					j= await r2.json()
	# 					image = j['image']
	# 			title = j['title']
	# 			link = j['postLink']
	# 			e = Embed(title='AnimeART subreddit',description=f'{title} \n [Link] ({link}) ')
	# 			e.set_author(name=j['author'])
	# 			e.set_image(url=j['image'])
	# 			await ctx.send(embed=e)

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
				
	@commands.command(name="random",aliases=['rd'],description="Chọn ngẫu nhiên một số bất kì")
	async def _random(self,ctx, num: int = 6):
		await ctx.send(f'<a:sparkle:958718759403659365> Số ngẫu nhiên của bạn là **{random.randint(0, num)}** <a:sparkle:958718759403659365>')
			
	@commands.command(aliases=['howgay', 'gay', 'gr'],description="Bạn có bao nhêu phần trăm gay? [ONLY FOR FUN]")
	async def _gay(self,ctx, member: nextcord.Member = None):
		if member == None:
			member = ctx.author
		gayrate = random.randint(0, 101)
		gayem = Embed(title="Cỗ máy đo độ bê đê",description=f"🏳️‍🌈Chỉ số gay của {member.name} là {gayrate}% 🏳️‍🌈")
		gayem.set_footer(text="ONLY FOR FUN!")
		await ctx.send(embed=gayem)

	@commands.command(description="Chọn ra một người trong một reaction của một tin nhắn")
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

	@commands.command(description="Xem những người cùng tag với bạn")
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

	# @commands.command(description="Một meme tiếng anh ngẫu nhiên")
	# async def meme(self,ctx):
	# 	url = "httpa://v6.rsa-api.xyz/reddit/RandomMeme?searchType=hot"
	# 	async with aiohttp.ClientSession() as cs:
	# 		async with cs.get(url) as api:
	# 			j =await api.json()
	# 			poster = j["author"]
	# 			memeurl = j["image"]
	# 			title = j["title"]
	# 			subreddit = j["subreddit"]
	# 			link = j["postLink"]
	# 			memeem = Embed(title=title,description=f"[Link]({link})")
	# 			memeem.set_image(url=memeurl)
	# 			memeem.set_author(name=poster)
	# 			memeem.set_footer(text=f"Reddit:{subreddit} | API: {url}")
	# 			await ctx.send(embed=memeem)
		
	@commands.Cog.listener()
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

			
	@commands.command(description="Xem tin nhắn đã xoá gần nhất")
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

	# @commands.group()
	# async def keobuabao(self,ctx):
	# 	if ctx.invoked_subcommand is None:
	# 		await ctx.send("Có hai cách chơi:\n-r(bot chọn giùm bạn)\n-p <player1> <player2>(bạn và đối thủ tự chọn)")

	# @keobuabao.command()
	# async def r(self,ctx):
	# 	list= ["kéo ✌️","búa ✊","bao✋"]
	# 	k = random.choice(list)
	# 	await ctx.send(f"{ctx.author.mention} đã ra **{k}**")

	# @keobuabao.command()
	# async def p(self,ctx:commands.Context,player1:Member,player2:Member):
	# 	pem = Embed(title="Chọn thứ bạn muốn ra")
	# 	pem.set_footer(text="✌️:kéo | ✊:búa | ✋:bao")
	# 	pem.set_author(name=f"Yêu cầu từ server {ctx.guild.name}",icon_url=ctx.guild.icon)
	# 	def check1(reaction,user):
	# 		return user == player1 and str(reaction) in ["✌️","✊","✋"]
	# 	def check2(reaction,user):
	# 		return user == player2 and str(reaction) in ["✌️","✊","✋"]
	# 	overwrite1 = {
	# 		ctx.guild.default_role: nextcord.PermissionOverwrite(read_messages=False),
	# 		player1:nextcord.PermissionOverwrite(read_messages=True,add_reactions=True)
	# 	}
	# 	overwrite2 = {
	# 		ctx.guild.default_role: nextcord.PermissionOverwrite(read_messages=False),
	# 		player2:nextcord.PermissionOverwrite(read_messages=True,add_reactions=True)
	# 	}
	# 	try:
	# 		mes1 = await player1.send(f"{player1.mention}",embed=pem)
	# 	except:
	# 		cate_channel = utils.get(ctx.guild.categories,name="Tinoy Playground")
	# 		if cate_channel is None:
	# 			cate_channel = await ctx.guild.create_category(name="Tinoy Playground")	
	# 		channel1 = await ctx.guild.create_text_channel(f"{player1.name} kéo búa bao",category=cate_channel,overwrites=overwrite1)
	# 		mes1 = await channel1.send(f"{player1.mention}",embed=pem)
	# 		await ctx.send(f"{player1.mention} đã khoá DM nên tôi không gửi tin nhắn được,vui lòng di chuyển qua {channel1.mention} để tiếp tục trò chơi")
	# 	try:
	# 		mes2 = await player2.send(f"{player2.mention}",embed=pem)
	# 	except:
	# 		cate_channel = utils.get(ctx.guild.categories,name="Tinoy Playground")
	# 		if cate_channel is None:
	# 			cate_channel = await ctx.guild.create_category(name="Tinoy Playground")	
	# 		channel2 = await ctx.guild.create_text_channel(f"{player2.name} kéo búa bao",category=cate_channel,overwrites=overwrite2)
	# 		mes2 = await channel2.send(f"{player2.mention}",embed=pem)
	# 		await ctx.send(f"{player2.mention} đã khoá DM nên tôi không gửi tin nhắn được,vui lòng di chuyển qua {channel2.mention} để tiếp tục trò chơi")
	# 	await mes1.add_reaction("✌️")
	# 	await mes1.add_reaction("✊")
	# 	await mes1.add_reaction("✋")
	# 	await mes2.add_reaction("✌️")
	# 	await mes2.add_reaction("✊")
	# 	await mes2.add_reaction("✋")
	# 	try:
	# 		reaction1 = await self.bot.wait_for("reaction_add",check=check1,timeout=180)
	# 		reaction2 = await self.bot.wait_for("reaction_add",check=check2,timeout=180)
	# 	except asyncio.TimeoutError:
	# 		await ctx.send(f"Hết giờ! Một trong hai người chơi hoặc cả hai người chơi đã không phản hồi trong 180 giây nên người kia thắng hoặc cả hai đều thua")
	# 		return
	# 	kq = process_kbb(str(reaction1),str(reaction2))
	# 	if kq == kqkbb.win:
	# 		await ctx.send(f"{player1} thắng")
	# 	elif kq == kqkbb.lose:
	# 			await ctx.send(f"{player2} thắng")
	# 	elif kq == kqkbb.tie:
	# 		await ctx.send(f"{player1} và {player2} hoà")
	# 	if channel1 is not None:
	# 		await channel1.delete()
	# 	if channel2 is not None:
	# 		await channel2.delete()

	@commands.command(description="Chọn giùm bạn,ngăn cách bằng dấu phẩy (,)")
	async def choose(self,ctx,*,choices:str):
		# try:
		# 	soluong = int(soluong)
		# except:
		# 	await ctx.send("Lỗi,vui lòng nhập số chứ không phải là chữ")
		# 	return 
		# choices = func.str_to_list(choices,",")
		# k = random.choices(choices,k=soluong)
		a = choices.split(',')
		k = random.choice(a)
		# ak = ",".join(k)
		await ctx.send(f"Tôi chọn {k}")

	@commands.command()
	async def gif(self,ctx,*,search=None):
		embed = Embed(color=Color.random())
		if search is None:
			url = f"https://api.giphy.com/v1/gifs/random?api_key={giphy}"
			async with aiohttp.ClientSession() as cs:
				async with cs.get(url) as r:
					data = json.loads(await r.text())
					embed.set_image(url=data['data']['images']['original']['url'])
		else:
			search.replace(' ', '+')
			async with aiohttp.ClientSession() as cs:
				async with cs.get('http://api.giphy.com/v1/gifs/search?q=' + search + '&api_key=' + giphy + '&limit=10') as r:
					data = json.loads(await r.text())
					gif_choice = random.randint(0, 9)
					embed.set_image(url=data['data'][gif_choice]['images']['original']['url'])
		await ctx.send(embed=embed)
				
	@commands.command(aliases=['av', 'ava'],description="Xem avatar của ai đó")
	async def avatar(self,ctx, user:nextcord.Member = None):
		if user is None:
			user = ctx.author
		name = f"{user.display_name}({user.name})" if user.display_name != user.name else user.name
		em = AVEmbed(user=user,timestamp=nextcord.utils.utcnow())
		em.set_author(name=f"Avatar của {name} - (Avatar cá nhân)")		
		em.set_image(url=user.avatar.url)		
		await ctx.send(embed=em,view=DABtn(em))
		

		

	@commands.group()
	async def dog(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)
		
	@dog.command(name="speak",description="Kêu chó nhà tui sủa cho bạn nghe")
	async def dog_speak(self,ctx,*,msg):
		font = ImageFont.truetype("font/PatrickHand-Regular.ttf", 50)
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

	@dog.command(name="pic",description='Những bức ảnh về chó')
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

	# @commands.group(name="playvc")
	# @commands.guild_only()
	# @commands.check(mobile_check)
	# async def play_in_vc(self,ctx):
	# 	if ctx.invoked_subcommand is None:
	# 		await ctx.send_help(ctx.command)

	# @play_in_vc.command(name="youtube")
	# async def act_ytb(self,ctx,channel:nextcord.VoiceChannel=None):
	# 	if channel is None:
	# 		if not ctx.author.voice or not ctx.author.voice.channel:
	# 			await ctx.send("Vui lòng vào một kênh voice hoặc tag một kênh voice nào đó để tạo game")
	# 			return
	# 		else:
	# 			channel = ctx.author.voice.channel
	# 	try:
	# 		inv_link = await channel.create_activity_invite(activities.Activity.youtube)
			
	# 	except Exception as e:
	# 		await ctx.send(e)
	# 		return
	# 	em = Embed(title="UwU!!!!!",description=f"{ctx.author.mention} đã bắt đầu Watch Together")
	# 	em.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/ytb.jpg?ik-sdk-version=javascript-1.4.3&updatedAt=1647142470778")
	# 	em.set_footer(text="Chơi game vui vẻ!")
	# 	em.set_author(name=ctx.author,icon_url=ctx.author.avatar.url)
	# 	em.add_field(name="Cách tham gia?",value="Nhấn vào nút bên dưới! 👇",inline=False)
	# 	view = nextcord.ui.View(timeout=180)
	# 	view.add_item(nextcord.ui.Button(label="Vào game",style=nextcord.ButtonStyle.link,url=str(inv_link)))
	# 	await ctx.send(embed=em,view=view)

	
	# @play_in_vc.command(name="word_snacks",aliases=["ws"])
	# async def act_word_snacks(self,ctx,channel:nextcord.VoiceChannel=None):
	# 	if channel is None:
	# 		if not ctx.author.voice or not ctx.author.voice.channel:
	# 			await ctx.send("Vui lòng vào một kênh voice hoặc tag một kênh voice nào đó để tạo game")
	# 			return
	# 		else:
	# 			channel = ctx.author.voice.channel
	# 	try:
	# 		inv_link = await channel.create_activity_invite(activities.Activity.word_snacks)
	# 	except Exception as e:
	# 		await ctx.send(e)
	# 		return

	# 	em = Embed(title="UwU!!!!!",description=f"{ctx.author.mention} đã bắt đầu Word Snacks")
	# 	em.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/word_snacks.png?ik-sdk-version=javascript-1.4.3&updatedAt=1665847779323")
	# 	em.set_author(name=ctx.author,icon_url=ctx.author.avatar.url)
	# 	em.add_field(name="Cách tham gia?",value="Nhấn vào nút bên dưới! 👇",inline=False)
	# 	em.set_footer(text="Lưu ý: Có thể chức năng này sẽ không thể hoạt động trên điện thoại")
	# 	view = nextcord.ui.View(timeout=180)
	# 	view.add_item(nextcord.ui.Button(label="Vào game",style=nextcord.ButtonStyle.link,url=str(inv_link)))
	# 	await ctx.send(embed=em,view=view)

	# @play_in_vc.command(name="betrayal")
	# async def act_betrayal(self,ctx,channel:nextcord.VoiceChannel=None):
	# 	if channel is None:
	# 		if not ctx.author.voice or not ctx.author.voice.channel:
	# 			await ctx.send("Vui lòng vào một kênh voice hoặc tag một kênh voice nào đó để tạo game")
	# 			return
	# 		else:
	# 			channel = ctx.author.voice.channel
	# 	try:
	# 		inv_link = await channel.create_activity_invite(activities.Activity.betrayal)
	# 	except Exception as e:
	# 		await ctx.send(e)
	# 		return

	# 	em = Embed(title="UwU!!!!!",description=f"{ctx.author.mention} đã bắt đầu Betrayal")
	# 	em.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/sketch.png?ik-sdk-version=javascript-1.4.3&updatedAt=1647144533238")
	# 	em.set_author(name=ctx.author,icon_url=ctx.author.avatar.url)
	# 	em.add_field(name="Cách tham gia?",value="Nhấn vào nút bên dưới! 👇",inline=False)
	# 	em.set_footer(text="Lưu ý: Có thể chức năng này sẽ không thể hoạt động trên điện thoại")
	# 	view = nextcord.ui.View(timeout=180)
	# 	view.add_item(nextcord.ui.Button(label="Vào game",style=nextcord.ButtonStyle.link,url=str(inv_link)))
	# 	await ctx.send(embed=em,view=view)

	# @play_in_vc.command(name="sketch")
	# async def act_sketch(self,ctx,channel:nextcord.VoiceChannel=None):
	# 	if channel is None:
	# 		if not ctx.author.voice or not ctx.author.voice.channel:
	# 			await ctx.send("Vui lòng vào một kênh voice hoặc tag một kênh voice nào đó để tạo game")
	# 			return
	# 		else:
	# 			channel = ctx.author.voice.channel
	# 	try:
	# 		inv_link = await channel.create_activity_invite(activities.Activity.sketch)
	# 	except Exception as e:
	# 		await ctx.send(e)
	# 		return

	# 	em = Embed(title="UwU!!!!!",description=f"{ctx.author.mention} đã bắt đầu Sketch Heads")
	# 	em.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/sketch.png?ik-sdk-version=javascript-1.4.3&updatedAt=1647144533238")
	# 	em.set_author(name=ctx.author,icon_url=ctx.author.avatar.url)
	# 	em.add_field(name="Cách tham gia?",value="Nhấn vào nút bên dưới! 👇",inline=False)
	# 	em.set_footer(text="Lưu ý: Có thể chức năng này sẽ không thể hoạt động trên điện thoại")
	# 	view = nextcord.ui.View(timeout=180)
	# 	view.add_item(nextcord.ui.Button(label="Vào game",style=nextcord.ButtonStyle.link,url=str(inv_link)))
	# 	await ctx.send(embed=em,view=view)


	
	@commands.group()
	async def cat(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)

	@cat.command(name="pic")
	async def cat_pic(self,ctx):
		async with aiohttp.ClientSession() as cs:
			key = os.getenv("cat_api_key")
			header = {"x-api-key":key}
			param = {"size":"full","format":"json"}
			async with cs.get("https://api.thecatapi.com/v1/images/search",headers=header,params=param) as r:
				j = await r.json()
				em = Embed(title="Một cô mèo cho bạn đây!",timestamp=datetime.datetime.utcnow())
				em.set_image(url=j[0]["url"])
				await ctx.send(embed=em)

	@commands.command()
	async def stealnitro(self,ctx,member:nextcord.Member):
		r = func.check_nitro(member)
		if not r:
			await ctx.send(f"{member.mention} không có nitro")
			return
		
	@commands.command(description="Treo bản truy nã ai đó ")
	async def wanted(self,ctx,user:Optional[nextcord.Member]=None,*,money:Optional[str]=None):
		if user is None:
			user = ctx.author
		av = user.avatar.with_size(128)
		await av.save(f"image/temp/avatar-{user.id}.png")
		money = money if money is not None else "1,000,000"
		img = await func.make_wanted(user,money)
		img.save(f"image/temp/avatar-{user.id}.png")
		file = nextcord.File(f"image/temp/avatar-{user.id}.png")
		mes = await ctx.send(f"Phát lệnh truy nã {user.mention}!!!",file=file)
		os.unlink(f"image/temp/avatar-{user.id}.png")
		try:
			mes.pin()
		except:
			return

		
	@commands.command(description="Hỏi chuỵ Gu Gồ")
	@commands.cooldown(1, 10, commands.BucketType.user)
	async def askgoogle(self,ctx, *,tukhoa):
		author = ctx.author.mention
		async with ctx.typing():
			list = []
			for j in search(tukhoa,tld="co.in",num=5,stop=5,pause=2):
				list.append(f"👉 {j}")
			embed0 = Embed(description="\n \n".join(list))
			
			await ctx.send(f"{author} Nếu cần tìm thứ gì đoá nhớ dùng lệnh {prefix}askgoogle để hỏi chị nha!:D",embed=embed0)
			
	@commands.command(aliases=['doanso', 'ds', 'gtn'],description="Bắt dsaafu trò chơi đoán số")
	@commands.has_role("HOST_gtn")
	async def guessthenumber(self,ctx, limit: int, timeout: int):
		await lock_channel(ctx.channel)
		await ctx.send('Tôi đang nghĩ đến số từ 1 đến {},hãy đoán nó nhé!\nBạn có {} giây'.format(limit, timeout))
		await ctx.send("3")
		await sleep(1)
		await ctx.send('2')
		await sleep(1)
		await ctx.send('1')
		await sleep(1)
		await unlock_channel(ctx.channel)
		await ctx.send('Bắt đầu!')
		def is_num(m):
			return m.content.isnumeric() and m.channel == ctx.channel
		gtn = random.randint(1, limit)
		while True:
			response = await self.bot.wait_for('message', check=is_num, timeout=timeout)
			guess = int(response.content)
			if guess == gtn:
				await response.reply('Đúng gòi')
				await response.pin()
				await lock_channel(ctx.channel)
				await ctx.send('Người chiến thắng là {}!!!'.format(response.author.mention))
				await ctx.send("Bạn có muốn xoá tin nhắn?",view=gtnView())
			elif guess < gtn:
				await response.reply('Cao hơn')
			elif guess > gtn:	
				await response.reply('Thấp hơn')

def setup(bot):
	bot.add_cog(Fun(bot))

