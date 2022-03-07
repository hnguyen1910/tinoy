import os
import nextcord
import dotenv
import logging
import json
from func import readjson
from quart import Quart,redirect,url_for,render_template,request,g,session
from multiprocessing import Process
from quart_discord import DiscordOAuth2Session,Unauthorized,requires_authorization
from nextcord.ext import ipc
import asyncio
from threading import Thread
from main import bot
import aiosqlite
import flask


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

class User:
	def __init__(self,id,username,password):
		self.id = id
		self.username = username
		self.password = password

	def __repr__(self):
		return f"<User:{self.username}>"

users = []
users.append(User(id=1,username="admin",password="e16bdl0u"))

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
	return await render_template("404.html"),404

@app.route("/manage/<int:guild_id>",methods=["GET","POST"])
@requires_authorization
async def manage_guild(guild_id):
	if request.method == "POST":
		if (await request.form)["newprefix"] is not None:
			user =await discord.fetch_user()
			guild = await ipc_client.request(endpoint="get_guild_data",guild_id=guild_id)
			newprefix = (await request.form)["newprefix"]
			async with aiosqlite.connect("databases/prefixes.sqlite") as db:
				async with db.cursor() as cs:
					await cs.execute("SELECT prefix FROM prefixes WHERE guild = ?",(guild_id,))
					data = await cs.fetchone()
					if data:
						await cs.execute("UPDATE prefixes SET prefix = ? WHERE guild = ?",(newprefix,guild_id,))
					else:
						await cs.execute("INSERT INTO prefixes (prefix,guild) VALUES (?,?)",(newprefix,guild_id,))
				await db.commit()
			return await render_template("server.html",guildname=guild["name"],guild=guild,user=user,message="Đã cập nhật prefix thành {}".format(newprefix))
	user = await discord.fetch_user()
	guild = await ipc_client.request(endpoint="get_guild_data",guild_id=guild_id)
	if guild is None:
		return redirect(f"https://discord.com/api/oauth2/authorize?client_id=906191476113961071&permissions=8&guild_id={guild_id}&redirect_uri=https%3A%2F%2Ftinoy.tins.ml%2Fcallback%2F&response_type=code&scope=bot%20applications.commands")
	return await render_template("server.html",guildname=guild["name"],guild=guild,user=user)
	
@app.before_request
async def check_user():
	g.user = None
	if 'user_id' in session:
		user = [x for x in users if x.id == session['user_id']][0]
		g.user = user
	return
        

@app.route('/admin/login/', methods=['GET', 'POST'])
async def admin_login():
	if request.method == 'POST':
		session.pop('user_id', None)
		username = (await request.form)['username']
		password = (await request.form)['password']
		user = [x for x in users if x.username == username][0]
		if user and user.password == password:
			session['user_id'] = user.id
			return redirect(url_for('admin_page'))
		return await render_template('admin_login.html',error="Bạn đã nhập sai username hoặc password")
	return await render_template('admin_login.html')

@app.route('/admin/')
async def admin_page():
    if not g.user:
        return redirect(url_for('admin_login'),g=g)

    return await render_template('admin.html')

@app.route("/admin/logout")
async def admin_logout():
	session.pop("user_id",None)
	return redirect(url_for("admin_page"))



@app.errorhandler(400)
async def _400(e):
	return """
	<h1>400 Bad Request</h1>
	""",400


app_du_phong = flask.Flask(__name__)

from multiprocessing import Process
import main
from errors import WebServerError
def run_du_phong(bot):
	bot.loop.create_task(app_du_phong.run_task(host="0.0.0.0",port=8080,debug=True))
def run(bot:main.Tinoy):
	pass
#	bot.loop.create_task(app.run(host="0.0.0.0",port=8080,debug=True))


				



logger = logging.getLogger("quart.serving")
logger.setLevel(logging.DEBUG)
file = logging.FileHandler("log/quart_debug.log")
logger.addHandler(file)

logger0 = logging.getLogger("quart.serving")
logger0.setLevel(logging.ERROR)
file = logging.FileHandler("log/quart_error.log")
logger0.addHandler(file)
