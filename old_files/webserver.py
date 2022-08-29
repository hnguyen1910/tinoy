import os
import func
import aiohttp_jinja2,jinja2
import nextcord
from nextcord.ext import commands,tasks
from dotenv import load_dotenv
from aiohttp import web


load_dotenv()

app = web.Application()
routes = web.RouteTableDef()

aiohttp_jinja2.setup(app,loader=jinja2.FileSystemLoader("templates/"))
class Webserver(commands.Cog):
	
	def __init__(self,bot):
		self.bot = bot
		self.web_server.start()
		
		
		async def _404(request):
			return aiohttp_jinja2.render_template("404.html",request,{})
			
		@routes.get("/")
		async def home(request):
			return aiohttp_jinja2.render_template("index.html",request,{})
			
		@routes.post("/topgg/webhook/")
		async def webhook_topgg(request):
			if request.headers.get("Authorization") == os.getenv("topgg_auth"):
				j = await request.json()
				_type = j["type"]
				bot = int(j["bot"])
				if self.bot.user.id == bot:
					isweekend = bool(j["isWeekend"])
					user_id = int(j["user"])
					user = self.bot.get_user(user_id)
					if _type == "test":
						await user.send("Test thành công :)")
					elif _type == "upvote":
						if isweekend:
							give = 10000
						else:
							give = 5000
						bal = await func.get_balance(user_id)
						await func.update_balance(user_id,int(bal + give))
						em = nextcord.Embed(title="Upvote for bot rewards")
						_str = f"Cảm ơn vì đã vote cho bot,tôi sẽ tặng bạn **5000 Ticoin** (:"
						if isweekend:
							em.set_image("https://tenor.com/bg7dn.gif")
							_str += "\nVà vì hôm nay là cuối tuần,tôi sẽ **bô nớt** cho bạn thêm 5000 Ticoin "
						em.description = _str
						await user.send(embed=em)
					else:
						return web.Response(text="Unknown type",status=400)
				return web.Response(text="OK",status=200)
			else:
				return web.Response(text="Unauthorizated",status=401)

		app.router.add_routes(routes)
		func.add_err_handler(app,404,_404)

	@tasks.loop()
	async def web_server(self):
		runner = web.AppRunner(app)
		await runner.setup()
		_web = web.TCPSite(runner,host="localhost",port=8080)
		await _web.start()
		#web.run_app(app,host="0.0.0.0",port=8080)

	@web_server.before_loop
	async def ws_bl(self):
		await self.bot.wait_until_ready()

def setup(bot):
	bot.add_cog(Webserver(bot))