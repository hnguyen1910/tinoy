import os
import contextlib
import aiohttp
import nextcord
import aiosqlite
import datetime
#import errors
from nextcord.ext import commands,ipc,tasks

pf = os.getenv("prefix",".")

INVIS_CHAR = '‎'
INV_LINK = nextcord.utils.oauth_url(client_id=os.getenv('client_id'),permissions=nextcord.Permissions.administrator,scopes=('bot','applications.commands',))

class HelpEmbed(nextcord.Embed):
	def __init__(self,ctx, **kwargs):
		super().__init__(**kwargs)
		self.timestamp = datetime.datetime.utcnow()
		self.color=nextcord.Color.from_rgb(255,0,0)
		self.set_thumbnail(url=ctx.bot.user.display_avatar.url or ctx.client.user.display_avatar.url)
		self.add_field(name=INVIS_CHAR, value=f"[Mời tôi!]({INV_LINK})", inline=False)
		self.set_footer(text=f'Yêu cầu bởi {ctx.author.display_name or ctx.user.display_name}',icon_url=ctx.author.display_avatar.url or ctx.user.display_avatar.url)
		

# class HelpView(nextcord.ui.View):
# 	def __init__(self):
# 		super().__init__(timeout=None)
# 		self.add_item(nextcord.ui.Button(label="Server hỗ trợ(đang xây dựng)",style=nextcord.ButtonStyle.link,url="https://discord.gg/E9Qvadc8wz"))

class TinoyHelp(commands.HelpCommand):
	def __init__(self):
		super().__init__(command_attrs=dict(help="Lệnh trợ giúp của Tinoy",aliases=["commands","Command","Help"],extras=dict(cooldown=commands.cooldown(1,10,commands.BucketType.user))))

	async def send(self, **kwargs):
		await self.get_destination().send(**kwargs)
		
	async def send_bot_help(self, mapping):
		all_cogs = [cog for cog, cmds in mapping.items() if cog is not None and cog.qualified_name.islower() and len(cmds) > 0 and cog.qualified_name != "nsfw"]
		if self.context.channel.is_nsfw():
			all_cogs.append(self.context.bot.get_cog('nsfw'))
		embed =  HelpEmbed(title="Chào!",description=f"**Đây là các danh mục lệnh của tôi** :)\nBot có {len(self.context.bot.commands)} \n\n"+"\n".join([ f"**{cog.qualified_name.title()}** [ `{len(cog.get_commands())}` ]" for cog in all_cogs]))
		embed.add_field(name='==============================',value='========Original=============')
		nc_cm = []
		for cog,com in mapping.items():
			all_cm = []
			if cog:
				cog_name = cog.qualified_name
				cog_commands = cog.get_commands()
				_cl = []
				for command in cog_commands:
					all_cm.append(command)
					if command.hidden is False:
						_cl.append(command.name)
				commands_str ="`{}`".format("`, `".join(_cl))
				print(commands_str)
				if cog_commands is None:
					print("\n")
				elif cog_commands == []:
					print("\n")
				else:
					embed.add_field(name=cog_name,value=commands_str)
			for command in com:
				if command.cog_name is None:
					if command.hidden is not None:
						nc_cm.append(command.name)

		cm_str = "`{}`".format("`, `".join(nc_cm))
		embed.add_field(name="Chưa sắp xếp",value=cm_str)
		len_command = len(self.context.bot.commands)
		embed.description = f"Bot có {len_command} lệnh\nBạn cần trợ giúp thêm hay phát hiện ra bug? Hãy liên hệ {(await self.context.bot.application_info()).owner}" 
		for i in range(len(embed.fields)-2):
			print(i)
			if embed.fields[i].value is None or embed.fields[i].value == "``":
				embed.remove_field(i)
		await self.send(embed=embed)
				
	async def send_command_help(self, command:commands.Command):
		if command.cog_name == "nsfw" and not self.context.channel.is_nsfw():
			embed = nextcord.Embed(title='🔞Dừng lại!!!🔞',description='Cái này nhạy cảm lắm,vào kênh NSFW mà xem nhá',color=nextcord.Color.from_rgb(255,0,0))
			return await self.send(embed=embed)
		signature = self.get_command_signature(command) 
		help_str = f'''
		{command.description or command.help or "Không có mô tả"}
		**Cách dùng:**: {signature}
		'''
		if command.aliases:
			help_str += ','.join(['`' + str(alias) + '`' for alias in command.aliases])
		if command._buckets and (cooldown := command._buckets._cooldown): 
			help_str += f"**Thời gian chờ:** {cooldown.rate} lần mỗi {cooldown.per:.0f} giây"
		if cog := command.cog:
			help_str += f"**Danh mục:** {cog.qualified_name}"
		embed = HelpEmbed(title=command.qualified_name.title(), description=help_str)
		await self.send(embed=embed)


			
	async def send_help_embed(self, title, description, commands):
		embed = HelpEmbed(title=title, description=description or "Không có mô tả")
		if filtered_commands := await self.filter_commands(commands):
			for command in filtered_commands:
				embed.add_field(name=self.get_command_signature(command), value=command.description or command.help or "Không có mô tả")
		await self.send(embed=embed)
				
	async def send_group_help(self, group):
		title = self.get_command_signature(group)
		await self.send_help_embed(title, group.help, group.commands)
		
	async def send_cog_help(self, cog):
		if cog.qualified_name.lower() == "nsfw" and not self.context.channel.is_nsfw():
			embed = nextcord.Embed(title='🔞Dừng lại!!!🔞',description='Cái này nhạy cảm lắm,vào kênh NSFW mà xem nhá',color=nextcord.Color.from_rgb(255,0,0))
		cog = self.context.bot.get_cog(cog.qualified_name)
		cmd_str ="\n".join([f"`{e.name}` - {e.help or e.description}" for e in cog.get_commands()])
		embed = HelpEmbed(title=f"Danh mục {cog.qualified_name.title()}",description="**Đây là tất cả các lệnh:**\n\n" +cmd_str )
		await self.send(embed=embed)
		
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
		if self.is_ws_ratelimited():
			pass
			#raise errors.RateLimited()

			
	@tasks.loop(minutes=10)
	async def change_status(self):
		pf = os.getenv("prefix")
		await self.change_presence(activity=nextcord.Activity(type=nextcord.ActivityType.watching,name=f"{pf}help | {self.guild_count} servers,{self.user_count} users"))
		
	@tasks.loop(hours=1)
	async def bot_update(self):
		self.ipc.update_endpoints()


	@change_status.before_loop
	@bot_update.before_loop
	async def wait(self):
		await self.wait_until_ready()

	async def on_ready(self):
		self.on_time = nextcord.utils.utcnow()
		print('Bot đang đăng nhập vào {0.user}\n==========================='.format(self))

		self.guild_count =await self.ipc_client.request("get_guild_count")
		self.user_count =  await self.ipc_client.request("get_user_count")
		self.change_status.start()
		self.bot_update.start()


		#self.pinging.start()

	async def on_ipc_ready(self):
		print("Ipc đang chạy...")

	async def on_ipc_error(self,endpoint,error):
		print(f"{endpoint} đã xảy ra lỗi: {error}")

	async def on_webserver_run(self):
		print("Webserver Online!")


