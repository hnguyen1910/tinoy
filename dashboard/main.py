import os
import nextcord
import dotenv
from func import readjson,dumpjson
from quart import Quart,redirect,url_for,render_template
from threading import Thread
from quart_discord import DiscordOAuth2Session,Unauthorized,requires_authorization
from nextcord.ext import ipc

dotenv.load_dotenv()

ipcclient = ipc.Client(secret_key="tinoy")
app = Quart(__name__)
app.secret_key = b"tinoy"
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "true"

app.config["DISCORD_CLIENT_ID"] = 906191476113961071
app.config["DISCORD_CLIENT_SECRET"] = "DeLsAyE7jyOqfQ6VEBy5BPn3cdWUaAxI"
app.config["DISCORD_REDIRECT_URI"] = "https://dashboardpy.hnguyen1910.repl.co/callback"
app.config["DISCORD_BOT_TOKEN"] = os.getenv("Token")

discord = DiscordOAuth2Session(app)

@app.route("/")
async def main():
	return await render_template("index.html")

@app.route("/login/")
async def login():
	try:
		return await discord.create_session(scope=['identify','email','guilds'])
	except Exception as e:
		raise e
		return str(e)

@app.route("/callback/")
async def callback():
	try:
		await discord.callback()
	except:
		return redirect(url_for("login"))
	return redirect(url_for("dashboard"))

@app.route("/home/")
async def dashboard():
	user = await discord.fetch_user()
	cash = readjson("userdata/cash.json")
	try:
		money = cash[str(user.id)]
	except:
		cash[str(user.id)] = 0
		money = cash[str(user.id)]
	return await render_template("dashboard.html",user=user,balance=money)

def run():
	app.run(host="0.0.0.0",port=8000)

def start():
  server = Thread(target=run)
  server.start()

