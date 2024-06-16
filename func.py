"""
Chứa những function cần thiết
"""

import json
from humanfriendly import parse_timespan
from nextcord.ext import commands
import os,dotenv
import nextcord
from aiohttp import web
import aiosqlite
import aiohttp
from io import BytesIO
from typing import Union,Literal
import time

dotenv.load_dotenv()
pf = os.getenv("prefix",'.')
cur = os.getenv('CURRENCY','NC0in')

async def get_balance(user_id:int) -> int:
	async with aiosqlite.connect("databases/economy.sqlite") as db:
		async with db.cursor() as cs:
			await cs.execute("SELECT money_count FROM economy WHERE user_id = ?",(user_id,))
			data = await cs.fetchone()
			if data:
				return int(data[0])
			else:
				await create_new_account(user_id)
				return 0

async def create_new_account(user_id:int) -> None:
	async with aiosqlite.connect("databases/economy.sqlite") as db:
		async with db.cursor() as cs:
			await cs.execute("SELECT money_count FROM economy WHERE user_id = ? ",(user_id,))
			data = await cs.fetchone()
			if data:
				return
			else:
				await cs.execute("INSERT INTO economy (user_id,money_count) VALUES (?,?)",(user_id,100,))
		await db.commit()

		
async def update_balance(user_id:int,new_amount) -> None:
	async with aiosqlite.connect("databases/economy.sqlite") as db:
		async with db.cursor() as cursor:
			await cursor.execute("SELECT money_count FROM economy WHERE user_id = ?",(user_id,))
			data = await cursor.fetchone()
			if data:
				await cursor.execute("UPDATE economy SET money_count = ? WHERE user_id = ?",(new_amount,user_id,))
			else:
				await create_new_account(user_id)
				await cursor.execute("UPDATE economy SET money_count = ? WHERE user_id = ?",(new_amount,user_id,))
		await db.commit()

async def new_table(name,value):
	"""
	Tạo table mới nếu chưa có 
	"""
	async with aiosqlite.connect(f"databases/{name}.sqlite") as db:
		async with db.cursor() as cursor:
			await cursor.execute(f"CREATE TABLE IF NOT EXISTS {name} ({value})")
		await db.commit()
		return

async def get_global_leaderboard(bot,limit:int=5):
	async with aiosqlite.connect("databases/economy.sqlite") as db:
		async with db.cursor() as cs:
			await cs.execute(f"SELECT user_id,money_count FROM economy ORDER BY money_count DESC LIMIT {limit}")
			data = await cs.fetchall()
			if data:
				if len(data) >= limit:
					_lb = f"```md\nTop {limit} người nhiều {cur} nhất toàn bot\n\n"
					for i in range(limit):
						user = bot.get_user(data[i][0])
						money = data[i][1]
						s = f"#{i + 1}  {user.name}\n       {cur}: {money}\n"
						_lb += s
					_lb += "\n```"
					return _lb
				else:
					_lb = f"```md\nTop {len(data)} người nhiều {cur} nhất toàn bot\n\n"
					for i in range(len(data)):
						user = bot.get_user(data[i][0])
						money = data[i][1]
						s = f"#{i + 1}  {user.name}\n       {cur}: {money}\n"
						_lb += s
					_lb += "\n```"
					return _lb
				

async def get_server_leaderboard(bot,server,limit=5):
	async with aiosqlite.connect("databases/economy.sqlite") as db:
		async with db.cursor() as cs:
			await cs.execute(f"SELECT user_id,money_count FROM economy ORDER BY money_count DESC")
			data = await cs.fetchall()
			e = []
			if data:
				for i in range(len(data)):
					user = server.get_member(data[i][0])
					if user is not None:
						e.append(data[i])
				d = []
				if len(data) >= limit:
					for i in range(limit):
						d.append(e[i])
						_lb = f"```md\nTop {limit} người nhiều {cur} nhất server {server.name}\n\n"
						for i in range(limit):
							user = server.get_member(d[i][0])
							money = d[i][1]
							s = f"#{i + 1}  {user.name}\n       {cur}: {money}\n"
							_lb += s
						_lb += "\n```"
						return _lb
				else:
					d.append(e[i])
					_lb = f"```md\nTop {len(d)} người nhiều {cur} nhất server {server.name}\n\n"
					for i in range(len(d)):
						user = bot.get_user(d[i][0])
		
						money = d[i][1]
						s = f"#{i + 1}  {user.name}\n       {cur}: {money}\n"
						_lb += s

					_lb += "\n```"
					return _lb

