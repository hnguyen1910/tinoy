import os
#import quart
import dotenv
import nextcord
from nextcord.ext import ipc
from quart import redirect,url_for,render_template,request,Quart,flash,session,send_from_directory
import aiosqlite
from func import create_new_account,get_balance,update_balance

from quart_nextcord import DiscordOAuth2Session,Unauthorized,requires_authorization



dotenv.load_dotenv()


app = Quart(__name__,template_folder="/bot/templates",static_folder='/bot/static',static_url_path='/')
app.secret_key = b"tinoy"
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "true"

app.config["DISCORD_CLIENT_ID"] = os.getenv("client_id")
app.config["DISCORD_CLIENT_SECRET"] = os.getenv("client_secret")
app.config["DISCORD_REDIRECT_URI"] =os.getenv("redirect_url")
app.config["DISCORD_BOT_TOKEN"] = os.getenv("Token")

ipc_client = ipc.Client(secret_key="tinoy")
discord = DiscordOAuth2Session(app)



@app.route("/")
async def home():
	logged = ""
	tu = await ipc_client.request("get_user_count")
	tg = await ipc_client.request("get_guild_count")
	if await discord.authorized:
		logged = True
		mem = await discord.fetch_user()
		money = await get_balance(mem.id)
		return await render_template("home.html",logged=logged,balance=money,user=mem.name,total_users=tu,total_guilds=tg)
	return await render_template("home.html",logged=logged,total_users=tu,total_guilds=tg)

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
			guild.icon = guild.icon_url if guild.icon_url is not None else "https://ik.imagekit.io/tcdn/cdn/noimagesv"
			guild.displayname = guild.name if len(guild.name) > 25 else guild.name[0:25] + '...'
			guilds.append(guild)

	guilds.sort(key=lambda x:x.classcolor == "redborder")
	return await render_template("manage.html",user=user,guilds=guilds)



@app.route("/login/")
async def login():
	try:
		return await discord.create_session(scope=['identify','guilds'])
	except Exception as e:
		raise e
		return str(e)

@app.errorhandler(Unauthorized)
async def redirect_unauthorized(e):
  session["url"] = request.url
  return redirect(url_for("login"))

@app.route("/callback/")
async def callback():
	await discord.callback()
	if session.get('url') is not None:
		return redirect(session.get('url'))
	else:
		return redirect(url_for('check'))

@app.route("/check/")
@requires_authorization
async def check():
	await discord.fetch_user()
	return redirect(url_for("home"))

@app.route("/logout/")
@requires_authorization
async def logout():
	discord.revoke()
	return redirect(url_for("home"))


@app.route("/invite/")
async def invite():
	iv = str(nextcord.utils.oauth_url(client_id=os.getenv("client_id"),scopes=('bot','applications.commands',)))+"&permissions=8"
	return redirect(iv)

@app.errorhandler(404)
async def _404_handler(e):
	
	return redirect(url_for("error_404"))

@app.route("/404/")
async def error_404():
	return await render_template("404.html"),404

@app.route("/manage/<int:guild_id>",methods=["GET","POST"])
@requires_authorization
async def manage_guild(guild_id):
	user =await discord.fetch_user()
	guild = await ipc_client.request(endpoint="get_guild_data",guild_id=guild_id)
	for g in(await discord.fetch_guilds()):
		if int(g.id) == guild_id:
			dguild = g
	if not dguild.permissions.manage_guild or not dguild.permissions.administrator:
		await flash("Bạn không có quyền quản lí máy chủ này")
		return redirect(url_for("manage"))
	
	if request.method == "POST":
		if (await request.form)["newprefix"] is not None:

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
			guild.newprefix = newprefix
			return await render_template("server.html",guild=guild,user=user,message="Đã cập nhật prefix thành {}".format(newprefix))
			
	if guild is None:
		# url = str(nextcord.utils.oauth_url(client_id=os.getenv("client_id"),scopes=('bot','applications.commands',),redirect_uri=os.getenv("redirect_url"),))+"&permissions=8"
		# return redirect(url)

		return await discord.create_session(scope=['identify','guilds','bot','applications.commands'],permissions=8,guild_id=guild_id,disable_guild_select='true')
	return await render_template("server.html",guild=guild,user=user)

@app.errorhandler(400)
async def _400(e):
	return """
	<h1>400 Bad Request</h1>
	""",400

@app.errorhandler(500)
async def _500(e):
	return f"""
	<h1>500 Internal Server Error </h1>
	<br><p>There's something wrong with server<p>
	""",500


def setup(bot):
	import asyncio
	from hypercorn.asyncio import serve
	from configs import config
	bot.app = bot
	bot.loop.create_task(serve(app,config))
#	bot.loop.create_task(app.run_task(host="0.0.0.0",port=8080,debug=True)) e


