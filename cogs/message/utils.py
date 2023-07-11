import nextcord
import wikipedia
import json
import typing
import datetime
import random
import os
import time
import aiohttp
import base64
import func
from qrcode import QRCode
from nextcord.ext import commands
from nextcord import Color,Embed,VerificationLevel,Status,TextChannel,VoiceChannel,InvalidArgument,Member,ContentFilter
from nextcord.ext.commands import has_permissions,bot_has_permissions
import googletrans
from asyncio import sleep
from func import in_math,convert
from io import BytesIO
from aiohttp import ClientSession
from PIL import Image
from unidecode import unidecode
from typing import Literal


pf = os.getenv("prefix")
weather_api_key = os.getenv("WT_APIKEY")

# Các loại ...
VERIFICATION_LEVELS = {
	VerificationLevel.none: "Không có",
	VerificationLevel.low: "Thấp - Phải có email đã được xác nhận",
	VerificationLevel.medium: "Trung bình - Phải đăng kí tài khoản hơn 5 phút",
	VerificationLevel.high: "Cao - Phải trong server này 10 phút",
	VerificationLevel.highest: "Cao nhất - Phải có số điện thoại"
}

MFA_LEVELS = {
	0: "Đã tắt",
	1: "Đã bật"
}

CONTENT_SCAN_LEVELS = {
	ContentFilter.disabled: "Không",
	ContentFilter.no_role: "Quét tin nhắn từ thành viên không có vai trò",
	ContentFilter.all_members: "Quét tin nhắn tất cả thành viên"
}

class AiImageDd(nextcord.ui.Select):
	def __init__(self,msg,images,user):
		self.msg = msg
		self.images=images
		self.user = user
		soptions=[nextcord.SelectOption(label=str(i + 1)) for i in range(9)]
		super().__init__(placeholder="Chọn hình bạn muốn xem",min_values=1,max_values=1,options=soptions)
		
	async def callback(self,inter):
		if not int(self.user) == int(inter.user.id):
			await inter.response.send_message("Bạn không thể dùng được cái này",ephemeral=True)
		value = int(self.values[0]) -1
		image = BytesIO(base64.decodebytes(self.images[value].encode("utf-8")))
		await self.msg.edit(content=str("Hình đã được tạo bởi api của **craiyon.com**"),file=nextcord.File(image,"ai-image.png"),view=AiImageView(self.msg,self.images,self.user))

class AiImageView(nextcord.ui.View):
	def __init__(self,msg,images,user):
		self.msg = msg
		self.images=images
		self.user = user
		super().__init__()
		self.add_item(AiImageDd(self.msg,self.images,self.user))

	@nextcord.ui.button(emoji="🗑",style=nextcord.ButtonStyle.red)
	async def btn(self,button,inter):
		await inter.delete_original_message()
		self.stop()

			