def format_emoji(emoji:nextcord.Emoji):
	"""Định dạng lại emoji thành dạng bot có thể gửi
	"""
	return f"<:{emoji.name}:{emoji.id}>"


def readjson(filepath,name="json"):
	"""
	Trả lại một json.load() của filepath bạn đã cho
	"""
	with open(filepath,"r") as f:
		name = json.load(f)
		return name

def in_math(ctx):
	"""
	Kiếm tra xem có +,-,x,: trong message.content không
	"""
	return any(m in ctx.message.content for m in ["+","-","x",":"])

class convert:
	"""
	Một class dùng để chuyển hoá các kiểu
	"""
	def time(time):
		"""
		Chuyển đổi thời gian từ thời gian viết tắt sang giây
		VD:
		1m = 60 (giây)
		2s = 2 (giây)
		...
		"""
		time = time.lower()
		afterconv = parse_timespan(time)
		return afterconv

	def timecall(time):
		time = time.lower()
		listtime = {'s':' giây','m':' phút','h':' giờ','d':' ngày'}
		count = len(time) - 1
		timecall = listtime.get(time[count])
		number = time[:-1]
		afterconv = str(number) + str(timecall)
		if afterconv is not None:
			return afterconv
		else:
			raise ValueError("Bạn đã nhập sai gi đó")
			
	def parse_duration(duration: int):
		minutes, seconds = divmod(duration, 60)
		hours, minutes = divmod(minutes, 60)
		days, hours = divmod(hours, 24)
		duration = []
		if days > 0:
			duration.append('{}d'.format(days))
		if hours > 0:
			duration.append('{}h'.format(hours))
		if minutes > 0:
			duration.append('{}m'.format(minutes))
		if seconds > 0:
			duration.append('{}s'.format(seconds))
		return ','.join(duration)


def dumpjson(filepath,object):
	with open(filepath,"w") as f:
		json.dump(object,f)

def make_custom_id(name,id) -> str:
	return f"Tinoy-{name}-{id}"

def addview(item,timeout:float=180):
	view = nextcord.ui.View(timeout=timeout).add_item(item)
	return view

async def webhook_send(webhookurl,content):
	async with aiohttp.ClientSession() as cs:
		webhook = nextcord.Webhook.from_url(webhookurl,session=cs)
		await webhook.send(content)

ASCII_CHARS = ["-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "@"]


def resized_gray_image(image, new_width=70):
	new_height = 20
	resized_gray = image.resize((new_width, new_height)).convert('L')
	return resized_gray


def pix2chars(image):
	pixels = image.getdata()
	characters = "".join([ASCII_CHARS[pixel // 25] for pixel in pixels])
	return characters


def generate_frame(image, new_width=70):
	new_image_data = pix2chars(resized_gray_image(image, new_width=new_width))

	total_pixels = len(new_image_data)
	print(total_pixels)

	ascii_image = "\n".join([new_image_data[index:(index + new_width)] for index in range(0, total_pixels, new_width)])
	"""
		sys.stdout.write(ascii_image)
		os.system('cls' if os.name == 'nt' else 'clear')
		"""
	return "`" + ascii_image + "`"

def str_to_list(data:str,key):
	afterconv = data.split(key)
	return afterconv

def str_to_list_char(data:str):
	list_char = []
	list_char[:0] = data
	return list_char

def list_to_str(data:list):
	afterconv = " ".join(map(str,data))
	return afterconv

def list_to_str_ns(data:list):
	afterconv = "".join(map(str,data))

import aiosqlite
async def get_prefix(guild_id=None) -> str:
	if guild_id is None:
		return pf
	async with aiosqlite.connect("databases/prefixes.sqlite") as db:
			async with db.cursor() as cursor:
				await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild_id,))
				data = await cursor.fetchone()
				if data:
					return data[0]
				else:
					await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",(pf,guild_id,))
					await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild_id,))
					data = await cursor.fetchone()
					if data:
						return data[0]
					else:
						return pf


