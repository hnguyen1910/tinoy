import os
import nextcord
import aiosqlite
import logging
from dotenv import load_dotenv
from src import Tinoy
from nextcord.ext import commands
import signal

from nextcord import Embed


load_dotenv()



pf = os.getenv('prefix')
Token = str(os.getenv('Token'))
apikey = None

intent = nextcord.Intents.all()

async def get_prefix(bot, message):
	if not message.guild:
		return commands.when_mentioned_or(pf)(bot, message)
	async with aiosqlite.connect("databases/prefixes.sqlite") as db:
		async with db.cursor() as cursor:
			await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(message.guild.id,))
			data = await cursor.fetchone()
			if data:
				prefix = data[0]
				return commands.when_mentioned_or(pf,prefix)(bot,message)
			else:
				await cursor.execute("INSERT INTO prefixes (prefix,guild) VALUES(?,?)",(pf,message.guild.id,))
				await cursor.execute("SELECT prefix FROM prefixes WHERE guild = ?",(message.guild.id,))
				await db.commit()
				data = await cursor.fetchone()
				if data:
					prefix = data[0]
					return commands.when_mentioned_or(pf,prefix)(bot,message)
				else:
					return commands.when_mentioned_or(pf)(bot,message)
				

        
bot = Tinoy(prefix=get_prefix,intents=intent,status=nextcord.Status.idle)


activities = None



def not_everyone(ctx):
    return not any(m in ctx.message.content for m in ["@here", "@everyone"])





@bot.command()
@commands.is_owner()
async def unload_cogs(ctx,*,cogs):
	cogs = cogs.lower()
	cogs = cogs.split(" ")
	for cog in cogs:
		try:
			bot.unload_extension(f'cogs.{cog}')
		except:
			for f in folders:
				try:
					bot.unload_extension(f'cogs.{f}.{cog}')
				except:
					pass
	await ctx.send('Đã unload các cog')



@bot.event
async def on_disconnect():
	bot.bot_update.stop()
	bot.on_time = None
	bot.change_status.stop()




#logger = logging.getLogger('nextcord')
#logger.setLevel(logging.DEBUG)
import logging
import sys

root = logging.getLogger()
root.setLevel(logging.DEBUG)
logging.getLogger("nextcord").setLevel(logging.WARNING)
logging.getLogger('aiohttp.access').setLevel(logging.WARNING)
logging.getLogger('httpcore.http2').setLevel(logging.WARNING)
logging.getLogger('httpx').setLevel(logging.WARNING)
logging.getLogger('hpack.hpack').setLevel(logging.WARNING)
logging.getLogger('aiosqlite').setLevel(logging.WARNING)
handler = logging.StreamHandler(sys.stdout)
handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
root.addHandler(handler)



folders = ["message","interaction"]



for f in folders:
	for filename in os.listdir(f'./cogs/{f}'):
		if filename.endswith('.py'):
			try:
				bot.load_extension(f'cogs.{f}.{filename[:-3]}')
				print(f"Đã cài {filename[:-3]}")
			except Exception as e:
				print(f"Không thể cài {filename[:-3]}")
				raise e
			

for filename in os.listdir('./cogs'):
	if filename.endswith('.py'):
		if filename != 'server.py':
			try:
				bot.load_extension(f'cogs.{filename[:-3]}')
				print(f"Đã cài {filename[:-3]}")
			except Exception as e:
				print(f"Không thể cài {filename[:-3]}")
				raise e

async def sigint_handler(sig,fra):
	for filename in os.listdir('./cogs'):
		if filename.endswith('.py'):
				bot.unload_extension(f'cogs.{filename[:-3]}')
	for f in folders:
		for filename in os.listdir(f'./cogs/{f}'):
			if filename.endswith('.py'):
					bot.unload_extension(f'cogs.{f}.{filename[:-3]}')
				
def main():
	signal.signal(signal.SIGINT,sigint_handler)
	bot.ipc.start()
	bot.version = "0.4.2"
	bot.vername = "DASHBOARD UPDATE"
	bot.load_extension('cogs.server')
	# bot.loop.create_task(serve(bot.app,config))
	bot.run(Token,reconnect=True)

if __name__ == "__main__":
	main()
