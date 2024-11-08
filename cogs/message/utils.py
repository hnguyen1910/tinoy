import datetime
import random
import os
import nextcord
from qrcode import QRCode
from nextcord.ext import commands
from nextcord import Color,Embed,Member,HTTPException,Emoji,TextChannel,Member
from io import BytesIO
from aiohttp import ClientSession
from unidecode import unidecode
from typing import Optional
from utils import convert
from nextcord.utils import format_dt,sleep_until
from asyncio import sleep
from utils import convert
from zoneinfo import ZoneInfo

WEATHER_APIKEY = os.getenv('WEATHER_APIKEY')

class URLType(str):
    def __new__(cls, *value):
        if value:
            v0 = value[0]
            if not type(v0) is str:
                raise TypeError('Unexpected type for URL: "%s"' % type(v0))
            if not (v0.startswith('http://') or v0.startswith('https://')):
                raise ValueError('Passed string value "%s" is not an'
                                 ' "http*://" URL' % (v0,))

        return str.__new__(cls, *value)
	
class Giveaway(object):
	def __init__(self, author:Member, wincount:int, time:int, prize:str,image:str = "https://ik.imagekit.io/tcdn/cdn/GIVEAWAY_-5I1vNW6G.png"):
		self.wincount = wincount
		self.time = time
		self.prize = prize
		self.author = author
		self.image = image
		self.start_time = datetime.datetime.now(datetime.timezone.utc)
		self.end_time = self.start_time + datetime.timedelta(seconds=time)
		self.ended = False
	
	def create_start_embed(self) -> Embed:
		start = Embed(title="{}".format(self.prize),colour=Color.green())
		start.set_footer(text=f"Tổ chức bởi: {self.author.name}",icon_url=self.author.avatar.url)
		start.set_author(name='Một giveaway mới đã được tạo!')
		start.set_image(url=self.image)
		start.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/icon__DzqfxcKI.png")

		start.add_field(name="Số người thắng:",value=self.wincount,inline=True)
		start.add_field(name="Kết thúc lúc:",value=format_dt(self.end_time,"R"),inline=True)
		return start
	
	def create_end_embed(self,winners:str="Không có ai thắng cả :("):
		end = Embed(title="{}".format(self.prize),color=Color.red(),timestamp=self.end_time)
		end.set_footer(text=f"Tổ chức bởi: {self.author.name}",icon_url=self.author.avatar.url)
		end.set_author(name='Giveaway đã kết thúc!')
		end.set_image(url=self.image)
		end.set_thumbnail(url="https://ik.imagekit.io/tcdn/cdn/icon__DzqfxcKI.png")

		end.add_field(name="(Những) người thắng:",value=winners,inline=False)
		end.add_field(name="Đã kết thúc vào:",value=format_dt(self.end_time,"R"),inline=False)
		return end
	
	def end_giveaway(self):
		self.ended = True

	def is_ended(self):
		if self.ended:
			return True
		now = datetime.datetime.now(datetime.timezone.utc)
		if self.end_time > now:
			return False
		self.ended = True
		return True
	
	

pf = os.getenv("prefix")	

