import json
from requests import post
from nextcord import Embed,Color
from nextcord.ext import commands
from nextcord.ext.commands import has_permissions, has_role, command, MissingPermissions, MissingRole, MissingRequiredArgument
from googletrans import Translator
from func import readjson,dumpjson

class General(commands.Cog):
	def __init__(self,bot):
		self.bot = bot
		self.antilink = {}

	@commands.group()
	async def backup(self,ctx):
		if ctx.invoked_subcommand is None:
			pass

	@backup.command()
	async def create(self,ctx):
		check = await ctx.guild.templates()
		if check is not None:
				await ctx.send("Đã phát hiện bản backup có sẵn,bạn có muốn xoá để tạo bản backup?  (y,n)\n**Bạn sẽ mất hết dữ liệu backup cũ đấyyyy**")
				def check1(m):
					return str(m.content) in ["y","n"]
				message = await self.bot.wait_for("message",check=check1)
				if str(message.content) == "y":
					for tems in check:
						await tems.delete()
					with open("userdata/backup.json","r") as f:
						backup = json.load(f)
					del backup[str(ctx.guild.id)]
					with open("userdata/backup.json","w") as f:
						json.dump(backup,f)
					await ctx.send("Đã xoá bản backup cũ :D")
				elif str(message.content) == "n":
						return await ctx.send("OK :D")
		template = await ctx.guild.create_template(name=f" {ctx.guild.name}",description=f"Backup cho máy chủ {ctx.guild.name}")
		url = template.url
		await ctx.send(f"Đã tạo backup link: {url}")
		with open("userdata/backup.json","r") as f:
			backup = json.load(f)
		backup[str(ctx.guild.id)] = str(url)
		with open("userdata/backup.json","w") as f:
			json.dump(backup,f)

	@backup.command()
	async def delete(self,ctx):
		check = await ctx.guild.templates()
		if check is not None:
			for tems in check:
				await tems.delete()
			with open("userdata/backup.json","r") as f:
				backup = json.load(f)
			del backup[str(ctx.guild.id)]
			with open("userdata/backup.json","w") as f:
				json.dump(backup,f)
			await ctx.send("Đã xoá backup thành công")
		else:
			await ctx.send("Không thể tìm thấy bản backup nào để xoá :/")
	@backup.command()
	async def link(self,ctx):
		check = await ctx.guild.templates()
		if check is not None:
			with open("userdata/backup.json","r") as f:
				backup = json.load(f)
				url = backup[str(ctx.guild.id)]
				await ctx.send(url)
				
	@commands.group(help="Stick tin nhắn của bạn")
	async def stick(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send("Bấm t!help stick để xem chi tiết cách dùng")
				
	@stick.command(help="Thêm tin nhắn được stick vào kênh")
	@has_permissions(manage_channels=True)
	async def add(self,ctx,*,message:str):
		with open("userdata/stick.json","r") as f:
			stickdata = json.load(f)
		if str(ctx.channel.id) in stickdata:
			await ctx.send("Đã có tin nhắn được stick trong kênh này,vui lòng xoá nó bằng lệnh t!stick remove")
		elif str(ctx.channel.id) not in stickdata:
			stickmes = await ctx.send(f"__**Đây là tin nhắn đã bị stick trong kênh này:**__\n{message}")
			stickdata[str(ctx.channel.id)] = stickmes.id
			with open("userdata/stick.json","w") as f:
				json.dump(stickdata,f)

	@commands.Cog.listener()
	async def on_message(self,message):
		with open("userdata/stick.json","r") as f:
			stickdata = json.load(f)
		if message.author == self.bot.user:
			return
		if str(message.channel.id) in stickdata:
			stickmes = await message.channel.fetch_message(int(stickdata[str(message.channel.id)]))
			oldstickmes = stickmes
			newstickmes = await message.channel.send(f"{oldstickmes.content}")
			await oldstickmes.delete()
			stickdata[str(message.channel.id)] = newstickmes.id
			with open("userdata/stick.json","w") as f:
				json.dump(stickdata,f)

	@stick.command(help="Xoá tin nhắn được stick ở kênh này")
	@has_permissions(manage_channels=True)
	async def remove(self,ctx):
		with open("userdata/stick.json","r") as f:
			stickdata = json.load(f)
		if str(ctx.channel.id) not in stickdata:
			return await ctx.send('Kênh này chưa có tin nhắn nào bị stick cả')
		del stickdata[str(ctx.channel.id)]
		with open("userdata/stick.json","w") as f:
			json.dump(stickdata,f)
		await ctx.send("Đã xoá tin nhắn được stick trong kênh")

	@commands.command()
	async def antifish(self,ctx):
		anti = readjson("guilddata/anti.json")
		if str(ctx.guild.id) not in anti:
			anti[str(ctx.guild.id)] = "Y"
			return
		anti[str(ctx.guild.id)] = "Y" if anti[str(ctx.guild.id)] == "N" else "N"
		mode = "bật" if anti[str(ctx.guild.id)] == "N" else "tắt"
		await ctx.send(f"Đã {mode} chế độ chống link scam(antifish)")
		dumpjson("guilddata/anti.json",anti)

	@commands.Cog.listener("on_message")
	async def antifishevent(self,mes):
		anti = readjson("guilddata/anti.json")
		if mes.author == self.bot.user:
			return
		if str(mes.guild.id) in anti:
			if anti[str(mes.guild.id)] == "Y":
				content = mes.content
				body = {"message":str(content)}
				head = {"User-Agent":"Tinoy (https://discord.com/oauth2/authorize?client_id=906191476113961071&permissions=8&scope=bot%20applications.commands)"}
				url = "https://anti-fish.bitflow.dev/check"
				API = post(url,data=body,headers=head)
				if int(API.status_code) in range(200,200):
					link,tincay,type,typetrans = None
					url = API.text
					await mes.delete()
					em  = Embed(title=f" **{link}** nhìn có vẻ giống link lừa đảo đấy (:",color=Color.red())
					em.add_field(name=f"Độ tin cậy: {tincay}", value=f"Loại: {type}({typetrans})\nĐược gửi bởi: {mes.author}({mes.author.mention})\nURL for test:{url}", inline=False)
					em.set_footer(text="Powered By Anti-Fish API")
					em.set_author(name=mes.author, icon_url=mes.author.avatar)
					await mes.channel.send(embed=em)
					listchannel = readjson("userdata/logchannel.json")
					if str(mes.guild.id) in listchannel:
						em0 = Embed(title="Nghi ngờ link lừa đảo!")
						em0.add_field(name=f"Link : {link}", value=f"Độ tin cậy: {tincay}\nLoại:{type}({typetrans})\nĐược gửi bởi: {mes.author}({mes.author.mention})", inline=False)
						channelid = listchannel[str(mes.guild.id)]
						channel = self.bot.get_channel(int(channelid))
						await channel.send(embed=em0)
					API.close()
		else:
			pass

	@commands.command()
	async def test_(self,ctx,link):
		url = "https://anti-fish.bitflow.dev/check"
		poster = post(url,data={"message":link})
		try:
			await ctx.send(poster.text)
		except Exception as e:
			await ctx.send(poster.status_code)
			await ctx.send(e.args)
			await ctx.send(poster.headers)
			await ctx.send(e)
			raise e
		await ctx.send("...")
				
			


def setup(bot):
	bot.add_cog(General(bot))
	