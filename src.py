import nextcord
import datetime
import func
import os
from dotenv import load_dotenv
import contextlib
import aiohttp
import topgg
import errors
from nextcord.ext import commands,ipc,tasks


load_dotenv()

def get_owner_commands(bot) -> list:
	command = ["reload_cogs"]
	co = []
	for item in command:
		com = bot.get_command(str(item))
		co.append(com)
	return co

class HelpEmbed(nextcord.Embed):
	def __init__(self, **kwargs):
		super().__init__(**kwargs)
		self.timestamp = datetime.datetime.utcnow()
		text = "Dùng t!help [tên lệnh] và t!<tên lệnh> -h để xem chi tiết về lệnh hoặc t!help [tên danh mục] để xem chi tiết về danh mục đó | <> là bắt buộc"" | [] là tuỳ chọn"
		self.set_footer(text=text)
		self.color = nextcord.Color.blurple()

class HelpView(nextcord.ui.View):
	def __init__(self):
		super().__init__(timeout=None)
		self.add_item(nextcord.ui.Button(label="Server hỗ trợ(đang xây dựng)",style=nextcord.ButtonStyle.link,url="https://discord.gg/E9Qvadc8wz"))

class TinoyHelp(commands.HelpCommand):
	def __init__(self):
		super().__init__(command_attrs=dict(help="Lệnh trợ giúp của Tinoy",aliases=["commands","Command","Help"],extras=dict(cooldown=commands.cooldown(1,10,commands.BucketType.user))))
	async def send(self, **kwargs):
		await self.get_destination().send(**kwargs)
		
	async def send_bot_help(self, mapping):
		ctx = self.context
		embed = HelpEmbed(title=f"{ctx.me.display_name} Help")
		embed.set_thumbnail(url=ctx.me.avatar)
		usable = 0 
		for cog, commands in mapping.items(): 
			if filtered_commands := await self.filter_commands(commands): 
				amount_commands = len(filtered_commands)
				usable += amount_commands
				if cog: 
					name = cog.qualified_name
					description = cog.description or "N/A(unknown)"
				else:
					name = "Nope"
					description = "Lệnh nhưng chưa được xếp vào danh mục riêng"
				embed.add_field(name=f"{name} [{amount_commands}]", value=description)
			len_command = 0
			for command in ctx.bot.commands:
				if not command.hidden:
					len_command += 1
			embed.description = f"Bot có {len_command} lệnh\nBạn cần trợ giúp thêm hay phát hiện ra bug? Hãy liên hệ {(await self.context.bot.application_info()).owner}" 
			
		await self.send(embed=embed)
				
	async def send_command_help(self, command):
		for item in get_owner_commands(self.context.bot):
			if command == item:
				raise commands.CommandNotFound()
		signature = self.get_command_signature(command) 
		embed = HelpEmbed(title=signature, description=command.help or "Không có mô tả")
		if cog := command.cog:
			embed.add_field(name="Danh mục", value=cog.qualified_name)
		can_run = "Không"
		with contextlib.suppress(commands.CommandError):
			if await command.can_run(self.context):
				can_run = "Có"
          
			embed.add_field(name="Dùng được không?", value=can_run)
		if command._buckets and (cooldown := command._buckets._cooldown): 
			embed.add_field(name="Thời gian chờ",value=f"{cooldown.rate} lần mỗi {cooldown.per:.0f} giây",)
		await self.send(embed=embed)
			
	async def send_help_embed(self, title, description, commands):
		embed = HelpEmbed(title=title, description=description or "Không có mô tả")
		if filtered_commands := await self.filter_commands(commands):
			for command in filtered_commands:
				embed.add_field(name=self.get_command_signature(command), value=command.help or "Không có mô tả")
		await self.send(embed=embed)
				
	async def send_group_help(self, group):
		title = self.get_command_signature(group)
		await self.send_help_embed(title, group.help, group.commands)
		
	async def send_cog_help(self, cog):
		title = cog.qualified_name or "none"
		await self.send_help_embed(f'{title}', cog.description, cog.get_commands())
		
	async def command_not_found(self,string):
		await self.send(content=str(f'Không tìm thấy lệnh **{string}** trong danh sách lệnh'))
		
	async def subcommand_not_found(self,command, string):
		if not command.commands:
			await self.send(content=str(f'Lệnh **{command.qualified_name}** không có lệnh con'))
		else:
			await self.send(content=str(f'Không tìm thấy lệnh con nào của **{command.qualified_name}** tên là **{string}**'))


class Tinoy(commands.Bot):
	def __init__(self,prefix,*args,**kwargs):
		super().__init__(command_prefix=prefix,*args,**kwargs)
		self.ipc = ipc.Server(self,host="0.0.0.0",port=8081,secret_key="tinoy")
		self.ipc_client = ipc.Client(secret_key="tinoy")
		self.help_command = TinoyHelp()
		self.dblclient = topgg.DBLClient(self,os.getenv("DBL_Token"))
		if self.is_ws_ratelimited():
			raise errors.RateLimited()
		
	@tasks.loop(minutes=10)
	async def change_status(self):
		pf = os.getenv("prefix")
		await self.change_presence(activity=nextcord.Activity(type=nextcord.ActivityType.watching,name=f"{pf}help | {self.guild_count} servers,{self.user_count} users"))

	@tasks.loop(minutes=1)
	async def pinging(self):
		async with aiohttp.ClientSession() as cs:
			async with cs.get("https://tinoy.tins.ml/") as r:
				await r.text()
		
	@tasks.loop(hours=1)
	async def bot_update(self):
		self.ipc.update_endpoints()


	@change_status.before_loop
	@bot_update.before_loop
	async def wait(self):
		await self.wait_until_ready()

	async def on_ready(self):
		import aiosqlite
		async with aiosqlite.connect("databases/economy.sqlite") as db:
			async with db.cursor() as cs:
				await cs.execute("CREATE TABLE IF NOT EXISTS economy (user_id INTEGER,money_count INTEGER)")
			await db.commit()
		async with aiosqlite.connect("databases/prefixes.sqlite") as db:
			async with db.cursor() as cs:
				await cs.execute("CREATE TABLE IF NOT EXISTS prefixes (prefix TEXT,guild INTEGER)")
			await db.commit()
		async with aiosqlite.connect("databases/logging.sqlite") as db:
			async with db.cursor() as cs:
				await cs.execute("CREATE TABLE IF NOT EXISTS logging (channel INTEGER,guild INTEGER)")
			await db.commit()
		async with aiosqlite.connect("guilds.db") as db:
			async with db.cursor() as cs:
				await cs.execute("CREATE TABLE IF NOT EXISTS ar (guild INTEGER,ar_dict TEXT)")
			await db.commit()
		self.guild_count =await self.ipc_client.request("get_guild_count")
		self.user_count =  await self.ipc_client.request("get_user_count")
		self.change_status.start()
		self.bot_update.start()
		print('Bot đang đăng nhập vào {0.user}\n==========================='.format(self))
		self.on_time = nextcord.utils.utcnow()
		self.pinging.start()

	async def on_ipc_ready(self):
		print("Ipc đang chạy...")

	async def on_ipc_error(self,endpoint,error):
		print(f"{endpoint} đã xảy ra lỗi: {error}")

	async def on_webserver_run(self):
		print("Webserver Online!")

class Test:
	def __init__(self):
		self.command = None
bot = Test


