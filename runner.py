import aiosqlite
import os
import asyncio
import si

async def loaddatabase():
	#money
	async with aiosqlite.connect("databases/economy.sqlite") as db:
		async with db.cursor() as cs:
			await cs.execute("CREATE TABLE IF NOT EXISTS economy (user_id INTEGER,money_count INTEGER)")
			await db.commit()
	#prefix
	async with aiosqlite.connect("databases/prefixes.sqlite") as db:
		async with db.cursor() as cs:
			await cs.execute("CREATE TABLE IF NOT EXISTS prefixes (prefix TEXT,guild INTEGER)")
			await db.commit()
	#logs
	async with aiosqlite.connect("databases/logging.sqlite") as db:
		async with db.cursor() as cs:
			await cs.execute("CREATE TABLE IF NOT EXISTS logging (channel INTEGER,guild INTEGER)")
			await db.commit()

asyncio.run(loaddatabase())
os.system("python main.py")

		