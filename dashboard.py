import os
import nextcord
import dotenv
import logging
import json
from func import readjson
from quart import Quart,redirect,url_for,render_template,request,websocket
from multiprocessing import Process
from quart_discord import DiscordOAuth2Session,Unauthorized,requires_authorization
from nextcord.ext import ipc
import asyncio
from threading import Thread
from main import bot


dotenv.load_dotenv()

ipc_client = bot.ipc_client
app = Quart(__name__)
app.secret_key = b"tinoy"
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "true"

app.config["DISCORD_CLIENT_ID"] = os.getenv("client_id")
app.config["DISCORD_CLIENT_SECRET"] = os.getenv("client_secret")
app.config["DISCORD_REDIRECT_URI"] =os.getenv("redirect_url")
app.config["DISCORD_BOT_TOKEN"] = os.getenv("Token")

discord = DiscordOAuth2Session(app)

connected_websockets = set()



@app.template_filter("up")
async def up_case(value):
	return value.upper()

@app.route("/")
async def home():
	logged = ""
	if await discord.authorized:
		logged = True
		mem = await discord.fetch_user()
		cash = readjson("userdata/cash.json")
		try:
			money = cash[str(mem.id)]
		except:
			cash[str(mem.id)] = 0
			money = cash[str(mem.id)]
		return await render_template("index.html",logged=logged,balance=money,user=mem.name)
	return await render_template("index.html",logged=logged)

@app.route("/manage/")
@requires_authorization
async def manage():
	userguilds = await discord.fetch_guilds()
	guildids = await ipc_client.request("get_guild_ids")
	user = await discord.fetch_user()
	guilds = []
	for guild in userguilds:
		if guild.permissions.manage_guild or guild.permissions.administrator:
			guild.classcolor = "greenborder" if guild.id in guildids else "redborder"
			guilds.append(guild)
	guilds.sort(key=lambda x:x.classcolor == "redborder")
	return await render_template("dashboard.html",user=user,guilds=guilds)



@app.route("/about/")
async def about():
	tu = await ipc_client.request("get_user_count")
	tg = await ipc_client.request("get_guild_count")
	return await render_template("test.html",total_users=tu,total_guilds=tg)

class bot():
	pass

@app.route("/login/")
async def login():
	try:
		return await discord.create_session(scope=['identify','email','guilds'])
	except Exception as e:
		raise e
		return str(e)

@app.errorhandler(Unauthorized)
async def redirect_unauthorized(e):
  bot.url = request.url
  return redirect(url_for("login"))

@app.route("/callback/")
async def callback():
	await discord.callback()
	try:
		return redirect(bot.url)
	except:
		return redirect(url_for("check"))

@app.route("/check/")
@requires_authorization
async def check():
	await discord.fetch_user()
	return redirect(url_for("home"))

@app.route("/logout/")
async def logout():
	discord.revoke()
	return redirect(url_for("home"))

@app.route("/codes/32391589/")
async def secret():
	tu = await ipc_client.request(endpoint="get_user_count")
	tg = await ipc_client.request(endpoint="get_guild_count")
	return await render_template("test.html",total_users=tu,total_guilds=tg)

@app.route("/codes")
async def codes():
	return await render_template("test2.html",error=False)

@app.route("/invite/")
async def invite():
	return await discord.create_session(scope=["identify","guilds","bot","applications.commands"], permissions=8)

@app.errorhandler(404)
async def _404_handler(e):
	return redirect(url_for("error_404"))

@app.route("/404/")
async def error_404():
	return await render_template("404.html")

@app.route('/admin/', methods=['GET', 'POST'])
async def post():
    error = None
    if request.method == 'POST':
        if (await request.form)['username'] != 'admin' or (await request.form)['password'] != 'admin':
            error = 'Invalid Credentials. Please try again.'
        else:
            return await render_template("admin.html")
    return await render_template('login.html', error=error)

@app.route("/manage/<int:guild_id>",methods=["GET","POST"])
@requires_authorization
async def manage_guild(guild_id):
	user = await discord.fetch_user()
	if request.method == "GET":
		guild = await ipc_client.request("get_guild_data",id=guild_id)
		if guild is None:
			clientid = os.getenv("client_id")
			redirecturl = os.getenv("redirect_url")
			url = f"https://discord.com/oauth2/authorize?client_id={clientid}&scope=bot%20applications.commands&permissions=8&guild_id={guild_id}&response_type=code&redirect_uri={redirecturl}"
			return redirect(url)
		return await render_template("server.html",guildname=guild["name"],guild=guild,user=user)
	else:
		guild = await ipc_client.request("get_guild_data",id=guild_id)
		if guild is None:
			url = f"https://discord.com/oauth2/authorize?client_id={clientid}&scope=bot%20applications.commands&permissions=8&guild_id={guild_id}&response_type=code&redirect_uri={redirecturl}"
			return redirect(url)
		return await render_template("server.html",guildname=guild["name"],guild=guild)
		
	

@app.errorhandler(400)
async def _400(e):
	return "<h1>400 Bad Request</h1>",400

def run():
	app.run(host="0.0.0.0",port=8080,debug=True)

def start():
	Process(target=run).start()

logger = logging.getLogger("quart.serving")
logger.setLevel(logging.DEBUG)
file = logging.FileHandler("log/quart_debug.log")
logger.addHandler(file)

logger0 = logging.getLogger("quart.serving")
logger0.setLevel(logging.ERROR)
file = logging.FileHandler("log/quart_error.log")
logger0.addHandler(file)
