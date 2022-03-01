import nextcord
from nextcord.ext import commands
from nextcord import slash_command,SlashOption,Interaction,user_command,VerificationLevel,Status,VoiceChannel,TextChannel,Embed,Color
from nextcord.interactions import Interaction as intcontext

class Slash(commands.Cog):
	def __init__(self,bot):
		self.bot = bot

	guildsid = 916933498500153414

	@slash_command(name="server",description="Hiển thị thông tin về server")
	async def server(self,ctx:Interaction):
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
		sve.add_field(name=f"🎨 Tổng vai trò ({len(ctx.guild.roles)})", value=f"Nếu muốn xem danh sách các vai trò,dùng lệnh **/roles**", inline=False)
		sve.add_field(name="👑 Sở hữu bởi:",value=f"{ctx.guild.owner.mention}({ctx.guild.owner})",inline=False)
		sve.add_field(name="🌍 Những thứ khác:",value=f"Tổng số emoji: **{len(ctx.guild.emojis)}**\nCấp độ bảo mật: **{level_verify}**")
		sve.set_footer(text=f"Yêu cầu bởi {ctx.user}",icon_url=ctx.user.display_avatar)
		await ctx.send(embed=sve)

	@slash_command(name="roles",description="Hiển thị tất cả các role của server")
	async def roles(self,ctx:Interaction):
		roles = []
		for role in ctx.guild.roles:
			roles.append(role.mention)
		roles.reverse()
		stry = "\n".join(roles)
		rolese = Embed(title=f"Các vai trò của server({len(ctx.guild.roles)} vai trò) ",description=stry)
		await ctx.send(embed=rolese)
		
	@slash_command(description="Lặp lại bất cứ thứ gì mà bạn nói :v")
	async def repeat(self,interaction:Interaction,message):
		await interaction.response.send_message(message)
		
	@slash_command(name="ping",description="Pong!Show ping của bot")
	async def ping(self,interaction:Interaction):
		latency = round(self.bot.latency * 1000)
		await interaction.send("Pong!!! \n"+str(latency)+"ms" )
		
	@slash_command(name="whatttttt",description="UwU lệnh gì đây")
	async def hidden(self,inter:Interaction):
		await inter.send("ÓwÒ Bạn đã tìm ra lệnh hidden của bot vì tin nhắn này chỉ có bạn thấy thôi :D",ephemeral=True)

	@slash_command(description="Chỉ dùng để test",guild_ids=[guildsid])
	async def test(self,interaction:Interaction,number:str=SlashOption(description="Hãy chọn một số!",choices=["1","2","3","4","5"]),hidden:str=SlashOption(description="Nếu bạn muốn tin nhắn này được ẩn,chọn Có",choices=["có","không"],required=False)):
		if hidden is None:
			hidden = "không"
		list = {"có":True,"không":False}
		hidden = list.get(hidden)
		await interaction.response.send_message(f"Số bạn chọn là : {number}",ephemeral=hidden)

	@slash_command(guild_ids=[guildsid])
	async def love(self,interaction:Interaction,member:nextcord.Member):
		if await self.bot.is_owner(interaction.user):
			await interaction.response.send_autocomplete(["hello","my","friend"])
		else:
			await interaction.response.send_message(f"Bạn yêu {member.name}!")

def setup(bot):
	bot.add_cog(Slash(bot))