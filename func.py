import json
from humanfriendly import parse_timespan
from nextcord.ext import commands
import os,dotenv
import nextcord
dotenv.load_dotenv()
pf = os.getenv("prefix")
import aiohttp

def readjson(filepath,name="json"):
	with open(filepath,"r") as f:
		name = json.load(f)
		return name

def in_math(ctx):
	return any(m in ctx.message.content for m in ["+","-","x",":"])

class convert():
	def time(time):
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
