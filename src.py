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
INV_LINK = nextcord.utils.oauth_url(client_id=os.getenv('client_id'),scopes=('bot','applications.commands',)) + '&permissions=8'

class HelpEmbed(nextcord.Embed): #Can be use for both Context and Interaction
	def __init__(self,ctx, **kwargs):
		super().__init__(**kwargs)
		self.timestamp = datetime.datetime.utcnow()
		self.color=nextcord.Color.from_rgb(255,0,0)
		self.set_author(name=ctx.bot.user.display_name or ctx.client.user.display_name,icon_url=ctx.bot.user.display_avatar.url or ctx.client.user.display_avatar.url)
		self.add_field(name=INVIS_CHAR, value=f"[Mời tôi!]({INV_LINK})", inline=False)
		self.set_footer(text=f'Yêu cầu bởi {ctx.author.display_name or ctx.user.display_name}',icon_url=ctx.author.display_avatar.url or ctx.user.display_avatar.url)
		


class HelpSelect(nextcord.ui.Select):
	def __init__(self, ctx: commands.Context, options):
		super().__init__(placeholder="Hãy chọn một danh mục", options=options)
		self.ctx = ctx

	async def callback(self, inter: nextcord.Interaction):
		self.view.children[0].disabled = False
		if self.values[0].lower() == "nsfw" and not self.ctx.channel.is_nsfw():
			embed = nextcord.Embed(title='🔞Dừng lại!!!🔞',description='Cái này nhạy cảm lắm,vào kênh NSFW mà xem nhá',color=nextcord.Color.from_rgb(255,0,0))
			await inter.send(embed=embed)
			return 
		cog = self.ctx.bot.get_cog(self.values[0])
		cmd_str ="\n".join([f"`{e.name}` - {e.help or e.description}" for e in cog.get_commands()])
		embed = HelpEmbed(ctx=self.ctx,title=f"Danh mục {self.values[0].title()}",description="**Đây là tất cả các lệnh:**\n\n" +cmd_str )
		await inter.edit(embed=embed, view=self.view)


