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


@bot.command()
@commands.is_owner()
async def reload_cogs(ctx):
	error = 0
	list_error = []
	for file in os.listdir("./cogs"):
		if file.endswith(".py"):
			try:
				bot.reload_extension(f"cogs.{file[:-3]}")
			except commands.ExtensionNotLoaded as e:
				error += 1
				list_error.append(e.__cause__)
	if list_error is not None:
		errorem = Embed(title="Các lỗi đã gặp:",description="\n".join(list_error))
	if error == 0:
		await ctx.send("Đã reload thành công tất cả các cog")
		return
	await ctx.send(f"Đã reload các cog,phát hiện {error} lỗi",embed=errorem)

def not_everyone(ctx):
    return not any(m in ctx.message.content for m in ["@here", "@everyone"])









@bot.event
async def on_disconnect():
	bot.bot_update.stop()
	bot.on_time = None
	bot.change_status.stop()




logger = logging.getLogger('nextcord')
logger.setLevel(logging.DEBUG)
handler = logging.FileHandler(filename='discord.log',
                              encoding='utf-8',
                              mode='w')
handler.setFormatter(
    logging.Formatter('%(asctime)s:%(levelname)s:%(name)s: %(message)s'))
logger.addHandler(handler)



folders = ["message","interaction"]

for filename in os.listdir('./cogs'):
	if filename.endswith('.py'):
		try:
			bot.load_extension(f'cogs.{filename[:-3]}')
			print(f"Đã cài {filename[:-3]}")
		except Exception as e:
			print(f"Không thể cài {filename[:-3]}")
			raise e


for f in folders:
	for filename in os.listdir(f'./cogs/{f}'):
		if filename.endswith('.py'):
			try:
				bot.load_extension(f'cogs.{f}.{filename[:-3]}')
				print(f"Đã cài {filename[:-3]}")
			except Exception as e:
				print(f"Không thể cài {filename[:-3]}")
				raise e
	
from typing import Any
def _sigint_handler(*_: Any) -> None:
	for filename in os.listdir('./cogs'):
		if filename.endswith('.py'):
				bot.unload_extension(f'cogs.{filename[:-3]}')
	for f in folders:
		for filename in os.listdir(f'./cogs/{f}'):
			if filename.endswith('.py'):
					bot.unload_extension(f'cogs.{f}.{filename[:-3]}')
				
def main():
	import asyncio
	loop = asyncio.get_event_loop()
	loop.add_signal_handler(signal.SIGINT,_sigint_handler)
	bot.version = "0.4.2"
	bot.vername = "DASHBOARD UPDATE"
	bot.ipc.loop = loop
	bot.ipc.start()

	#bot.loop.create_task(app.run_task(host="0.0.0.0",port=8080,debug=True))
	loop.run_until_complete(bot.start(Token,reconnect=True,loop=loop))

if __name__ == "__main__":
	main()
