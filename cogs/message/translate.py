import datetime
import googletrans
from nextcord import Embed,Color
from nextcord.ext import commands

class Translate(commands.Cog,description="Các lệnh về dịch thuật"):
	def __init__(self,bot):
		self.bot = bot
		
	@commands.group(aliases=['trans','dich'],description="Dịch văn bản sang nhều ngôn ngữ")
	@commands.cooldown(1,5,commands.BucketType.user)
	async def translate(self,ctx,lang,*,text):
		trans = googletrans.Translator(raise_exception=True)
		try:
			k = trans.translate(text,dest=lang)
		except Exception as e:
			return await ctx.send('Bạn đã nhập sai ngôn ngữ! Để xem ngôn ngữ hỗ trợ,dùng lệnh {0.prefix}langlist | {1}'.format(ctx,e))
		transem = Embed(description=k.text,color=Color.blue(),timestamp=datetime.datetime.now(datetime.timezone.utc))
		transem.set_author(name=f'{ctx.author} đã dùng lệnh dịch!',icon_url=ctx.author.avatar)
		oritext = text if len(text) < 20 else text[0:17] + '...'
		transem.set_footer(text=f'Được dịch từ *{oritext}*')
		await ctx.send(embed=transem)
		
	@commands.command(aliases=["nhandien","dt"],description="Nhận diện ngôn ngữ từ văn bản")
	async def detect(self,ctx,*,text):
		detector = googletrans.Translator()
		kq = detector.detect(text)
		lang = googletrans.LANGUAGES.get(kq.lang)
		await ctx.send(f"Đã nhận dạng được ngôn ngữ: {kq.lang}({lang})")

	@commands.command(description="Các ngôn ngữ được *trans* hỗ trợ")
	async def langlist(self,ctx):
		str_of_lang = ""
		for i in range(len(googletrans.LANGUAGES) + 1):
			dict_lang = googletrans.LANGUAGES
			code = list(dict_lang.keys())[i - 1]
			lang = list(dict_lang.values())[i - 1]
			str_of_lang += f"{code}: {lang}\n"
		str_of_lang.replace("zu: zulu","",1)
		em = Embed(title="Các ngôn ngữ hiện đang hỗ trợ",description=str_of_lang)
		await ctx.send(embed=em)
		
def setup(bot):
	bot.add_cog(Translate(bot))