import aiosqlite
import asyncio


async def loaddatabase():
	#money
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cs:
			await cs.execute("CREATE TABLE IF NOT EXISTS economy (user_id INTEGER NOT NULL UNIQUE,money_count INTEGER NOT NULL,PRIMARY KEY(user_id))")
		await db.commit()
	#prefix
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cs:
			await cs.execute("CREATE TABLE IF NOT EXISTS prefixes (prefix TEXT NOT NULL,guild INTEGER NOT NULL UNIQUE,PRIMARY KEY(guild))")
		await db.commit()
	#logs
	async with aiosqlite.connect("./databases/tinoy.db") as db:
		async with db.cursor() as cs:
			await cs.execute("CREATE TABLE IF NOT EXISTS logging (channel INTEGER NOT NULL UNIQUE,guild INTEGER NOT NULL,PRIMARY KEY(guild))")
		await db.commit()

asyncio.run(loaddatabase())