def vi2en(letter:str):
	"""
	[WORKING ON ]
	Đang hỗ trợ âm a

	Yêu cầu:
	letter (Union[str,list]):Chữ cần chuyển
	"""
	getlist= {"á":"a","à":"a","ạ":"a","ả":"a","ã":"a","ă":"a","ắ":"a","ằ":"a","ẳ":"a","ẵ":"a","ặ":"a","â":"a","ấ":"a","ầ":"a","ẩ":"a","ẫ":"a","ậ":"a","đ":"d","è":"e","é":"e","ẻ":"e","ẽ":"e","ẹ":"e","ê":"e","ế":"e","ề":"e","ể":"e","ễ":"e","ệ":"e","í":"i","ì":"i","ị":"i","ỉ":"i","ĩ":"i","ó":"o","ò":"o","ỏ":"o","õ":"o","ồ":"o","ố":"o","ổ":"o","ỗ":"o","ọ":"o","ơ":"o","ô":"o","ớ":"o","ờ":"o","ở":"o","ợ":"o","ỡ":"o","ú":"u","ủ":"u","ù":"u","ũ":"u","ụ":"u","ư":"u","ứ":"u","ử":"u","ừ":"u","ữ":"u","ự":"u","ỵ":"y","ý":"y","ỹ":"y","ỷ":"y","ỳ":"y"}
	s = ""
	for l in letter:
		s + getlist.get(l)
	return s
		

			
class ModalTest(nextcord.ui.Modal):
	def __init__(self):
		super().__init__(title="Test modal")
		self.add_item(nextcord.ui.TextInput(label="Nhập bất cứ thứ gì vì đây chỉ là test",required=True))

	async def callback(self,inter):
		str_ = ""
		value = tuple(map(lambda item:item.value,self.children))
		for item in value:
			str_ += item
		await inter.send(f"Bạn đã nhập {str_}")

import googletrans
import datetime


class TransModal(nextcord.ui.Modal):
	def __init__(self,mes:nextcord.Message):
		self.mes = mes
		super().__init__(title="Translator 1.o",timeout=60*5)
		self.lang = nextcord.ui.TextInput(label="Dịch tới\n(nhập 'help' để xem ds ngôn ngữ)",placeholder="vi",default_value="vi")
		self.add_item(self.lang)

	async def callback(self,inter:nextcord.Interaction):
		lang = str(self.lang.value)
		if lang == "help":
			str_of_lang = ""
			for i in range(len(googletrans.LANGUAGES)):
				dict_lang = googletrans.LANGUAGES
				code = list(dict_lang.keys())[i]
				lang = list(dict_lang.values())[i]
				str_of_lang += f"{code}: {lang}\n"
			em = nextcord.Embed(title="Các ngôn ngữ hiện đang hỗ trợ",description=str_of_lang)
			await inter.send(embed=em,ephemeral=True)
			return
		else:
			try:
				trans = googletrans.Translator(raise_exception=True)
				try:
					k = trans.translate(text=str(self.mes.content),dest=lang)
				except Exception as e:
					await inter.send(content='Bạn đã nhập sai ngôn ngữ! Để xem ngôn ngữ hỗ trợ,dùng lệnh {}langlist | {}'.format(os.getenv("prefix"),e),ephemeral=True)
					return
				transem = nextcord.Embed(description=k.text,color=nextcord.Color.blue(),timestamp=datetime.datetime.utcnow())
				transem.set_author(name=f'{inter.user.name} đã dùng lệnh dịch!',icon_url=inter.user.avatar.url)
				oritext = self.mes.content if len(self.mes.content) < 20 else self.mes.content[0:17] + '...'
				transem.set_footer(text=f'Được dịch từ *{oritext}*')
				await inter.send(embed=transem,ephemeral=True)
			except Exception as e:
				print(e)
				await inter.send(e,ephemeral=True)

class kqkbb:
	win = 1
	lose = 2
	tie = 3

def process_kbb(reaction1:str,reaction2:str):
	if reaction1 == reaction2:
		return kqkbb.tie
	elif reaction1 == "✊":
		if reaction2 == "✌️":
			return kqkbb.win
		else:
			return kqkbb.lose
	elif reaction1 == "✋":
		if reaction2 == "✊":
			return kqkbb.win
		else:
			return kqkbb.lose
	elif reaction1 == "✌️":
		if reaction2 == "✊":
			return kqkbb.win
		else:
			return kqkbb.lose

def randomer(min,max,make_round:bool=True):
	import time
	now = str(time.perf_counter())
	rnd = float(now[::-1][:3:])/1000
	if make_round:
		return round(min + rnd*(max-min))
	else:
		return min + rnd*(max-min)

def check_nitro(member):
	has_nitro = False
	if member.premium_since is not None:
		has_nitro = True
	if member.avatar.url is not None:
		if member.display_avatar or member.avatar.url.endswith(".gif") or member.display_name:
			has_nitro = True
	if member.discriminator in ("0001", "9999", "6969","1234","2222","5555"):
		has_nitro = True
	return has_nitro



















