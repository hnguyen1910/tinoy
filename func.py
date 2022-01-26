import json
from humanfriendly import parse_timespan
from nextcord.ext import commands
import os,dotenv
import nextcord
dotenv.load_dotenv()
pf = os.getenv("prefix")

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


def dumpjson(filepath,object):
	with open(filepath,"w") as f:
		json.dump(object,f)

def make_custom_id(name,id) -> str:
	return f"Tinoy-{name}-{id}"

def addview(item,timeout:float=180):
	view = nextcord.ui.View(timeout=timeout).add_item(item)
