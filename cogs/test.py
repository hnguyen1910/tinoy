import nextcord
from gtts import gTTS
from nextcord.ext import commands,menus
from nextcord import SelectOption
from nextcord.ui import View
from PIL import Image
import cv2
import func
from asyncio import sleep

class Confirm(menus.Menu):
    def __init__(self, msg):
        super().__init__(timeout=30.0, delete_message_after=True)
        self.msg = msg
        self.result = None

    async def send_initial_message(self, ctx, channel):
        return await channel.send(self.msg)

    @menus.button('\N{WHITE HEAVY CHECK MARK}')
    async def do_confirm(self, payload):
        self.result = True
        self.stop()

    @menus.button('\N{CROSS MARK}')
    async def do_deny(self, payload):
        self.result = False
        self.stop()

    async def prompt(self, ctx):
        await self.start(ctx, wait=True)
        return self.result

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
		get = Confirm("Bạn có muốn xoá tin nhắn này không?")
		r = await get.prompt(ctx)
		if r is True:
			get.stop()
		else:
			await ctx.send("Ok")

def setup(bot):
	bot.add_cog(Test(bot))
		