import aiosqlite
import errors
from typing import Union

async def create_guild_data(id) -> None:
	async with aiosqlite.connect("guilds.db") as db:
		async with db.cursor() as cs:
			await cs.execute("SELECT ar_dict FROM ar WHERE guild = ?",(id,))
			data = await cs.fetchone()
			if data:
				return
			else:
				await cs.execute("INSERT INTO ar (guild,ar_dict) VALUES (?,?)",(id,"{}",))
		await db.commit()



		



async def add_ar(id,trigger,response):
	async with aiosqlite.connect("guilds.db") as db:
		async with db.cursor() as cs:
			await cs.execute("SELECT ar_dict FROM ar WHERE guild = ?",(id,))
			data = await cs.fetchone()
			if data:
				ar_dict = dict(data[0])
				if trigger in ar_dict.keys():
					raise errors.ExistsTrigger()
				ar_dict[trigger] = response
				await cs.execute("UPDATE ar SET ar_dict = ? WHERE guild = ?",(ar_dict,id,))
			else:
				await create_guild_data(id)
				ar_dict = dict(data[0])
				if trigger in ar_dict.keys():
					raise errors.ExistsTrigger()
					return
				ar_dict[trigger] = response
				await cs.execute("UPDATE ar SET ar_dict = ? WHERE guild = ?",(ar_dict,id,))
		await db.commit()
				
async def get_ar_data(id) -> Union[dict,None]:
	async with aiosqlite.connect("guilds.db") as db:
		async with db.cursor() as cs:
			await cs.execute("SELECT ar_dict FROM ar WHERE guild = ?",(id,))
			data = await cs.fetchone()
			if data:
				return data[0]
			else:
				await create_guild_data(id)
				return None
				
async def del_ar(id,trigger):
	async with aiosqlite.connect("guilds.db") as db:
		async with db.cursor() as cs:
			await cs.execute("SELECT ar_dict FROM ar WHERE guild = ?",(id,))
			data = await cs.fetchone()
			if data:
				ar_dict = dict(data[0])
				if trigger not in ar_dict.keys():
					raise AttributeError()
					return
				del ar_dict[trigger]
				await cs.execute("UPDATE ar SET ar_dict = ? WHERE guild = ?",(ar_dict,id,))
			else:
				await create_guild_data()
				raise AttributeError()


async def make_wanted(user,money:str="1,000,000"):
	from PIL import Image,ImageDraw,ImageFont
	fontwes50 = ImageFont.truetype("font/Western-Bang-Bang.ttf",50)
	fontwes60 = ImageFont.truetype("font/Western-Bang-Bang.ttf",60)
	img = Image.open("image/wanted.png").convert("RGBA")
	drawer = ImageDraw.Draw(img)
	avatar = Image.open(f"image/temp/avatar-{user.id}.png").convert("RGBA")
	avatar = avatar.resize((329,223))
	img.paste(avatar,(53,135))
	w,h = drawer.textsize(user.name,font=fontwes50)
	drawer.text(((img.size[0]-w/2)/2,410),user.name,fill="#472400",align="center",font=fontwes50)
	drawer.text((115,465),money,align="right",font=fontwes60,fill="#472400")
	

	return img

def create_err_handle(overrides):
	@web.middleware
	async def error_middleware(request, handler):
		try:
			return await handler(request)
		except web.HTTPException as ex:
			override = overrides.get(ex.status)
			if override:
				return await override(request)
				raise
		except Exception:
			request.protocol.logger.exception("Đã xảy ra lỗi khi xử lí lỗi")
			return await overrides[500](request)
	return error_middleware

def add_err_handler(app,code,handler):
	middleware = create_err_handle({code:handler })
	app.middlewares.append(middleware)

async def lock_channel(channel):
    overwrite = channel.overwrites_for(channel.guild.default_role)
    overwrite.send_messages = False
    await channel.set_permissions(channel.guild.default_role,
                                  overwrite=overwrite)


async def unlock_channel(channel):
    overwrite = channel.overwrites_for(channel.guild.default_role)
    overwrite.send_messages = True
    await channel.set_permissions(channel.guild.default_role,overwrite=overwrite)

def calculate(exp):
	o = exp.replace('x', '*')
	o = o.replace(':', '/')
	result = ''
	try:
		result = str(eval(o))
	except:
		result = None
	return result

async def timed(coro) -> tuple:
        """Time the execution of a coroutine."""

        start = time()
        result = await coro
        end = time()

        return (result, f"{(end - start) * 1000:.2f}ms")

