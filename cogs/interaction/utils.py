import nextcord
import wikipedia
import os
import datetime
from nextcord.ext import commands
from nextcord import slash_command,SlashOption,Interaction,user_command,VerificationLevel,Status,VoiceChannel,TextChannel,Embed,Color,ContentFilter
from dotenv import load_dotenv
from func import ModalTest
import func

load_dotenv()

for_test = ([int(guild_id) for guild_id in os.getenv("test_ids").split(",")] if os.getenv("test_ids",None) else nextcord.utils.MISSING)

VERIFICATION_LEVELS = {
	VerificationLevel.none: "Không có",
	VerificationLevel.low: "Thấp - Phải có email đã được xác nhận",
	VerificationLevel.medium: "Trung bình - Phải đăng kí tài khoản hơn 5 phút",
	VerificationLevel.high: "Cao - Phải trong server này 10 phút",
	VerificationLevel.highest: "Cao nhất - Phải có số điện thoại"
}

MFA_LEVELS = {
	0: "Đã tắt",
	1: "Đã bật"
}

CONTENT_SCAN_LEVELS = {
	ContentFilter.disabled: "Không",
	ContentFilter.no_role: "Quét tin nhắn từ thành viên không có vai trò",
	ContentFilter.all_members: "Quét tin nhắn tất cả thành viên"
}


class SUtils(commands.Cog):
	def __init__(self,bot):
		self.bot = bot


	@slash_command(name="server",description="Hiển thị thông tin về server")
	async def server(self,ctx:Interaction):
		online_count = 0
		voice_count = 0
		text_count = 0
		boost_count = ctx.guild.premium_subscription_count
		level_verify = ctx.guild.verification_level
		level_verify = VERIFICATION_LEVELS.get(ctx.guild.verification_level)
		level_content = CONTENT_SCAN_LEVELS.get(ctx.guild.explicit_content_filter)
		level_mfa = MFA_LEVELS.get(ctx.guild.mfa_level)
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
		sve.set_author(name=ctx.guild.name, icon_url=ctx.guild.icon if ctx.guild.icon is not None else "https://ik.imagekit.io/tcdn/cdn/6CB2B428-94B8-486A-B496-00BEA267E4E3_WmQKiqsY8.png")
		sve.set_thumbnail(url=ctx.guild.icon if ctx.guild.icon is not None else "https://ik.imagekit.io/tcdn/cdn/6CB2B428-94B8-486A-B496-00BEA267E4E3_WmQKiqsY8.png")
		sve.add_field(name="🆔 ID server",value=ctx.guild.id,inline=False)
		sve.add_field(name="📅 Được tạo vào:",value=str(nextcord.utils.format_dt(ctx.guild.created_at, style="R")),inline=False)
		sve.add_field(name=f"👥 Tổng thành viên ({ctx.guild.member_count})",value=f"**{online_count}** Online\n**{boost_count}** nâng cấp (boost)",inline=False)
		sve.add_field(name=f"#️⃣ Tổng số kênh ({len(ctx.guild.channels)})",value=f"**{text_count}** kênh chat | **{voice_count}** kênh thoại",inline=False)
		sve.add_field(name=f"🎨 Tổng vai trò ({len(ctx.guild.roles)})", value=f"Nếu muốn xem danh sách các vai trò,dùng lệnh **/roles all**", inline=False)
		sve.add_field(name="👑 Sở hữu bởi:",value=f"{ctx.guild.owner.mention}({ctx.guild.owner})",inline=False)
		sve.add_field(name="🌍 Những thứ khác:",value=f"Tổng số emoji: **{len(ctx.guild.emojis)}**\nCấp độ bảo mật: **{level_verify}**\nCấp độ quét tin nhắn: **{level_content}**\nYêu cầu MFA cho quản lí: **{level_mfa}**")
		sve.set_footer(text=f"Yêu cầu bởi {ctx.user}",icon_url=ctx.user.display_avatar)
		await ctx.send(embed=sve)

	@slash_command(name="roles")
	async def roles(self,inter):
		pass

	@roles.subcommand(name="all",description="Hiển thị tất cả các role của server ")
	async def role_all(self,ctx:Interaction):
		roles = []
		for role in ctx.guild.roles:
			roles.append(role.mention)
		roles.reverse()
		stry = "\n".join(roles)
		rolese = Embed(title=f"Các vai trò của server({len(ctx.guild.roles)} vai trò) ",description=stry)
		await ctx.send(embed=rolese)

	@roles.subcommand(name="search",description="Tìm kiếm một role nào đó")
	async def role_search(self,inter:Interaction,search:str=SlashOption(name="search",description="Nhập từ khoá bạn đang tìm",required=True)):
		_list = []
		for role in inter.guild.roles:
			if search.lower() in str(role.name).lower():
				_list.append(role.mention)
		if _list is not None:
			_list.reverse()
			em = Embed(title=f"Các role đã tìm được từ {search}",description="\n".join(_list))
			await inter.send(embed=em)
		else:
			await inter.send(f"Tôi không tìm được gì từ {search} cả!")
		
	

	@slash_command()
	async def membercount(self,inter):
		em = Embed(title="Số người trong máy chủ",description=inter.guild.member_count,timestamp=datetime.datetime.utcnow())
		await inter.send(embed=em)

	@slash_command()
	async def inviteinfo(self,ctx,code_or_link):
		try:
			invite = await self.bot.fetch_invite(code_or_link)
		except nextcord.NotFound:
			await ctx.send("Link hoặc code không hợp lệ!")
			return
		guild = invite.guild
		channel = invite.channel
		inviter = invite.inviter
		canuse = invite.expires_at
		if canuse is None:
			canuse = "Không bao giờ"
		else:
			canuse = nextcord.utils.format_dt(canuse,style="R")
		id = invite.id
		memcount = invite.approximate_member_count
		memcount2 = invite.approximate_presence_count
		em = Embed()
		em.set_author(name=guild.name,icon_url=guild.icon.url)
		em.set_footer(text=f"ID: {id}")
		em.add_field(name="Người tạo lời mời",value=inviter,inline=False)
		em.add_field(name="Kênh được mời tới",value=f"#{channel.name}",inline=False)
		em.add_field(name="Thành viên trong server",value=f"{memcount2}/{memcount}",inline=False)
		em.add_field(name="Hết hạn vào lúc",value=f"{canuse}",inline=False)
		await ctx.send(embed=em)
		
	@slash_command(name="wikipedia",guild_ids=for_test)
	async def _wikipedia(self,ctx):
		pass

	@_wikipedia.subcommand(name="random",description="Chọn ngẫu nhiên một bài viết wiki")
	async def _random(self,ctx,language):
		async with ctx.channel.typing():
			title = wikipedia.random()
			content = wikipedia.summary(title,chars=4070)
			page = wikipedia.page(title)
			linktitle = title.replace(" ","_")
			link = f"https://wikipedia.org/wiki/{linktitle}"
			em = Embed(title=title,description=content + f"\n\nXem tiếp: {link}",timestamp=datetime.datetime.utcnow())
			if page.images is not None:
				em.set_image(url=page.images[func.randomer(0,len(page.images)-1)])
			em.set_author(name=ctx.author,icon_url=ctx.author.avatar.url)
			await ctx.send(embed=em)
def setup(bot):
	bot.add_cog(SUtils(bot))