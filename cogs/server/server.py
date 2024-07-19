import os
import dotenv
import nextcord
from nextcord.ext import ipc
from quart import redirect,url_for,render_template,request,Quart,flash,session,send_from_directory
from quart_nextcord import DiscordOAuth2Session,Unauthorized,requires_authorization
from hypercorn.config import Config
from urllib.parse import urlparse
from utils import update_prefix

class ProductionConfig(Config):
    def __init__(self):
        self.bind = ["0.0.0.0:8080"]
        self.server_names = ["tinoy.tinvn.eu.org","tinoy.fly.dev"]

dotenv.load_dotenv()

app = Quart(__name__,template_folder="/bot/templates",static_folder='/bot/static',static_url_path='/static')
app.secret_key = b"tinoy"
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "true"

app.config["DISCORD_CLIENT_ID"] = os.getenv("CLIENT_ID")
app.config["DISCORD_CLIENT_SECRET"] = os.getenv("CLIENT_SECRET")
app.config["DISCORD_REDIRECT_URI"] =os.getenv("REDIRECT_URL")
app.config["DISCORD_BOT_TOKEN"] = os.getenv("TOKEN")
app.config["BOT_VERSION"] = None

ipc_client = ipc.Client(secret_key="tinoy")
discord = DiscordOAuth2Session(app)
HIDDEN_ROUTES = ("/callback","/check","/404")
BASE_URL = "https://tinoy.tinvn.eu.org/"

#? Landing page

@app.route("/")
async def home():
	logged = ""
	tu = await ipc_client.request("get_user_count")
	tg = await ipc_client.request("get_guild_count")
	tc = await ipc_client.request("get_command_count")
	if (await discord.authorized):
		logged = True
		mem = await discord.fetch_user()
		return await render_template("home.html",logged=logged,user=mem.name,total_users=tu,total_guilds=tg,total_commands=tc,botversion=app.config['BOT_VERSION'])
	return await render_template("home.html",logged=logged,total_users=tu,total_guilds=tg,total_commands=tc)

#? Discord manage dashboard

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
			guild.shortname = (guild.name[:25] + '...') if len(guild.name) > 28 else guild.name
			guilds.append(guild)

	guilds.sort(key=lambda x:x.classcolor == "redborder")
	return await render_template("manage.html",user=user,guilds=guilds)

@app.route("/login/")
async def login():
	try:
		return await discord.create_session(scope=['identify','guilds'])
	except Exception as e:
		raise e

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
	invite_url = str(nextcord.utils.oauth_url(client_id=os.getenv("CLIENT_ID")))
	return redirect(invite_url)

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
			await update_prefix(newprefix,guild_id)
			guild["prefix"] = newprefix
			await flash(message="Đã cập nhật prefix thành {}".format(newprefix))
			return await render_template("server.html",guild=guild,user=user)
			
	if guild is None:
		# url = str(nextcord.utils.oauth_url(client_id=os.getenv("client_id"),scopes=('bot','applications.commands',),redirect_uri=os.getenv("redirect_url"),))+"&permissions=8"
		# return redirect(url)

		return await discord.create_session(scope=['identify','guilds','bot','applications.commands'],guild_id=guild_id,disable_guild_select='true')
	return await render_template("server.html",guild=guild,user=user)

#? Errors
@app.errorhandler(Unauthorized)
async def redirect_unauthorized(e):
  session["url"] = request.url
  return redirect(url_for("login"))

@app.errorhandler(400)
async def _400(e):
	return f"<h1>400 Bad Request</h1><br><p>You made a bad request :(</p><br><h3>For tech people</p><br>{e}",400

@app.errorhandler(404)
async def _404_handler(e):
	return redirect(url_for("error_404"))

@app.route("/404/")
async def error_404():
	return await render_template("404.html"),404

@app.errorhandler(500)
async def _500(e):
	return f"<h1>500 Internal Server Error </h1><br><p>Oh no! There's something wrong with my server :( Try again later then.<p><br><h3>For tech people</h3><br>{e}",500

#? SEARCH ENGINES
@app.route('/robots.txt')
@app.route('/sitemap.txt')
@app.route('/sitemap.xml')
async def static_from_root():
    return await send_from_directory(app.static_folder, request.path[1:])

@app.before_serving
async def generate_static_files():
	host_components = urlparse(BASE_URL)
	host_base = host_components.scheme + "://" + host_components.netloc

	# static_urls = list()
	disallows = list()
	txt_urls = list()

	for rule in app.url_map.iter_rules():
		if not str(rule).startswith(HIDDEN_ROUTES):
			if "GET" in rule.methods and len(rule.arguments) == 0:
				# url = {
				# 	"loc": f"{host_base}{str(rule)}",
				# }
				# static_urls.append(url)
				txt_urls.append(f"{host_base}{str(rule)}")

	for path in HIDDEN_ROUTES:
		url = {
			"disallow": str(path)
		}
		disallows.append(url)

	# xml_sitemap = await render_template("search/sitemap.xml", static_urls=static_urls, host_base=host_base)
	txt_robots = await render_template("search/robots.txt",disallows=disallows,domain=host_components.netloc)
	txt_sitemap = "\n".join(txt_urls)

	# with open('./static/sitemap.xml','x') as fp:
	# 	fp.write(xml_sitemap)

	with open('./static/robots.txt','x') as fp:
		fp.write(txt_robots)	

	with open("./static/sitemap.txt","x") as fp:
		fp.write(txt_sitemap)

#? Setup function

def setup(bot):
	from hypercorn.asyncio import serve
	app.config["BOT_VERSION"] = bot.version
	bot.server = app
	bot.loop.create_task(serve(app,ProductionConfig()))