class Utils(commands.Cog,description="Những lệnh công cụ"):
	def __init__(self,bot):
		self.bot = bot
		self.ended = {}

	@commands.command(aliases=["infosv","svinfo","infoserver","server"],description="Xem thông tin server")
	async def serverinfo(self,ctx:commands.Context,guildid:int=None):
		use_cache = True
		if guildid is None:
			if ctx.guild != None:
				guild = ctx.guild
			else:
				await ctx.send("Hãy nhập id của server để xem thông tin server")
				return
		if guildid is not None:
			guild = self.bot.get_guild(guildid)
			if guild is None:
				guild = await self.bot.fetch_guild(guildid)
				use_cache = False
				# await ctx.send(f"{ctx.author.mention}! Bot không có trong server đó.Đang hiện thông tin của server hiện tại,xin lỗi vì bất tiện này")
				# guild = ctx.guild
		online_count = 0
		voice_count = 0
		text_count = 0
		boost_count = guild.premium_subscription_count
		level_verify = VERIFICATION_LEVELS.get(guild.verification_level)
		level_content = CONTENT_SCAN_LEVELS.get(guild.explicit_content_filter)
		level_mfa = MFA_LEVELS.get(guild.mfa_level)

		if use_cache:
			for member in guild.members:
				if member.status != Status.offline:
					online_count += 1
			for channel in guild.channels:
				if type(channel) == TextChannel:
					text_count += 1
				elif type(channel) == VoiceChannel:
					voice_count += 1
		# else:
		# 	online_count = "NO DATA"
		# 	text_count= "NO DATA"
		# 	voice_count= "NO DATA"
		sve = Embed(title="ℹ️ Thông tin về server",color=Color.random())
		sve.set_author(name=guild.name, icon_url=guild.icon)
		sve.set_thumbnail(url=guild.icon)
		sve.add_field(name="🆔 ID server",value=guild.id,inline=False)
		sve.add_field(name="📅 Được tạo vào:",value=str(nextcord.utils.format_dt(guild.created_at, style="R")),inline=False)
		sve.add_field(name=f"👥 Tổng thành viên ({guild.member_count})",value=f"**{online_count}** Online\n**{boost_count}** nâng cấp (boost)",inline=False)
		sve.add_field(name=f"#️⃣ Tổng số kênh ({len(guild.channels)})",value=f"**{text_count}** kênh chat | **{voice_count}** kênh thoại",inline=False)
		sve.add_field(name=f"🎨 Tổng vai trò ({len(guild.roles)})", value=f"Nếu muốn xem danh sách các vai trò,dùng lệnh **{ctx.prefix}roles**", inline=False)
		sve.add_field(name="👑 Sở hữu bởi:",value=f"{guild.owner.mention}({guild.owner})",inline=False)
		sve.add_field(name="🌍 Những thứ khác:",value=f"Tổng số emoji: **{len(guild.emojis)}**\nCấp độ bảo mật: **{level_verify}**\nCấp độ quét tin nhắn: **{level_content}**\nYêu cầu MFA cho quản lí: **{level_mfa}**")
		sve.set_footer(text=f"Yêu cầu bởi {ctx.author}",icon_url=ctx.author.display_avatar)
		await ctx.send(embed=sve)

	@commands.group()
	async def roles(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)

	@roles.command(description="Hiện tất cả vai trò trong server")
	async def all(self,ctx):
		roles = []
		for role in ctx.guild.roles:
			roles.append(role.mention)
		roles.reverse()
		stry = "\n".join(roles)
		rolese = Embed(title=f"Các vai trò của server({len(ctx.guild.roles)} vai trò) (theo thứ tự cao đến thấp) ",description=stry)
		await ctx.send(embed=rolese)

	@roles.command(description="Tìm vai trò trong server")
	async def find(self,ctx,*,keywords):
		_l = list()
		for role in ctx.guild.roles:
			if keywords in role.name:
				_l.append(role.mention)
		_l.reverse()
		stry = "\n".join(_l) if _l is not None else "Không tìm thấy vai trò nào"
		rolese = Embed(title=f"Các vai trò đã tìm thấy  ",description=stry)
		await ctx.send(embed=rolese)


	@commands.command(aliases=['trans','dich'],description="Dịch văn bản sang nhều ngôn ngữ")
	@commands.cooldown(1,5,commands.BucketType.user)
	async def translate(self,ctx,lang,*,text):
		trans = googletrans.Translator(raise_exception=True)
		try:
			k = trans.translate(text,dest=lang)
		except Exception as e:
			return await ctx.send('Bạn đã nhập sai ngôn ngữ! Để xem ngôn ngữ hỗ trợ,dùng lệnh {0.prefix}langlist | {1}'.format(ctx,e))
		transem = nextcord.Embed(description=k.text,color=nextcord.Color.blue(),timestamp=datetime.datetime.utcnow())
		transem.set_author(name=f'{ctx.author} đã dùng lệnh dịch!',icon_url=ctx.author.avatar)
		# transem.set_footer(text=f'Được dịch từ *{text}*')
		await ctx.send(embed=transem)

	@commands.command(description="Tính toán các phép tính cơ bản")
	async def math(self,ctx,m):
		kq = func.calculate(m)
		if kq is None:
			return await ctx.send("Bạn đã nhập phép tính không hợp lệ")
		await ctx.send(f"Kết quả là: {kq}")


	@commands.group(aliases=["emo","emoji"])
	async def emojis(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)

	@emojis.command(aliases=["upload","add2","make","create","tao"],help="Thêm emoji từ hình ảnh")
	@commands.has_permissions(manage_guild=True)
	async def lamemoji(self,ctx,*,name):
		name = name.replace(" ","_")
		if ctx.message.attachments:
			value = BytesIO(await ctx.message.attachments[0].read()).getvalue()		
			try:
				emoji = await ctx.guild.create_custom_emoji(name=name,image=value)
			except Exception as e:
				await ctx.send(f"Đã có lỗi xảy ra | {e}")
				raise e
				return
			await ctx.send(f"Emoji đã được tạo! Nó đây : {emoji}")
			return
		else:
			await ctx.send("Và vâng,tôi hình như không thấy tệp hình ảnh bạn đã gửi.1 là bạn đúng,2 là mình đúng.")

	@emojis.command(aliases=["steal","cuop","add"],help="Thêm emoji bằng link hình ảnh")
	@commands.has_permissions(manage_guild=True)
	async def stealemoji(self,ctx,url,*,name):
		name = name.replace(" ","_")

		guild = ctx.guild
		async with ClientSession() as cs:
			async with cs.get(url) as r:
				try:
					convert = BytesIO(await r.read())
					evalue = convert.getvalue()
					if r.status in range(200,299):
						try:
							emoji = await guild.create_custom_emoji(name=name,image=evalue)
							await ctx.send(f"👍 | Đã thêm emoji thành công!Nó đây: {emoji}")
						except Exception as e:
							print(e)
							return await ctx.send(f"Một lỗi đã xảy ra !\nLỗi nè:{e}")
					else:
						await ctx.send("Không thể xử lý link :/")				
				except nextcord.HTTPException as e:
					await ctx.send(f"Link này bị gì ấy | {e}")

	@emojis.command(aliases=["cuop2","steal2","add3"],help="Thêm emoji bằng emoji từ server khác (dùng Nitro)")
	async def stealemo_nitroway(self,ctx,emoji:nextcord.Emoji,name=None):
		name = name.replace(" ","_") if name is not None else emoji.name
		value = BytesIO(await emoji.read()).getvalue()
		try:
			emoji = await ctx.guild.create_custom_emoji(name=name,image=value)
		except Exception as e:
			await ctx.send(f"Đã xảy ra lỗi: {e}")
			raise e
		await ctx.send(f"Đã cướp emoji thành công | Nó đây: {emoji}")


	@stealemoji.error
	@lamemoji.error
	@stealemo_nitroway.error
	async def emo_error(self,ctx,error):
		if isinstance(error,commands.MissingPermissions):
			await ctx.send("Bạn phải có quyền **Quản lý server(Manage Server)** để dùng lệnh này")
		elif isinstance(error,commands.EmojiNotFound):
			await ctx.send(f"Tôi không tìm thấy emoji **{error.argument}** :/")
		else:
			await ctx.send("Đã xảy ra một lỗi gì đó .-.")
			raise error

	def cog_unload(self):
		self.ended = {}

	@commands.group(aliases=["ga"])
	async def giveaway(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)
		
	@giveaway.command(name='start', aliases=["s"],description="Bắt đầu một giveaway")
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
		giveawayembed.set_footer(text="Kết thúc trong {} nữa".format(counter))
		giveawayembed.set_author(name='Một giveaway mới đã được tạo!')
		if seconds < 5:
			await ctx.send("Thời gian giveaway tối thiểu là trên 5s,nếu dưới 5s sao tui pick ga đc >:(")
		elif seconds > 2592000:
			return await ctx.send("Thời gian giveaway tối đa là 30d")
		if ctx.message.attachments:
			giveawayembed.set_image(url=ctx.message.attachments[0].proxy_url)
		msg = await ctx.send(embed=giveawayembed)
		await msg.add_reaction("🎉")
		self.ended[msg.id] = False
		await sleep(seconds)
		if self.ended[msg.id] is True:
			return
		try:
			msg = await msg.channel.fetch_message(msg.id)
		except:
			await ctx.send("Tin nhắn của bot đã bị xoá!")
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
							await ctx.send("Chúc mừng {} đã thắng **{}** tổ chức bởi {}".format(winner_string, prize,ctx.author.mention),embed=jumpembed)
							self.ended[msg.id] = True
				except Exception as e:
					nowinembed = Embed(title='Giveaway đã kết thúc',description='Không có ai thắng cả',timestamp=datetime.datetime.utcnow())
					nowinembed.add_field(name="Tổ chức bởi {}".format(ctx.author.mention), value="- - - - - - - - - -", inline=False)
					nowinembed.set_footer(text=f"Giveaway đã kết thúc vào {counter} trước")
					await msg.edit(embed=nowinembed)
					jumpemnowin = Embed(description=f"[Link đến tin nhắn]({msg.jump_url})")
					await ctx.send(f"Giveaway tổ chức bởi {ctx.author.mention} đã kết thúc,không có người thắng",embed=jumpemnowin)
					self.ended[msg.id] = True
					raise e
					
	@start.error
	async def ga_error(self,ctx, error):
		if isinstance(error, commands.MissingRequiredArgument):
			await ctx.send('Hình như bạn đã ghi thiếu gì đó :/')
		elif isinstance(error, commands.errors.BadArgument):
			await ctx.send('Có vẻ như bạn đã ghi sai gì đó,hãy nhớ là: \n **Cú pháp:** '+ctx.prefix+'ga <thoigian> <songuoithang><phanthuong> \n **Lưu ý:** <thoigian> phải là một số + [s,m,h,d],chữ khác và những kí tự khác sẽ dẫn đến lỗi này \n Mong bạn sài bot vui vẻ')
		else:
			raise error

	@giveaway.command(aliases=["rr"],description="Chọn lại người thắng từ một giveaway đã kết thúc")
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
		try:
			ended = self.ended.get(message.id)
		except Exception as e:
			await ctx.send(f"Tôi không tìm thấy tin nhắn giveaway có id là {id}")
			raise e
		if ended is False:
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
	async def ga_end(self,ctx,id:int,channel:nextcord.TextChannel=None):
		#return await ctx.send("Lệnh vẫn còn đang thử nghiệm | The command already in lab")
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
		try:
			ended = self.ended.get(message.id)
		except Exception as e:
			await ctx.send(f"Tôi không tìm thấy tin nhắn giveaway có id là {id}")
			raise e
			return
		if ended is True:
			await ctx.send(f"Giveaway này đã kết thúc sẵn rồi :/ Nếu muốn chọn người chiến thắng mới,dùng lệnh **{ctx.prefix}ga rr <id tin nhắn>**")
			return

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

	@commands.command(description="Các ngôn ngữ được *trans* hỗ trợ")
	async def langlist(self,ctx):
		str_of_lang = ""
		for i in range(len(googletrans.LANGUAGES) + 1):
			dict_lang = googletrans.LANGUAGES
			code = list(dict_lang.keys())[i - 1]
			lang = list(dict_lang.values())[i - 1]
			str_of_lang += f"{code}: {lang}\n"
		str_of_lang.replace("zu: zulu","",1)
		em = Embed(title="Các ngôn ngữ hiện đang hỗ trợ",description=str_of_lang)
		await ctx.send(embed=em)

	@commands.command(aliases=["nhandien","dt"],description="Nhận diện ngôn ngữ từ văn bản")
	async def detect(self,ctx,*,text):
		detector = googletrans.Translator()
		kq = detector.detect(text)
		lang = googletrans.LANGUAGES.get(kq.lang)
		await ctx.send(f"Đã nhận dạng được ngôn ngữ: {kq.lang}({lang})")

	@commands.command(aliases=list(("invinfo","ivif")),help="Xem thông tin về một link mời discord.gg")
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

	# @commands.command(description="Rút gọn link (không hẳn)")
	# async def short(self,ctx,url):
	# 	async with ClientSession() as cs:
	# 			async with cs.get("https://r.tinvn.eu.org/api/new/",params={"url":url}) as r:
	# 				j = await r.json()
	# 				mes = str(j["message"])
	# 				if mes.lower() != "ok":
	# 					return await ctx.send(f"Đã xảy ra lỗi: {mes}")
	# 				else:
	# 					url = str(j["short_url"])
	# 					return await ctx.send(f"Đã rút gọn link: {url}")
						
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
		
	@commands.command(description="Xem số người người này đã mời vào server (beta)")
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

	@commands.command(aliases=["remind", "remindme", "remind_me"],description="Nhắc nhở bạn về gì đó qua DM")
	@commands.bot_has_permissions(attach_files=True, embed_links=True)
	async def reminder(self,ctx, time, *, reminder):
		user = ctx.author
		embed = Embed(color=0x55a7f7, timestamp=datetime.datetime.utcnow())
		embed.set_footer(text="Cảm ơn bạn đã sử dụng bot!".format(pf),icon_url=user.avatar.url)
		seconds = 0
		if reminder is None:
			embed.add_field(name='Lỗi lỗi!',value='Hãy nói thứ bạn đang cần nhắc nhở')
		if time.lower().endswith("d"):
			seconds += int(time[:-1]) * 60 * 60 * 24
			counter = f"{seconds // 60 // 60 // 24} ngày"
		if time.lower().endswith("h"):
			seconds += int(time[:-1]) * 60 * 60
			counter = f"{seconds // 60 // 60} giờ"
		if time.lower().endswith("m"):
			seconds += int(time[:-1]) * 60
			counter = f"{seconds // 60} phút"
		if time.lower().endswith("s"):
			seconds += int(time[:-1])
			counter = f"{seconds} giây"
		if seconds == 0:
			embed.add_field(name='Lỗi,lỗi!',value='Hãy nhập thời gian tôi sẽ nhắc bạn\nLưu ý: Tối thiểu 1m(1 phút),tối đa 90d(90 ngày)')
		elif seconds < 60:embed.add_field(name='Lỗi Lỗi!',value='Thời gian bạn đã nhập quá ngắn\n Thời gian tối thiểu: 1m(1 phút)')
		elif seconds > 7776000:
			embed.add_field(name='Lỗi lỗi',value='Thời gian bạn đã nhập quá dài\n Thời gian tối đa: 90d (90 ngày)')
		else:
			await ctx.send(f"Hợp lệ! Ok tôi sẽ nhắc bạn **{reminder}** trong **{counter}** nữa")
			await sleep(seconds)
			await ctx.author.send(f"UwU! Chào bạn,nếu ko nhớ thì bạn đã nói mình nhắc bạn **{reminder}** trong {counter} trước đó :D")
			return
		await ctx.send(embed=embed)

	# @commands.command(aliases=["aiim"],description="Tạo một ảnh với API của craiyon.com")
	# async def aiimage(self,ctx,*,text):
	# 	ETA = int(time.time() + 60)
	# 	msg = await ctx.send(f"Lấy một cốc một ly coffee đi,việc tạo ảnh có thể mất 1 thời gian... ETA: <t:{ETA}:R>")
	# 	base = 'https://stablehorde.net/api/v2/generate'
	# 	async with ClientSession() as cs:
	# 		async with cs.post(base+ '/async',json={"prompt":text}) as r:
	# 			j = await r.json()
	# 			images = j["images"]
	# 			image = BytesIO(base64.decodebytes(images[0].encode("utf-8")))
	# 			await msg.edit(content=str("Ảnh đã được tạo bời api của **craiyon.com**"),file=nextcord.File(image,"ai-image.png"),view=AiImageView(msg,images,ctx.author.id))

	@commands.command(aliases=["wt","tt","thoitiet"],description="Trong quá trình hoàn thiện...")
	async def weather(self,ctx,*,city):
		api = "http://http://api.weatherapi.com/v1/current.json"
		params = {
			"key": weather_api_key,
			"q": city,
			"aqi":"no"
		}
		async with aiohttp.ClientSession() as cs:
			async with cs.get(api,params=params) as r:
				j = await r.json()
				await ctx.send(str(j))
	
def setup(bot):
	bot.add_cog(Utils(bot))