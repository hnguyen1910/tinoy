import os
import nextcord
from nextcord.ext import commands
from nextcord import Color,Embed,VerificationLevel,Status,TextChannel,VoiceChannel,ContentFilter


pf = os.getenv("prefix")
weather_api_key = os.getenv("WT_APIKEY")

#? ENUMS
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

class ServerInfo(commands.Cog,description="Các lệnh về thông tin máy chủ"):
	def __init__(self,bot):
		self.bot = bot
		self.ended = {}

	@commands.command(aliases=["infosv","svinfo","infoserver","server"],description="Xem thông tin server")
	async def serverinfo(self,ctx:commands.Context,guildid:int=None):
		use_cache = True
		if guildid is None:
			if ctx.guild != None:
				guild = ctx.guild
			else:
				await ctx.send("Hãy nhập id của server để xem thông tin server")
				return
		if guildid is not None:
			guild = self.bot.get_guild(guildid)
			if guild is None:
				guild = await self.bot.fetch_guild(guildid)
				use_cache = False
		online_count = 0
		voice_count = 0
		text_count = 0
		boost_count = guild.premium_subscription_count
		level_verify = VERIFICATION_LEVELS.get(guild.verification_level)
		level_content = CONTENT_SCAN_LEVELS.get(guild.explicit_content_filter)
		level_mfa = MFA_LEVELS.get(guild.mfa_level)

		if use_cache:
			for member in guild.members:
				if member.status != Status.offline:
					online_count += 1
			for channel in guild.channels:
				if type(channel) == TextChannel:
					text_count += 1
				elif type(channel) == VoiceChannel:
					voice_count += 1
		sve = Embed(title="ℹ️ Thông tin về server",color=Color.random())
		sve.set_author(name=guild.name, icon_url=guild.icon)
		sve.set_thumbnail(url=guild.icon)
		sve.add_field(name="🆔 ID server",value=guild.id,inline=False)
		sve.add_field(name="📅 Được tạo vào:",value=str(nextcord.utils.format_dt(guild.created_at, style="R")),inline=False)
		sve.add_field(name=f"👥 Tổng thành viên ({guild.member_count})",value=f"**{online_count}** Online\n**{boost_count}** nâng cấp (boost)",inline=False)
		sve.add_field(name=f"#️⃣ Tổng số kênh ({len(guild.channels)})",value=f"**{text_count}** kênh chat | **{voice_count}** kênh thoại",inline=False)
		sve.add_field(name=f"🎨 Tổng vai trò ({len(guild.roles)})", value=f"Nếu muốn xem danh sách các vai trò,dùng lệnh **{ctx.prefix}roles**", inline=False)
		sve.add_field(name="👑 Sở hữu bởi:",value=f"{guild.owner.mention}({guild.owner})",inline=False)
		sve.add_field(name="🌍 Những thứ khác:",value=f"Tổng số emoji: **{len(guild.emojis)}**\nCấp độ bảo mật: **{level_verify}**\nCấp độ quét tin nhắn: **{level_content}**\nYêu cầu MFA cho quản lí: **{level_mfa}**")
		sve.set_footer(text=f"Yêu cầu bởi {ctx.author}",icon_url=ctx.author.display_avatar)
		await ctx.send(embed=sve)

	@commands.group(help="Các lệnh về vai trò")
	async def roles(self,ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send_help(ctx.command)

	@roles.command(description="Hiện tất cả vai trò trong server")
	async def all(self,ctx):
		roles = []
		for role in ctx.guild.roles:
			roles.append(role.mention)
		roles.reverse()
		stry = "\n".join(roles)
		rolese = Embed(title=f"Các vai trò của server({len(ctx.guild.roles)} vai trò) (theo thứ tự cao đến thấp) ",description=stry)
		await ctx.send(embed=rolese)

	@roles.command(description="Tìm vai trò trong server")
	async def find(self,ctx,*,keywords):
		_l = list()
		for role in ctx.guild.roles:
			if keywords in role.name:
				_l.append(role.mention)
		_l.reverse()
		stry = "\n".join(_l) if _l is not None else "Không tìm thấy vai trò nào"
		rolese = Embed(title=f"Các vai trò đã tìm thấy  ",description=stry)
		await ctx.send(embed=rolese)
	
def setup(bot):
	bot.add_cog(ServerInfo(bot))