import os
import nextcord
import dotenv
import logging
from func import readjson
from quart import Quart,redirect,url_for,render_template,request
from multiprocessing import Process
from quart_discord import DiscordOAuth2Session,Unauthorized,requires_authorization
from nextcord.ext import ipc
import asyncio
from threading import Thread

dotenv.load_dotenv()

ipcclient = ipc.Client(secret_key="tinoy")
app = Quart(__name__)
app.secret_key = b"tinoy"
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "true"

app.config["DISCORD_CLIENT_ID"] = os.getenv("client_id")
app.config["DISCORD_CLIENT_SECRET"] = os.getenv("client_secret")
app.config["DISCORD_REDIRECT_URI"] ="https://32391589.hnguyen1910.repl.co/callback/"
app.config["DISCORD_BOT_TOKEN"] = os.getenv("Token")

discord = DiscordOAuth2Session(app)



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
		return await render_template("index.html",logged=logged,balance=money)
	return await render_template("index.html",logged=logged)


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
	user = discord.fetch_user()
	return redirect(url_for("home"))

@app.route("/logout/")
async def logout():
	discord.revoke()
	return redirect(url_for("dashboard"))

def run():
	app.run(host="0.0.0.0",port=8080)

def start():
	Process(target=run).start()

logger = logging.getLogger("Quart")
logger.setLevel(logging.DEBUG)
file = logging.FileHandler("quart.log")
logger.addHandler(file)


