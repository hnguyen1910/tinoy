import nextcord
import json
import datetime
from nextcord.ext import commands
from nextcord import Color,Embed,VerificationLevel,Status,TextChannel,VoiceChannel
from nextcord.ext.commands import has_permissions,bot_has_permissions
import googletrans
from func import in_math
from io import BytesIO
from aiohttp import ClientSession

class Utils(commands.Cog):
	def __init__(self,bot):
		self.bot = bot

	@commands.command(aliases=["infosv","svinfo","infoserver","server"])
	async def serverinfo(self,ctx:commands.Context):
		online_count = 0
		voice_count = 0
		text_count = 0
		boost_count = ctx.guild.premium_subscription_count
		level_verify = ctx.guild.verification_level
		if level_verify == VerificationLevel.low:
			level_verify = "thấp"
		elif level_verify == VerificationLevel.none:
			level_verify = "không có"
		elif level_verify == VerificationLevel.medium:
			level_verify = "trung bình"
		elif level_verify == VerificationLevel.high:
			level_verify = "cao"
		elif level_verify == VerificationLevel.highest:
			level_verify = "cao nhất"
		for member in ctx.guild.members:
			if member.status != Status.offline:
				online_count += 1
		for channel in ctx.guild.channels:
			if type(channel) == TextChannel:
				text_count += 1
			elif type(channel) == VoiceChannel:
				voice_count += 1
		sve = Embed(title="ℹ️ Thông tin về server",color=Color.random())
		sve.set_author(name=ctx.guild.name, icon_url=ctx.guild.icon)
		sve.set_thumbnail(url=ctx.guild.icon)
		sve.add_field(name="🆔 ID server",value=ctx.guild.id,inline=False)
		sve.add_field(name="📅 Được tạo vào:",value=str(nextcord.utils.format_dt(ctx.guild.created_at, style="R")),inline=False)
		sve.add_field(name=f"👥 Tổng thành viên ({ctx.guild.member_count})",value=f"**{online_count}** Online\n**{boost_count}** nâng cấp (boost)",inline=False)
		sve.add_field(name=f"#️⃣ Tổng số kênh ({len(ctx.guild.channels)})",value=f"**{text_count}** kênh chat | **{voice_count}** kênh thoại",inline=False)
		sve.add_field(name=f"🎨 Tổng vai trò ({len(ctx.guild.roles)})", value=f"Nếu muốn xem danh sách các vai trò,dùng lệnh **{ctx.prefix}roles**", inline=False)
		sve.add_field(name="👑 Sở hữu bởi:",value=f"{ctx.guild.owner.mention}({ctx.guild.owner})",inline=False)
		sve.add_field(name="🌍 Những thứ khác:",value=f"Tổng số emoji: **{len(ctx.guild.emojis)}**\nCấp độ bảo mật: **{level_verify}**")
		sve.set_footer(text=f"Yêu cầu bởi {ctx.author}",icon_url=ctx.author.display_avatar)
		await ctx.send(embed=sve)

	@commands.command()
	async def roles(self,ctx):
		roles = []
		for role in ctx.guild.roles:
			roles.append(role.mention)
		roles.reverse()
		stry = "\n".join(roles)
		rolese = Embed(title=f"Các vai trò của server({len(ctx.guild.roles)} vai trò) ",description=stry)
		await ctx.send(embed=rolese)
			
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
			await ctx.send_help(ctx.command)
				
	@stick.command(help="Thêm tin nhắn được stick vào kênh")
	@has_permissions(manage_channels=True)
	async def add(self,ctx,*,message:str):
		with open("userdata/stick.json","r") as f:
			stickdata = json.load(f)
		if str(ctx.channel.id) in stickdata:
			await ctx.send("Đã có tin nhắn được stick trong kênh này,vui lòng xoá nó bằng lệnh t!stick remove")
		elif str(ctx.channel.id) not in stickdata:
			stickmes = await ctx.send(f"__**Đây là tin nhắn đã bị stick trong kênh này:**__\n\n{message}")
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
			try:
				oldstickmes = await message.channel.fetch_message(int(stickdata[str(message.channel.id)]))
			except:
				del stickdata[str(message.channel.id)]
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

	@commands.command(aliases=['trans','dich'])
	@commands.cooldown(1,5,commands.BucketType.user)
	async def translate(self,ctx,lang,*,text):
		trans = googletrans.Translator(raise_exception=True)
		try:
			k = trans.translate(text,dest=lang)
		except Exception as e:
			return await ctx.send('Bạn đã nhập sai ngôn ngữ! Để xem ngôn ngữ hỗ trợ,dùng lệnh {0.prefix}langlist | {1}'.format(ctx,e))
		transem = nextcord.Embed(description=k.text,color=nextcord.Color.blue(),timestamp=datetime.datetime.utcnow())
		transem.set_author(name=f'{ctx.author} đã dùng lệnh dịch!',icon_url=ctx.author.avatar)
		transem.set_footer(text=f'Được dịch từ *{text}*')
		await ctx.send(embed=transem)

	@commands.command()
	@commands.check(in_math)
	async def math(self,ctx,num1:int,math,num2:int):
		try:
			num1 = int(num1)
			num2 = int(num2)
		except:
			await ctx.send("Bạn đã nhập một số không hợp lệ,vui lòng thử lại")
			return
		if math == "+" :
			kq = str(num1+num2)
		elif math == "-":
			kq = str(num1 - num2)
		elif math == "x":
			kq = str(num1 * num2)
		elif math == ":":
			kq = str(num1 / num2)
		await ctx.send(f"Kết quả là: {kq}")
	@math.error
	async def math_error(self,ctx,error):
		if isinstance(error,commands.errors.CheckFailure):
			await ctx.send("Bạn đã nhập sai cú pháp hoặc phép tính!\nCú pháp: t!math <num1> <dấu> <num2>\n(Các dấu là : [+,-,x,:])")
		else:
			raise error

	@commands.command(aliases=["uploademo","emoadd2","makeemo","createemo","taoemo"])
	async def lamemoji(self,ctx,*,name):
		name.replace(" ","_")
		if ctx.message.attachments:
			
			value = BytesIO(await ctx.message.attachments[0].read()).getvalue()
			
			try:
				emoji = await ctx.guild.create_custom_emoji(name=name,image=value)
			except Exception as e:
				await ctx.send(f"Đã có lỗi xảy ra | {e}")
				raise e
				return
			await ctx.send(f"Emoji đã được tạo! Nó đây : {emoji}")
			return
		else:
			await ctx.send("Và vâng,tôi hình như không thấy tệp hình ảnh bạn đã gửi.1 là bạn đúng,2 là mình đúng.")

	@commands.command(aliases=["stealemo","cuopemoji","cuopemo","emoadd"])
	async def stealemoji(self,ctx,url,*,name):
		name.replace(" ","_")

		guild = ctx.guild
		async with ClientSession() as cs:
			async with cs.get(url) as r:
				try:
					convert = BytesIO(await r.read())
					evalue = convert.getvalue()
					if r.status in range(200,299):
						try:
							emoji = await guild.create_custom_emoji(name=name,image=evalue)
							await ctx.send(f"👍 | Đã thêm emoji thành công!Nó đây: {emoji}")
						except Exception as e:
							print(e)
							return await ctx.send(f"Một lỗi đã xảy ra !\nLỗi nè:{e}")
						await cs.close()
					else:
						await ctx.send("Không thể xử lý link :/")				
				except nextcord.HTTPException as e:
						await ctx.send(f"Link này bị gì ấy | {e}")


def setup(bot):
	bot.add_cog(Utils(bot))