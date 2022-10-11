import os
import json
#import dashboard
import logging
import random
import logging
import asyncio
import nextcord as discord
import nextcord
import contextlib
import datetime
import youtube_dl
import inspect
from nextcord.ext import commands,ipc,tasks
from nextcord.ext.commands import has_permissions, has_role,  MissingPermissions, MissingRole, MissingRequiredArgument
from coolerconsole import Console as cons
from googlesearch import search
from nextcord import Member, Color
from nextcord import Embed, File
from typing import Optional
from random import choice
from nextcord import Member
from nextcord.ext.commands import has_permissions, MissingPermissions
from asyncio import TimeoutError, sleep
from nextcord.ext import commands
from nextcord import File,Interaction
from nextcord.ui import Button, View, Select
from random import randint
from asyncio import sleep
from nextcord import ButtonStyle as buttontype
from dotenv import load_dotenv
from func import readjson 
import aiosqlite
from server import app,loop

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
				
from src import Tinoy
        
bot = Tinoy(prefix=get_prefix,intents=intent,status=nextcord.Status.idle,loop=loop)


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



noask = None

for filename in os.listdir('./cogs'):
	if filename.endswith('.py'):
		try:
			bot.load_extension(f'cogs.{filename[:-3]}')
			print(f"Đã cài {filename[:-3]}")
		except Exception as e:
			if noask is None:
				print(f"Đã có lỗi xảy ra | {e}")
				ans = input("Bạn có muốn raise lỗi? ")
				if str(ans.lower()) == "y":
					try:
						for filename in os.listdir('./cogs'):
							if filename.endswith('.py'):
								bot.unload_extension(f"cogs.{filename[:-3]}")
					except:
						pass
					raise e 
				else:
					pass
def main():
	bot.ipc.start()
	bot.version = "0.1.1"

	loop.create_task(app.run_task(host="0.0.0.0",port=8080,debug=True))

	loop.run_until_complete(bot.run(Token,reconnect=True))

if __name__ == "__main__":
	main()
