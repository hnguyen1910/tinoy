import json
from humanfriendly import parse_timespan

def readjson(filepath,name="json"):
	with open(filepath,"r") as f:
		name = json.load(f)
		return name

def in_math(ctx):
	return any(m in ctx.message.content for m in ["+","-","x",":"])

class convert():
	def time(time):
		afterconv = parse_timespan(time)
		return afterconv

def dumpjson(filepath,object):
	with open(filepath,"w") as f:
		json.dump(object,f)