import aiosqlite
import asyncio

async def testdatabases():
    async with aiosqlite.connect("./databases/tinoy.db") as db:
        async with db.cursor() as cur:
            await cur.execute("INSERT INTO prefixes (guild,prefix) VALUES (?,?)",(916933498500153414,".",))
        await db.commit()

asyncio.run(testdatabases())