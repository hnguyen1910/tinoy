import nextcord
from gtts import gTTS
from nextcord.ext import commands,menus
from nextcord import SelectOption
from nextcord.ui import View
from PIL import Image
import cv2
import func
from asyncio import sleep
from youtube_dl import YoutubeDL
import requests
class Confirm(menus.ButtonMenu):
    def __init__(self, msg):
        super().__init__(timeout=15.0, delete_message_after=True)
        self.msg = msg
        self.result = None

    async def send_initial_message(self, ctx, channel):
        return await channel.send(self.msg, view=self)

    @nextcord.ui.button(emoji="\N{WHITE HEAVY CHECK MARK}")
    async def do_confirm(self, button, interaction):
        self.result = True
        self.stop()

    @nextcord.ui.button(emoji="\N{CROSS MARK}")
    async def do_deny(self, button, interaction):
        self.result = False
        self.stop()

    async def prompt(self, ctx):
        await menus.Menu.start(self, ctx, wait=True)
        return self.result


class Source(menus.ListPageSource):
	def __init__(self,data):
		super().__init__(data,per_page=4)

	async def format_page(self,menu,entries):
		return nextcord.Embed(description="\n".join(entries))


class Drop(nextcord.ui.Select):
		def __init__(self):
			options = [SelectOption(label="RÁCCCCC!!!",description="Tin nhắn này rác quáaaaaaaaa,phải bỏ nó vào thùng rác thôiiiiiii"),SelectOption(label="I LOVE THIS WORLD uwu",description="Biến tin nhắn này thành UwU"),SelectOption(label="...",description="Tắt cái menu này...")]
			super().__init__(placeholder="Chọn đi bro",options=options)
		async def callback(self,interaction:nextcord.Interaction):
			await interaction.user.send(f"Bạn đã chọn {self.values[0]}")
	
class DropView(View):
	def __init__(self):
		super().__init__()
		self.add_item(Drop())

import aiohttp
class Test(commands.Cog,command_attrs=dict(hidden=True)):
	def __init__(self,bot):
		self.bot = bot

	@commands.command()
	async def menu(self,ctx):
		view = DropView()
		await ctx.send(f"{ctx.author.mention}",view=view)

	@commands.command()
	async def timenow(self,ctx,style:str ="f"):
		await ctx.send("Các style: t,T,d,D,f,F,R")
		time = nextcord.utils.format_dt(nextcord.utils.utcnow(),style)
		await ctx.send(time)

	@commands.command()
	async def test_menus(self,ctx):
		get = await Confirm("Bạn có muốn xoá tin nhắn này không?").prompt(ctx)
		if get:
			await ctx.send(f"Ok,{get}")
		else:
			await ctx.send(f"Nope,{get}")

	@commands.command()
	async def test_menus2(self,ctx,*,data:str=None):
		if data is not None:
			data = func.str_to_list(data,key=" ")
		if data is None:
			data = ["E","X","A","M","P","L","E"]
		if "-r" in data:
			data.remove("-r")
			d = func.list_to_str_ns(data)
			data = func.str_to_list_char(d)
		menu = menus.ButtonMenuPages(source=Source(data),delete_message_after=True)
		await menu.start(ctx=ctx)

	@commands.command()
	async def test_ipc(self,ctx,ipc,id:int):
		i = await self.bot.ipc_client.request(ipc,id=id)
		await ctx.send(i)

	@commands.command()
	async def play_livestream(self,ctx,url):
		FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 'options': '-vn'}
		YDL_OPTIONS = {'format': 'bestaudio/best', 'noplaylist':'True'}
		voice = nextcord.utils.get(self.bot.voice_clients, guild=ctx.guild)
		if voice is None:
			if ctx.author.voice is not None:
				await ctx.author.voice.channel.connect()
				voice = nextcord.utils.get(self.bot.voice_clients, guild=ctx.guild)
		with YoutubeDL(YDL_OPTIONS) as ydl:
			info = ydl.extract_info(url, download=False)
			I_URL = info['formats'][0]['url']
			source = await nextcord.FFmpegOpusAudio.from_probe(I_URL, **FFMPEG_OPTIONS)
			voice.play(source)


	@commands.command()
	async def request_api(self,ctx,*,link:str):
		headers = {
			"User-Agent": "Tinoy (google.com)"
		}
		body = {"message":link}
		url = "https://anti-fish-beta.bitflow.dev/check"
		async with aiohttp.ClientSession() as session:
			async with session.post(url,data=body,headers=headers) as r:
				if r.status == 404:
					return
				elif r.status in range(200,299):
					txt = await r.text()
					await ctx.send(txt)
				else:
					txt = await r.text()
					await ctx.send(r)
	
			
def setup(bot):
	bot.add_cog(Test(bot))
		
