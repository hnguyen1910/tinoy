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
	