class HelpMenu(nextcord.ui.View):
	def __init__(self, ctx: commands.Context, mapping):
		super().__init__(timeout=None)
		self.ctx = ctx
		self.mapping = mapping

	@nextcord.ui.button(label="Trang chủ", emoji="🏠", style=nextcord.ButtonStyle.blurple, disabled=True)
	async def home(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
		for item in self.children:
			item.disabled = False
		button.disabled = True

		all_cogs = []
		for cog,cmds in self.mapping.items():
			if cog is not None and len(cmds) > 0 and cog.qualified_name.lower() != "nsfw" and cog.qualified_name.lower() != 'owneronly':
				all_cogs.append(cog)
			if cog is not None and cog.qualified_name.lower() == 'nsfw':
				nsfw_cog = cog
		if self.ctx.channel.is_nsfw():
			all_cogs.append(nsfw_cog)

		def e(s):
			return s.qualified_name
		all_cogs.sort(key=e)

		embed =  HelpEmbed(ctx=self.ctx,title="Chào!",description=f"**Đây là các danh mục lệnh của tôi** :)\nBot có {len(self.ctx.bot.commands)} lệnh \n\n" + "\n".join([ f"**{cog.qualified_name.title()}** [ `{len(cog.get_commands())}` ]" for cog in all_cogs]))
		embed.set_thumbnail(url=self.ctx.bot.user.display_avatar.url)
		view = HelpMenu(self.ctx, self.mapping)
		select = HelpSelect(
			self.ctx,
			[nextcord.SelectOption(
				label=cog.qualified_name.title(),
				value=cog.qualified_name,
				description=cog.description
			) for cog in all_cogs]
		)
		view.add_item(select)
		await interaction.edit(embed=embed, view=self)

	# @nextcord.ui.button(label="Tất cả lệnh", emoji="📜", style=nextcord.ButtonStyle.blurple)
	# async def commands_list(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
	# 	for item in self.children:
	# 		item.disabled = False
	# 	button.disabled = True
	# 	embed = HelpEmbed(ctx=self.ctx,title="Tất cả lệnh:",description=f"Hãy dùng `{self.ctx.clean_prefix}help <tên lệnh>` để biết thêm chi tiết")

	# 	for cog,cmds in self.mapping.items():
	# 		if cog is not None and len(cmds) > 0 and cog.qualified_name.lower() != "nsfw" and cog.qualified_name.lower() != 'owneronly':
	# 			value = ", ".join([f"`{command.name}`" for command in cmds])
	# 		elif cog is not None and cog.qualified_name.lower() == 'nsfw':
	# 			nsfw_cog = cog
	# 		elif self.ctx.channel.is_nsfw():
	# 			value = "Please go to a NSFW channel to view this commands!" if not self.ctx.channel.is_nsfw() else ", ".join([f"`{command.name}`" for command in nsfw_cog.get_commands()])
					
	# 		embed.add_field(name=f"{cog.qualified_name.title()}",value=value,inline=False)

	# 	await interaction.edit(embed=embed, view=self)

	@nextcord.ui.button(label="Xoá menu", emoji='🛑', style=nextcord.ButtonStyle.danger)
	async def delete_menu(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
		await interaction.message.delete()

	async def interaction_check(self, interaction: nextcord.Interaction):
		if interaction.user == self.ctx.author:
			return True
		await interaction.send("Không phải lệnh của bạn ._.", ephemeral=True)


class TinoyHelp(commands.HelpCommand):
	def __init__(self):
		super().__init__(command_attrs=dict(help="Lệnh trợ giúp của Tinoy",aliases=["commands","Command","Help"],extras=dict(cooldown=commands.cooldown(1,10,commands.BucketType.user))))

	async def send(self, **kwargs):
		await self.get_destination().send(**kwargs)
		
	async def send_bot_help(self, mapping):

		
		
		all_cogs = []
		
		for cog,cmds in mapping.items():
			if cog is not None and len(cmds) > 0 and cog.qualified_name.lower() != "nsfw" and cog.qualified_name.lower() != 'owneronly':
				all_cogs.append(cog)
			if cog is not None and cog.qualified_name.lower() == 'nsfw':
				nsfw_cog = cog
		if self.context.channel.is_nsfw():
			all_cogs.append(nsfw_cog)

		def s(e):
			return e.qualified_name
		all_cogs.sort(key=s)

		embed =  HelpEmbed(ctx=self.context,title="Chào!",description=f"**Đây là các danh mục lệnh của tôi** :)\nBot có {len(self.context.bot.commands)} lệnh \n\n" + "\n".join([ f"**{cog.qualified_name.title()}** [ `{len(cog.get_commands())}` ]" for cog in all_cogs]))
		embed.set_thumbnail(url=self.context.bot.user.display_avatar.url)
		view = HelpMenu(self.context, mapping)
		select = HelpSelect(
			self.context,
			[nextcord.SelectOption(
				label=cog.qualified_name.title(),
				value=cog.qualified_name,
				description=cog.description
			) for cog in all_cogs]
		)
		view.add_item(select)
		# nc_cm = []
		# for cog in all_cogs:
		# 	all_cm = []
		# 	_cl = []
		# 	cog_name = cog.qualified_name
		# 	cog_commands = cog.get_commands()
		# 	for command in cog_commands:
		# 		all_cm.append(command)
		# 		if command.hidden is False:
		# 			_cl.append(command.name)
		# 	commands_str ="`{}`".format("`, `".join(_cl))
		# 	if cog_commands is not None and cog_commands != []:
		# 		embed.add_field(name=cog_name,value=commands_str)
		# for command in cmds:
		# 	if command.cog_name is None:
		# 		if command.hidden is not None:
		# 			nc_cm.append(command.name)

		# cm_str = "`{}`".format("`, `".join(nc_cm))
		# embed.add_field(name="Lệnh trợ giúp",value=cm_str)
		# for i in range(len(embed.fields)-2):
		# 	print(i)
		# 	if embed.fields[i].value is None or embed.fields[i].value == "``":
		# 		embed.remove_field(i)
		await self.send(embed=embed,view=view)
				
	async def send_command_help(self, command):
		if command.cog_name.lower() == "nsfw" and not self.context.channel.is_nsfw():
			embed = nextcord.Embed(title='🔞Dừng lại!!!🔞',description='Cái này nhạy cảm lắm,vào kênh NSFW mà xem nhá',color=nextcord.Color.from_rgb(255,0,0))
			await self.send(embed=embed)
			return 
		
		signature = self.get_command_signature(command) 
		help_str = f'''
		{command.description or command.help or "Không có mô tả"}
		**Cách dùng:**
		```{signature}```
		'''
		if command.aliases:
			help_str += ('\n**Tên khác:** ' + ','.join(['`' + str(alias) + '`' for alias in command.aliases]))
		if command._buckets and (cooldown := command._buckets._cooldown): 
			help_str += f"\n**Thời gian chờ:** {cooldown.rate} lần mỗi {cooldown.per:.0f} giây"
		if cog := command.cog:
			help_str += f"\n**Danh mục:** {cog.qualified_name}"
		embed = HelpEmbed(ctx=self.context,title=command.qualified_name.title(), description=help_str)
		await self.send(embed=embed)


			
	# async def send_help_embed(self, title, description, commands):
	# 	embed = HelpEmbed(title=title, description=description or "Không có mô tả")
	# 	if filtered_commands := await self.filter_commands(commands):
	# 		for command in filtered_commands:
	# 			embed.add_field(name=self.get_command_signature(command), value=command.description or command.help or "Không có mô tả")
	# 	await self.send(embed=embed)
				
	async def send_group_help(self, group):
		prefix = self.context.clean_prefix
		embed = HelpEmbed(ctx=self.context,title=group.qualified_name.title(),description=group.description)
		embed.add_field(name="Subcommands:",value="\n".join([f"`{prefix}{cmd.qualified_name}{' ' + cmd.signature if cmd.signature else ''}` - {cmd.help}" for cmd in group.commands]),inline=False)
		await self.send(embed=embed)
		
	async def send_cog_help(self, cog):
		if cog.qualified_name.lower() == "nsfw" and not self.context.channel.is_nsfw():
			embed = nextcord.Embed(title='🔞Dừng lại!!!🔞',description='Cái này nhạy cảm lắm,vào kênh NSFW mà xem nhá',color=nextcord.Color.from_rgb(255,0,0))
		cmd_str ="\n".join([f"`{e.name}` - {e.help or e.description}" for e in cog.get_commands()])
		embed = HelpEmbed(ctx=self.context,title=f"Danh mục {cog.qualified_name.title()}",description="**Đây là tất cả các lệnh:**\n\n" +cmd_str )
		await self.send(embed=embed)
		
	async def command_not_found(self,string):
		cogs = self.context.bot.cogs
		for cog_name,cog in cogs.items():
			if cog_name.lower() == string.lower():
				await self.send_cog_help(cog)
				return
		await self.send(content=str(f'Không tìm thấy lệnh/danh mục **{string}** trong danh sách'))
		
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