class Utils(commands.Cog,description="Những lệnh công cụ"):
	def __init__(self,bot):
		self.bot = bot

	def cog_unload(self):
		self.bot.giveaways = {}


	@commands.command(description="Tính toán các phép tính cơ bản",aliases=['do_math'])
	async def calculate(self,ctx,exp):
		o = exp.replace('x', '*')
		o = o.replace(':', '/')
		result = ''
		try:
			result = str(eval(o))
		except:
			result = None
		if result is None:
			return await ctx.send("Bạn đã nhập phép tính không hợp lệ")
		await ctx.send(f"Kết quả là: {result}")


	@commands.group(description="Các lệnh về emoji")
	async def emoji(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)

	@emoji.group(name="add",description="Thêm emoji")
	async def emoji_add(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)

	@emoji_add.command(name="image",help="Thêm emoji từ hình ảnh")
	@commands.has_permissions(manage_guild=True)
	async def emoji_add_image(self,ctx,url: Optional[URLType],*,name):
		name = name.replace(" ","_")
		if url:
			async with ClientSession() as cs:
				async with cs.get(url) as r:
					try:
						convert = BytesIO(await r.read())
						evalue = convert.getvalue()
						if r.status in range(200,299):
							try:
								emoji = await ctx.guild.create_custom_emoji(name=name,image=evalue,reason=f"Emoji added by {ctx.author.name}")
								return await ctx.send(f"👍 | Đã thêm emoji thành công!Nó đây: {emoji}")
							except Exception as e:
								return await ctx.send(f"Đã có lỗi xảy ra | {e}")
						else:
							return await ctx.send("Không thể xử lý link :/")				
					except HTTPException as e:
						return await ctx.send(f"Đã có lỗi xảy ra | {e}")
		elif ctx.message.attachments:
			value = BytesIO(await ctx.message.attachments[0].read()).getvalue()		
			try:
				emoji = await ctx.guild.create_custom_emoji(name=name,image=value,reason=f"Emoji added by {ctx.author.name}")
			except Exception as e:
				await ctx.send(f"Đã có lỗi xảy ra | {e}")
				raise e
			await ctx.send(f"👍 | Emoji đã được tạo! Nó đây : {emoji}")
			return
		else:
			await ctx.send("Bạn cần đính kèm một tệp hình ảnh hoặc link hình ảnh.")




	@emoji_add.command(name="nitro",help="Thêm emoji bằng emoji từ server khác (dùng Nitro)")
	@commands.has_permissions(manage_guild=True)
	async def emoji_add_nitro(self,ctx,emoji:Emoji,name=None):
		name = name.replace(" ","_") if name is not None else emoji.name
		value = BytesIO(await emoji.read()).getvalue()
		try:
			emoji = await ctx.guild.create_custom_emoji(name=name,image=value,reason=f"Emoji added by {ctx.author.name}")
		except Exception as e:
			await ctx.send(f"Đã xảy ra lỗi: {e}")
			raise e
		await ctx.send(f"Đã tạo emoji thành công | Nó đây: {emoji}")

	@emoji.command(name='delete',description="Xoá emoji")
	@commands.has_permissions(manage_guild=True)
	async def emoji_delete(self,ctx,emoji:Emoji):
		if not emoji:
			raise commands.EmojiNotFound(emoji)
		try:
			ctx.guild.delete_emoji(emoji,reason=f"Emoji deleted by {ctx.author.name}")
		except Exception as e:
			await ctx.send(f"Đã có lỗi xảy ra: {e}")

	@commands.group(aliases=["ga"],description="Các lệnh về giveaway")
	async def giveaway(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)
		
	@giveaway.command(name='start', aliases=["s"],description="Bắt đầu một giveaway")
	async def giveaway_start(self,ctx, time, wincount, *, prize):
		wincount = int(wincount.replace("w", " "))
		try:
			seconds = convert.timetosecs(time)
		except:
			return await ctx.send('Bạn đã nhập thời gian không hợp lệ!')
		await ctx.message.delete()
		if seconds < 5:
			await ctx.send("Thời gian giveaway tối thiểu là trên 5s,nếu dưới 5s sao tui pick ga đc >:(")
		elif seconds > 2592000:
			return await ctx.send("Thời gian giveaway tối đa là 30d")
		giveaway = Giveaway(
			author = ctx.author,
			wincount = wincount,
			time = seconds,
			prize=prize
		)
		if ctx.message.attachments:
			giveaway.image = ctx.message.attachments[0].proxy_url
		msg = await ctx.send(embed=giveaway.create_start_embed())
		await msg.add_reaction("🎉")
		self.bot.giveaways[msg.id] = giveaway
		await sleep_until(giveaway.end_time)
		if giveaway.is_ended():
			return
		try:
			msg = await msg.channel.fetch_message(msg.id)
		except:
			giveaway.end_giveaway()
			return
		giveaway.end_giveaway()
		url = msg.jump_url
		for reaction in msg.reactions:
			if reaction.emoji == "🎉":
				users = await reaction.users().flatten()
				users.remove(self.bot.user)
				mention = []
				try:
					for _ in range(wincount):
						winner = random.choice(users)
						users.remove(winner)
						mention.append(winner.mention)
						if mention is not None:
							winner_string = " ,".join(mention)
							await msg.edit(embed=giveaway.create_end_embed(winner_string))
							jumpembed = Embed(description=f"[Link giveaway]({url})")
							await ctx.send("Chúc mừng {} đã thắng **{}**!\n Tổ chức bởi {}".format(winner_string, prize,ctx.author.mention),embed=jumpembed)
				except Exception as e:
					await msg.edit(embed=giveaway.create_end_embed())
					jumpemnowin = Embed(description=f"[Link đến tin nhắn]({msg.jump_url})")
					await ctx.send(f"Giveaway tổ chức bởi {ctx.author.mention} đã kết thúc,không có người thắng",embed=jumpemnowin)
					raise e
					
	@giveaway_start.error
	async def ga_error(self,ctx, error):
		if isinstance(error, commands.MissingRequiredArgument):
			await ctx.send('Hình như bạn đã ghi thiếu gì đó :/')
		elif isinstance(error, commands.errors.BadArgument):
			await ctx.send('Có vẻ như bạn đã ghi sai gì đó,hãy nhớ là: \n **Cú pháp:** '+ctx.prefix+'ga <thoigian> <songuoithang><phanthuong> \n **Lưu ý:** <thoigian> phải là một số + [s,m,h,d],chữ khác và những kí tự khác sẽ dẫn đến lỗi này \n Mong bạn sài bot vui vẻ')
		else:
			raise error

	@giveaway.command(name='reroll',aliases=["rr"],description="Chọn lại người thắng từ một giveaway đã kết thúc")
	async def giveaway_reroll(self,ctx,id,channel:TextChannel=None):
		if not channel:
			channel = ctx.channel
		try:
			message = await channel.fetch_message(id)
		except:
			await ctx.send("Đã xảy ra lỗi,có thể bạn đã nhập sai ID tin nhắn hoặc tin nhắn ấy không ở trong kênh này.")
			return
		if message.author != self.bot.user:
			await ctx.send("Đây không phải là tin nhắn của bot!")
			return
		try:
			giveaway = self.bot.giveaways.get(message.id)
		except Exception as e:
			await ctx.send(f"Tôi không tìm thấy tin nhắn giveaway có id là {id}")
			raise e
		if not giveaway.is_ended():
			await ctx.send(f"Giveaway này chưa kết thúc .-. Nếu muốn kết thúc nó,hãy dùng lệnh **{ctx.prefix}ga end <id tin nhắn>**")
			return
		for reaction in message.reactions:
			if str(reaction.emoji) == "🎉":
				users = await reaction.users().flatten()
				users.remove(self.bot.user)
				if users is None:
					await ctx.send("Không có người nào tham gia giveaway cả")
					return
				uhwinner = random.choice(users)
				winner = uhwinner.mention
				link = message.jump_url
				msgembed = message.embeds[0]
				msgembed.set_footer(text=f"Đã reroll vào")
				msgembed.set_field_at(0,name="Người chiến thắng:",value=winner,inline=False)
				msgembed.set_author(name="Giveaway đã được reroll")
				msgembed.add_field(name="Reroll bởi",value=ctx.author.mention,inline=False)
				msgembed.title = nextcord.utils.MISSING
				msgembed.description = nextcord.utils.MISSING
				await message.edit(embed=msgembed)
				em = Embed(description=f"[Link tới tin nhắn]({link})")
				await ctx.send(f"Người thắng mới là: {winner}",embed=em)

	@giveaway.command(name="end",aliases=["e"],description="Kết thúc ngay một giveaway")
	async def giveaway_end(self,ctx,id:int,channel:TextChannel=None):
		if not channel:
			channel = ctx.channel
		try:
			message = await channel.fetch_message(id)
		except:
			await ctx.send("Đã xảy ra lỗi,có thể bạn đã nhập sai ID tin nhắn hoặc tin nhắn ấy không ở trong kênh này.")
			return
		if message.author != self.bot.user:
			await ctx.send("Đây không phải là tin nhắn của bot!")
			return
		try:
			giveaway = self.bot.giveaways.get(message.id)
		except Exception as e:
			await ctx.send(f"Tôi không tìm thấy tin nhắn giveaway có id là {id}")
			raise e
		if giveaway.is_ended():
			await ctx.send(f"Giveaway này đã kết thúc sẵn rồi :/ Nếu muốn chọn người chiến thắng mới,dùng lệnh **{ctx.prefix}ga rr <id tin nhắn>**")
			return
		
		giveaway.end_giveaway()
		for reaction in message.reactions:
			if str(reaction.emoji) == "🎉":
				users = await reaction.users().flatten()
				users = users.remove(self.bot.user)
				if users is None:
					await ctx.send("Không có người nào tham gia giveaway cả")
					return
				uhwinner = random.choice(users)
				winner = uhwinner.mention
				link = message.jump_url
				msgembed = message.embeds[0]
				msgembed.set_footer(text=f"Đã kết thúc vào")
				msgembed.set_field_at(0,name="Người chiến thắng:",value=winner,inline=False)
				msgembed.set_author(name="Giveaway đã kết thúc")
				msgembed.add_field(name="Kết thúc bởi",value=ctx.author.mention,inline=False)
				msgembed.title = nextcord.utils.MISSING
				msgembed.description = nextcord.utils.MISSING
				await message.edit(embed=msgembed)
				em = Embed(description=f"[Link tới tin nhắn]({link})")
				await ctx.send(f"Người thắng là: {winner}",embed=em)


	@commands.command(aliases=["invinfo","ivif"],help="Xem thông tin về một link mời discord.gg")
	async def inviteinfo(self,ctx,code_or_link):
		try:
			invite = await self.bot.fetch_invite(code_or_link)
		except nextcord.NotFound:
			await ctx.send("Link hoặc code không hợp lệ!")
			return
		guild = invite.guild
		channel = invite.channel
		inviter = invite.inviter if invite.inviter is not None else "Không xác định"
		canuse = invite.expires_at
		if canuse is None:
			canuse = "Không bao giờ"
		else:
			canuse = nextcord.utils.format_dt(canuse,style="R")
		id = invite.id
		memcount = invite.approximate_member_count
		memcount2 = invite.approximate_presence_count
		em = Embed()
		em.set_author(name=guild.name,icon_url=guild.icon.url)
		em.set_footer(text=f"ID: {id}")
		em.add_field(name="Người tạo lời mời:",value=inviter,inline=False)
		em.add_field(name="Kênh được mời tới:",value=f"#{channel.name}",inline=False)
		em.add_field(name="Thành viên trong server:",value=f"{memcount2}/{memcount}",inline=False)
		em.add_field(name="Hết hạn vào: ",value=f"{canuse}",inline=False)
		await ctx.send(embed=em)
	

	@commands.command(description="Tạo một qrcode từ văn bản")
	async def qrcode(self,ctx,*,data:str):
		qr = QRCode()
		qr.add_data(data)
		image = qr.make_image()
		buff = BytesIO()
		image.save(buff)
		buff.seek(0)
		file = nextcord.File(buff,filename=f"qrcode_by_{ctx.me.name.lower()}-{ctx.author.id}.png")
		await ctx.send(file=file)

						
	@commands.command(aliases=["t2e"],description="Chuyển văn bản thành emoji")
	async def text2emo(self,ctx, *, text):
		emoji = []
		text = unidecode(text)
		for i in text.lower():
			if i.isdecimal():
				num = {"0": "zero","1": "one","2": "two","3": "three","4": "four","5": "five","6": "six","7": "seven","8": "eight","9": "nine"}
				emoji.append(f":{num.get(i)}:")
			elif i.isalpha():
				emoji.append(f":regional_indicator_{i}: ")
			else:
				emoji.append(i)
		await ctx.send("".join(emoji))
			
	@commands.command(description="Tạo cuộc bầu chọn đơn giản")
	async def poll(self,ctx, *, question):
		await ctx.message.delete()
		msg = await ctx.send(question)
		await msg.add_reaction("👍")
		await msg.add_reaction("👎")
		
	@commands.command(description="Xem số người bạn/người dùng này đã mời vào server")
	async def invites(self,ctx, usr: Member = None):
		if usr == None:
			user = ctx.author
		else:
			user = usr
		total_invites = 0
		for i in await ctx.guild.invites():
			if i.inviter == user:
				total_invites += i.uses
		await ctx.send(f"{user} đã mời {total_invites} người vào server!")

	@commands.command(aliases=[ "remindme", "nhactoi"],description="Nhắc nhở bạn về gì đó qua DM/ping sau 1 khoảng thời gian")
	async def remind(self,ctx, time, *, content:str="NO CONTENT"):
		seconds = 0
		if content == "NO CONTENT":
			await ctx.reply(content='**Lỗi lỗi!** Hãy nói thứ bạn đang cần nhắc nhở')
		try:
			seconds = convert.timetosecs(time)
		except:
			pass
		counter = convert.timetocall(time)
		if seconds == 0:
			await ctx.reply(content='**Lỗi,lỗi!** Hãy nhập thời gian tôi sẽ nhắc bạn\nLưu ý: Tối thiểu 30s(30 giây),tối đa 30d(30 ngày)')
		elif seconds < 30:
			await ctx.reply(content='**Lỗi lỗi!** Thời gian bạn đã nhập quá ngắn\n Thời gian tối thiểu: 30s(30 giây)')
		elif seconds > 7776000:
			await ctx.reply(content='**Lỗi lỗi** Thời gian bạn đã nhập quá dài\n Thời gian tối đa: 30d (30 ngày)')
		else:
			await ctx.send(f"Hợp lệ! Tôi sẽ nhắc bạn **{content}** trong **{counter}** nữa")
			await sleep(seconds)
			try:
				await ctx.author.send(f"**Nhắc nhở:** '{content}'\n-#Được yêu cầu {counter} trước")
			except:
				await ctx.reply(f"**Nhắc nhở:** '{content}'\n-#Được yêu cầu {counter} trước")
			return

	@commands.command(description="Hiện thông tin về thời tiết")
	async def weather(self,ctx,*,search):
		if search is None:
			return await ctx.send("Từ khoá có thể là mã bưu điện/tên thành phố/địa chỉ IP/mã sân bay/kinh độ và vĩ độ")
		search = unidecode(search)
		api = "https://api.weatherapi.com/v1/current.json"
		params = {
			"key": WEATHER_APIKEY,
			"q": search,
			"aqi":"no",
			"lang":'vi'
		}

		async with ClientSession() as session:
			async with session.get(api,params=params) as res:
				if res.status != 200:
					error = int((await res.json())['error']['code'])
					if error == 1006:
						return await ctx.send("Không tìm thấy...")
					return await ctx.send("Từ khoá có thể là mã bưu điện/tên thành phố/địa chỉ IP/mã sân bay/kinh độ và vĩ độ")
				data = await res.json()

				location = data['location']['name'] # vị trí
				country = data['location']['country'] # quốc gia
				temp_c = data['current']['temp_c'] # nhiệt độ C
				temp_f = data['current']['temp_f'] # nhiệt độ F
				humidity = data['current']['humidity'] # độ ẩm (%)
				wind_kph = data['current']['wind_kph'] # tốc độ gió (km/h)
				wind_mph = data['current']['wind_mph'] # tốc độ gió (dặm/h)
				feelslike_c = data['current']['feelslike_c'] # cảm giác như (độ C)
				feelslike_f = data['current']['feelslike_f'] # cảm giác như (độ C)
				cloud = data['current']['cloud'] # độ che phủ mây (%)
				last_updated_data = data['current']['last_updated'] # cập nhật lần cuối
				tzid = data['location']['tz_id'] # timezone
				condition = data['current']['condition']['text'] # giải thích
				condition_icon = 'https:' + data['current']['condition']['icon'] # icon đại diện

				tz = ZoneInfo(tzid)
				last_updated_datetime = datetime.datetime.strptime(last_updated_data,'%Y-%m-%d %H:%M').replace(tzinfo=tz)
				last_updated = last_updated_datetime.strftime("%H:%M %d/%m/%Y (%Z)")
				if "+" in  last_updated:
					last_updated = last_updated_datetime.strftime("%H:%M %d/%m/%Y (UTC%Z)")

				wembed = Embed(color=Color.blue(),title=f'Thời tiết tại {location} ({country})')
				wembed.add_field(name="Đánh giá:",value=condition)
				wembed.add_field(name='Nhiệt độ:',value=f"{temp_c}°C ({temp_f}°F)",inline=True)
				wembed.add_field(name='Cảm giác như:',value=f'{feelslike_c}°C ({feelslike_f}°F)',inline=True)
				wembed.add_field(name="Gió:",value=f"{wind_kph}km/h ({wind_mph} dặm/h)",inline=True)
				wembed.add_field(name="Độ ẩm:",value=f"{humidity}%",inline=True)
				wembed.add_field(name="Che phủ mây:",value=f"{cloud}%",inline=True)
				wembed.add_field(name="Lần cuối cập nhật: (giờ địa phương)",value=last_updated)
				wembed.set_thumbnail(url=condition_icon)
				wembed.set_footer(text="Thông tin cung cấp bởi weatherapi.com")
				wembed.set_author(name=self.bot.user.name,icon_url=self.bot.user.avatar.url)

				await ctx.send(embed=wembed)

	# @commands.command()
	# async def snipe(self,ctx):
	# 	snipeContent = self.bot.snipes.get(ctx.channel.id,None)
	# 	message = snipeContent[0]
	# 	if snipeContent != None:
	# 		embed = Embed(title=f"Tin nhắn cuối trong kênh {ctx.channel.name}",description=message.content,color=Color.from_rgb(127,149,209))
	# 		embed.set_author(name=f"Được gửi bởi {message.author.name}",icon_url=message.author.avatar.url)
	# 		if message.attachments:
	# 			embed.set_image(url=message.attachments[0].proxy_url)
	# 		elif message.embeds:
	# 			embeds = message.embeds
	# 			embeds.insert(0,embed)
	# 			await ctx.send(embeds=embeds)
	# 		else:
	# 			await ctx.send(embed=embed)
	# 	else:
	# 		await ctx.send("Chưa có tin nhắn bị xoá nào trong kênh này cả")
def setup(bot):
	bot.add_cog(Utils(bot))