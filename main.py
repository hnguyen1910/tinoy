import os
import json
import logging
import utils
import random
import asyncio
import nextcord
import contextlib
import nextcord as discord
nextcord = discord
import datetime
import youtube_dl
from nextcord.ext import commands
from nextcord.ext.commands import has_permissions, has_role, command, MissingPermissions, MissingRole, MissingRequiredArgument
from coolerconsole import Console as cons
from googlesearch import search
from PIL import Image, ImageFont, ImageDraw
from nextcord import Member, Color
from nextcord import Embed, File
from typing import Optional
from random import choice
from nextcord import Member
from nextcord.ext.commands import has_permissions, MissingPermissions
from asyncio import TimeoutError, sleep
from nextcord.ext import commands
from nextcord import File,Interaction
from nextcord.ui import Button, View, Select
from random import randint
from asyncio import sleep
import randomstuff
from nextcord import ButtonStyle as buttontype


cons.xoa()
pf = os.environ['prefix']
Token = os.environ['Token']
apikey = str(os.environ["apikey"])

intent = nextcord.Intents.default()
intent.members = True


def get_prefix(bot, message):
    if not message.guild:
        return commands.when_mentioned_or(pf)(bot, message)
    with open('userdata/prefix.json', 'r') as f:
        prefix = json.load(f)
    if str(message.guild.id) not in prefix:
        return commands.when_mentioned_or(pf)(bot, message)
    server_prefix = prefix[str(message.guild.id)]
    return commands.when_mentioned_or(server_prefix, pf)(bot, message)


activity = discord.Activity(type=nextcord.ActivityType.watching,
                            name=f"{pf}help | Online!")

bot = commands.Bot(command_prefix=get_prefix,
                   activity=activity,
                   status=discord.Status.idle,
                   intents=intent)

class HelpEmbed(discord.Embed): # Our embed with some preset attributes to avoid setting it multiple times
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.timestamp = datetime.datetime.utcnow()
        text = "Use help [command] or help [category] for more information | <> là bắt buộc"" | [] là tuỳ chọn"
        self.set_footer(text=text)
        self.color = discord.Color.blurple()


class MyHelp(commands.HelpCommand):
    def __init__(self):
        super().__init__( # create our class with some aliases and cooldown
            command_attrs={
                "help": "The help command for the bot",
                "cooldown":None,
                "aliases": ['commands']
            }
        )
    
    async def send(self, **kwargs):
        await self.get_destination().send(**kwargs)

    async def send_bot_help(self, mapping):
        ctx = self.context
        embed = HelpEmbed(title=f"{ctx.me.display_name} Help")
        embed.set_thumbnail(url=ctx.me.avatar)
        usable = 0 

        for cog, commands in mapping.items(): #iterating through our mapping of cog: commands
            if filtered_commands := await self.filter_commands(commands): 
                # if no commands are usable in this category, we don't want to display it
                amount_commands = len(filtered_commands)
                usable += amount_commands
                if cog: # getting attributes dependent on if a cog exists or not
                    name = cog.qualified_name
                    description = cog.description or "No description"
                else:
                    name = "No Category"
                    description = "Commands with no category"

                embed.add_field(name=f"{name} Category [{amount_commands}]", value=description)

        embed.description = f"{len(bot.commands)} commands | {usable} usable" 

        await self.send(embed=embed)

    async def send_command_help(self, command):
        signature = self.get_command_signature(command) # get_command_signature gets the signature of a command in <required> [optional]
        embed = HelpEmbed(title=signature, description=command.help or "No help found...")

        if cog := command.cog:
            embed.add_field(name="Category", value=cog.qualified_name)

        can_run = "No"
        # command.can_run to test if the cog is usable
        with contextlib.suppress(commands.CommandError):
            if await command.can_run(self.context):
                can_run = "Yes"
            
        embed.add_field(name="Usable", value=can_run)

        if command._buckets and (cooldown := command._buckets._cooldown): 
            embed.add_field(
                name="Cooldown",
                value=f"{cooldown.rate} per {cooldown.per:.0f} seconds",
            )

        await self.send(embed=embed)

    async def send_help_embed(self, title, description, commands):
        embed = HelpEmbed(title=title, description=description or "No help found...")

        if filtered_commands := await self.filter_commands(commands):
            for command in filtered_commands:
                embed.add_field(name=self.get_command_signature(command), value=command.help or "No help found...")
           
        await self.send(embed=embed)

    async def send_group_help(self, group):
        title = self.get_command_signature(group)
        await self.send_help_embed(title, group.help, group.commands)

    async def send_cog_help(self, cog):
        title = cog.qualified_name or "No"
        await self.send_help_embed(f'{title} Category', cog.description, cog.get_commands())
        

bot.help_command = MyHelp()




def not_everyone(ctx):
    return not any(m in ctx.message.content for m in ["@here", "@everyone"])

def in_math(ctx):
	return any(m in ctx.message.content for m in ["+","-","x",":"])

cashdata = {}


@bot.event
async def on_ready():
    print('Bot đang đăng nhập vào {0.user}'.format(bot))
    global cashdata
    try:
        with open('userdata/cash.json') as f:
            cashdata = json.load(f)
    except FileNotFoundError:
        print('Không tìm thấy file cash.json')
        cashdata = {}
    print('===========================')


logger = logging.getLogger('discord')
logger.setLevel(logging.DEBUG)
handler = logging.FileHandler(filename='discord.log',
                              encoding='utf-8',
                              mode='w')
handler.setFormatter(
    logging.Formatter('%(asctime)s:%(levelname)s:%(name)s: %(message)s'))
logger.addHandler(handler)


#SELF BOT INFO COMMAND!!!!
@bot.command(name='invite', aliases=['iv'])
async def invite(ctx):
    invembed = Embed(
        description=
        'Link invite của bạn [đây](https://discord.com/oauth2/authorize?client_id=906191476113961071&permissions=8&scope=bot%20applications.commands)',
        color=Color.random())
    invembed.add_field(
        name='Đây là em trai của tui',
        value=
        '[Link](https://discord.com/api/oauth2/authorize?client_id=921997808175824966&permissions=8&scope=bot)',
        inline=False)
    await ctx.send(embed=invembed)


@bot.command()
async def infobot(ctx):
    inbot =Embed(title='Một số thông tin về bot',
                          color=discord.Color.red())
    inbot.add_field(name='Tên của bot',
                    value='{0.user}'.format(bot),
                    inline=False)
    inbot.add_field(name='Được tạo ra vào ngày?',
                    value='20/11/2021',
                    inline=False)
    inbot.add_field(name='Bởi?', value='<@834446726445269090>', inline=False)
    await ctx.send(embed=inbot)


#MODERATOR COMMAND!!



#INFO COMMAND!!
@bot.command(aliases=['av', 'ava'])
async def avatar(ctx, member:Member = None):
    if member == None:
        member = ctx.author

    memberAvatar = member.avatar

    avaembed = Embed(title=str('Avatar của ' + member.name))
    avaembed.set_image(url=memberAvatar)
    await ctx.send(embed=avaembed)


@bot.command(aliases=['svinfo', 'infoserver', 'infosv', 'server'])
async def serverinfo(ctx):
    svembed = Embed(title='Thông tin về server',
                            color=Color.random())
    svembed.add_field(name='Tên của server',
                      value=ctx.message.guild.name,
                      inline=False)
    svembed.add_field(name='Tổng số vai trò',
                      value=len(ctx.message.guild.roles),
                      inline=False)
    svembed.add_field(name='Số thành viên hiện tại',
                      value=ctx.message.guild.member_count,
                      inline=False)
    svembed.add_field(name='Tổng số kênh',
                      value=len(ctx.message.guild.channels),
                      inline=False)
    svembed.add_field(name='Owner',
                      value=(ctx.message.guild.owner),
                      inline=False)
    svembed.add_field(name='Tổng số emoji',
                      value=len(ctx.message.guild.emojis),
                      inline=False)
    svembed.add_field(name='Yêu cầu bởi',
                      value=str(ctx.message.author.mention),
                      inline=False)
    await ctx.send(embed=svembed)


#MATH COMMAND!!!
@bot.command(aliases=['plus', 'c'])
async def cong(ctx, num1: int, num2: int):
    await ctx.send('Kết quả là: ' + str(num1 + num2))


@bot.command(aliases=['minus', 't'])
async def tru(ctx, num1: int, num2: int):
    await ctx.send('Kết quả là: ' + str(num1 - num2))


@bot.command(aliases=['multiply', 'n'])
async def nhan(ctx, num1: int, num2: int):
    await ctx.send('Kết quả là: ' + str(num1 * num2))


@bot.command(aliases=['divide', 'ch'])
async def chia(ctx, num1: int, num2: int):
    await ctx.send('Kết quả là: ' + str(num1 / num2))

@bot.command()
@commands.check(in_math)
async def math(ctx,num1,math,num2):
	try:
		num1 = int(num1)
		num2 = int(num2)
	except:
		await ctx.send("Bạn đã nhập một số không hợp lệ,vui lòng thử lại")
		return
	if math == "+" :
		kq = str(num1+num2)
		await ctx.send("Kết quả là: "+kq)
	elif math == "-":
		kq = str(num1 - num2)
		await ctx.send("Kết quả là: "+kq)
	elif math == "x":
		kq = str(num1 * num2)
		await ctx.send("Kết quả là: "+kq)
	elif math == ":":
		kq = str(num1 / num2)
		await ctx.send("Kết quả là: "+kq)

@math.error
async def math_error(ctx,error):
	if isinstance(error,commands.errors.CheckFailure):
		await ctx.send("Bạn đã nhập sai cú pháp hoặc phép tính!\nCú pháp: t!math <num1> <dấu> <num2> (Các dấu là : [+,-,x,:])")
	else:
		raise error

#EMOTES COMMAND!!!
@bot.command(aliases=['buon'])
async def sad(ctx):
    await ctx.message.delete()
    await ctx.send('Buồn quá 😭')


@bot.command(aliases=['laugh'])
async def cuoi(ctx):
    await ctx.message.delete()
    await ctx.send('Mé nó mắc cười 🤣🤣🤣🤣🤣🤣')


#FUN COMMAND!!!
@bot.command(aliases=['random', 'rd'])
async def randomn(ctx, num1: int):
    await ctx.send('**Yay yay yay,số may mắn của bạn là** ' +
                   str(random.randint(0, num1 + 1)))


@bot.command(aliases=['howgay', 'gay', 'gr', 'bd', 'bede'])
async def gayrate(ctx, member: Member = None):
    if member == None:
        member = ctx.author
    gayrate = random.randint(0, 101)
    gayem = discord.Embed(
        title="Cỗ máy đo độ bê đê",
        description=f"🏳️‍🌈Chỉ số gay của {member.name} là {gayrate}% 🏳️‍🌈")
    await ctx.send(embed=gayem)


#OTHER COMMAND!!
@bot.command(aliases=['cbm', 'secret'])
async def codebimat(ctx, code: str):
    if code == '2k10':
        await ctx.reply(
            '** Chúc mừng!!!Bạn đã khám phá ra lệnh bí mật của tôi,xin mời bạn chụp màn hình và gửi cho chủ bot 🤖**'
        )
    else:
        await ctx.reply('Nghịch bậy cái gì thế!!!😡')


#HELP COMMANDS!!!


@bot.command(aliases=['speak', 's'])
async def say(ctx, *, text):
    if ctx.message.author.id == 834446726445269090:
        message = ctx.message
        await message.delete()

        await ctx.send(f"{text}")
    else:
        await ctx.reply(
            'Chỉ có thằng Tins mới sài lệnh này được thôi,nghịch làm gì 🤣')


@bot.command(aliases=['delete', 'dm'])
@has_permissions(kick_members=True)
async def purge(ctx, amount):
    if amount == 'all':
        await ctx.channel.purge()
        await ctx.send('Đã xoá tất cả tin nhắn', delete_after=5)

    else:
        await ctx.channel.purge(limit=int(amount) + 1)
        await ctx.send(f"Đã xoá {amount} tin nhắn", delete_after=5)


@purge.error
async def purge_error(ctx, error):
    if isinstance(error, MissingPermissions):
        await ctx.send('Nói đơn giản là bạn thiếu quyền đấy :D')
    else:
        raise error


#MAIN COMMAND!!!
import requests

r = requests.head(url="https://discord.com/api/v1")
try:
    cons.canhbao(
        f"Rồi xong! Bị rate limit rồi,thử lại sau{int(r.headers['Retry-After']) / 60} phút nhá"
    )
except:
    print("Còn hên,chưa bị rate limit :D")


@bot.command(aliases=['covidg', 'coronaglobal', 'cg'])
async def covidglobal(ctx):
    async with randomstuff.AsyncClient(
            api_key=os.environ['api-key']) as client:
        response = await client.get_covid_data()
    covidgem = Embed(title='Dữ liệu covid thế giới',
                     description='Global covid data')
    covidgem.add_field(name='Tổng ca nhiễm',
                       value=response.total_cases,
                       inline=False)
    covidgem.add_field(name='Số ca khỏi bệnh',
                       value=response.total_recovered,
                       inline=False)
    covidgem.add_field(name='Tổng ca tử vong',
                       value=response.total_deaths,
                       inline=False)
    covidgem.add_field(name='Tổng ca đang chữa',
                       value=response.active_cases,
                       inline=False)
    await ctx.send(embed=covidgem)


@bot.command()
@has_role('Những người thích phá hoại')
async def nuke(ctx, sort: int):
    if sort == 1:
        message = await ctx.send('Vui lòng nhập password')

        def check(m):
            return m.content == '2k10' and m.channel == ctx.channel

        await bot.wait_for('message', check=check)
        await ctx.channel.purge(limit=1)
        await message.edit(content='Đã nhận lệnh(0%)')
        await sleep(2)
        await message.edit(content='Đang kết nối mạng(5%)')
        await sleep(2)
        await message.edit(content='Đang lấy code(10%)')
        await sleep(2)
        await message.edit(content='Đang dùng code 1st(10,1%)')
        await sleep(2)
        await message.edit(
            content='Đang xâm nhập vào hệ thống chính của discord (20%)')
        await sleep(2)
        await message.edit(content='Đang lấy password của owner (30%)')
        await sleep(2)
        await message.edit(content='Đang đăng nhập vào tài khoản owner (40%)')
        await sleep(2)
        await message.edit(content='Đang chuyển quyền owner cho bot (50%)')
        await sleep(2)
        await message.edit(content='Đã chuyển quyền thành công (60%)')
        await sleep(2)
        await message.edit(content='Đang chuẩn bị nuke (70%)')
        await sleep(2)
        await message.edit(content='Đang chờ số phần trăm lên 99,9% (80%)')
        await sleep(2)
        await message.edit(content='Vẫn đang chờ... (90%)')
        await sleep(2)
        await message.edit(content='Đang nuke!!!(99,9%)')
        await sleep(2)
        await message.edit(
            content=
            'Bạn có chắc muốn nuke kênh này ko? \n (y/n) \n Thời gian chờ: 15 giây'
        )
        try:

            def check2(m):
                return m.content == 'y' and m.channel == ctx.channel

            await bot.wait_for('message', check=check2)
            await sleep(2)
            await message.edit(content='Đã hiểu rõ lệnh,đang nuke loại 1')
            await ctx.channel.purge()
        except asyncio.TimeoutError:
            await ctx.send('Bạn đã chọn n , đã huỷ lệnh nuke')

    elif sort == 2:
        message = await ctx.send('Đã tiếp nhận lệnh nuke,đang bắt đầu...')
        await sleep(2)
        await message.edit(content='Đang kết nối mạng.')
        await sleep(2)
        await message.edit(content='Đang kết nối mạng..')
        await sleep(2)
        await message.edit(content='Đang kết nối mạng...')
        await sleep(2)
        await message.edit(content='Đang kết nối mạng.')
        await sleep(2)
        await message.edit(content='Đang kết nối mạng..')
        await sleep(2)
        await message.edit(content='Đang kết nối mạng...')
        await sleep(2)
        await message.edit(
            content='Kết nối thất bại,chi tiết lỗi: \n No password input :/?')
        await sleep(2)
        await message.edit(
            content=
            'Đang xử lý lỗi,giải pháp: \n Kết nối wifi chùa... \n Đang tìm wifi chùa.'
        )
        await sleep(2)
        await message.edit(content='Đang tìm wifi chùa..')
        await sleep(2)
        await message.edit(content='Đang tìm wifi chùa...')
        await sleep(2)
        await message.edit(content='Đang tìm wifi chùa.')
        await sleep(2)
        await message.edit(
            content=
            'Không có wifi chùa nào gần đây \n Đã tìm thấy giải pháp khác,đang kích hoạt...'
        )
        await sleep(2)
        await message.edit(
            content=
            'Vui lòng nhập mật mã cho mạng "my name" \n Thời gian chờ: 15 giây'
        )
        try:

            def check12(m):
                return m.content == 'Tinoy' and m.channel == ctx.channel

            await bot.wait_for('message', check=check12, timeout=15)
            await ctx.channel.purge(limit=1)
            await sleep(2)
            await message.edit(
                content='Đã kết nối mạng thàng công,đang tiến hành nuke (10%)')
            await sleep(2)
            await message.edit(
                content=
                'Đàn chạy code...tin nhắn nhận được: \n .... .. / .. / .- -- / .... .- -.-. -.- . .-. --..-- .- .... .. .... .. / .- -. -.. / .. / .-- .. .-.. .-.. / .... .- -.-. -.- / - .... .. ... / -.-. .... .- -. -. . .-..'
            )
            await sleep(5)
            await message.edit(
                content='- .. . -. / .... .- -. .... / -. ..- -.- . (100%)')
            await sleep(5)
            channel_moi = await ctx.channel.clone(name=ctx.channel.name,
                                                  reason='Đã bị nuke loại 2')
            await ctx.channel.delete()
            await channel_moi.send('Channel đã bị nuke!!! \n Bởi ' +
                                   ctx.author.mention)
        except asyncio.TimeoutError:
            await ctx.send('Bạn đã nhập sai mật mã,vui lòng kiểm tra lại')
    elif sort == 3:
        await ctx.send('10 giây tưởng niệm \n Bắt đầu!')
        await sleep(10)
        new_channel = await ctx.channel.clone(name=ctx.channel.name)
        await new_channel.send('Chào mấy cậu,tớ nhắn đầu tiên nhé')
        await ctx.channel.delete()


@nuke.error
async def nuke_error(ctx, error):
    if isinstance(error, MissingRequiredArgument):
        await ctx.send('Chọn 1 hay 2 vậy,chọn mau :D')
    if isinstance(error, MissingRole):
        await ctx.send(
            'Bạn phải có role "Những người thích phá hoại" để dùng lệnh này')


rate = 5


@bot.command()
@has_role('Spam guys')
@commands.check(not_everyone)
@commands.cooldown(rate, 3600 * 24, type=commands.BucketType.user)
async def spam(ctx, amount: int, *, message):
    gioihan = 10
    if ctx.author.id == 834446726445269090:
        for i in range(amount):
            await ctx.send(message)
    elif amount > gioihan:
        await ctx.send(
            'Số bạn vừa nhập lớn hơn giới hạn chủ bot cho phép \n GIỚI HẠN SPAM : '
            + gioihan)
    else:
        await ctx.send('Ê dùng lệnh này làm j,cút ra :/')

        def checkspam(m):
            return m.content == 'Tôi hứa sẽ dùng lệnh này vào việc tốt' and m.channel == ctx.channel

        await bot.wait_for('message', check=checkspam)
        await ctx.message.delete()
        gioihan = 10
        for i in range(amount):
            await ctx.send(message)


@spam.error
async def spam_error(ctx, error):
    if isinstance(error, MissingRole):
        await ctx.send('Bạn đang thiếu role "Spam guys"')
    elif isinstance(error, commands.errors.CheckFailure):
        await ctx.send('Trong tin nhắn của bạn có everyone hoặc here >:(')
    elif isinstance(error, commands.CommandOnCooldown):
        await ctx.send('Một ngày được dùng' + rate + 'lần thôi .-.')
    elif isinstance(error, commands.errors.BadArgument):
        await ctx.send("Cú pháp: {}spam <số lượng> <nội dung>".format(pf))


@bot.command()
async def servername(ctx):
    await ctx.send(f"{ctx.message.guild.name}")


@bot.command()
async def edit(ctx, msgID: int, *, msg):
    user_msg = ctx.message
    message = await ctx.fetch_message(msgID)
    await message.edit(content=msg)
    await user_msg.delete()


@bot.command(aliases=['pbeta'])
async def purge_beta(ctx, limit, member: discord.Member = None):
    await ctx.message.delete()
    msg = []
    try:
        limit = int(limit)
    except:
        return await ctx.send("Hãy nhập một số tự nhiên >0")
    if not member:
        await ctx.channel.purge(limit=limit)
        return await ctx.send(f"Đã xoá {limit} tin nhắn", delete_after=3)
    async for m in ctx.channel.history():
        if len(msg) == limit:
            break
        if m.author == member:
            msg.append(m)
    await ctx.channel.delete_messages(msg)
    await ctx.send(f"Đã xoá {limit} tin nhắn của {member.mention}",
                   delete_after=3)


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.errors.CommandNotFound):
        await ctx.send(
            'Không tìm thấy lệnh :/ Bạn có chắc đã nhập đúng lệnh chưa?')
    elif isinstance(error, commands.errors.CommandOnCooldown):
        await ctx.message.add_reaction("⏰")
        message = await ctx.send(
            'Vui lòng chờ {:.2f} giây để dùng lệnh này'.format(
                error.retry_after))
        await sleep(int(error.retry_after))
        await ctx.message.clear_reaction("⏰")
        await message.delete()
    else:
        print(error)
        raise error


@bot.command(aliases=['rep'])
async def reply(ctx, *, text):
    reference = ctx.message.reference
    if reference is None:
        return await ctx.reply("Bạn chưa trả lời tin nhắn nào cả!")
    await reference.resolved.reply(text)
    await ctx.message.delete()


@bot.event
async def on_message(message):
    if bot.user.mentioned_in(message):
        await message.channel.send(
            "Bấm " + pf +
            "help đi ping t làm j.||T đang bận xây lâu đài tình ái||")
    await bot.process_commands(message)


@bot.command(name='start', aliases=['ga'])
async def start(ctx, time, sowin, *, prize):
    counter = []
    seconds = 0
    sowin = int(sowin.replace("w", " "))
    if time.lower().endswith("d"):
        seconds += int(time[:-1]) * 60 * 60 * 24
        counter = f"{seconds // 60 // 60 // 24} ngày"
    elif time.lower().endswith("h"):
        seconds += int(time[:-1]) * 60 * 60
        counter = f"{seconds // 60 // 60} giờ"
    elif time.lower().endswith("m"):
        seconds += int(time[:-1]) * 60
        counter = f"{seconds // 60} phút"
    elif time.lower().endswith("s"):
        seconds += int(time[:-1])
        counter = f"{seconds} giây"
    else:
        await ctx.send('Bạn đã nhập thời gian không hợp lệ!')
    await ctx.message.delete()
    giveawayembed = discord.Embed(title="{}".format(prize),
                                  colour=discord.Color.green())
    giveawayembed.add_field(name="Tổ chức bởi:",
                            value=f"{ctx.author.mention}",
                            inline=False)
    giveawayembed.set_footer(text="Kết thúc vào {}".format(counter))
    giveawayembed.set_author(name='Một giveaway mới đã được tạo!')
    if seconds < 5:
        await ctx.send(
            "Thời gian giveaway tối thiểu là trên 5s,nếu dưới 5s sao tui pick ga đc >:("
        )
    elif seconds > 2592000:
        await ctx.send("Thời gian giveaway tối đa là 30d")

    msg = await ctx.send(embed=giveawayembed)
    await msg.add_reaction("🎉")
    await asyncio.sleep(seconds)
    msg = await msg.channel.fetch_message(msg.id)
    url = msg.jump_url
    winner = None
    for reaction in msg.reactions:
        if reaction.emoji == "🎉":
            users = await reaction.users().flatten()
            users.remove(bot.user)
            for _ in range(sowin):
                winner = random.choice(users)
                users.remove(winner)
                mention = []
                mention.append(winner.mention)
            try:
                if mention is not None:
                    winner_string = " ,".join(mention)
                    endembed = discord.Embed(
                        title="{}".format(prize),
                        color=Color.gold(),
                        timestamp=datetime.datetime.utcnow())
                    endembed.add_field(
                        name=f"Người thắng cuộc: {winner_string} ",
                        value="- - - - - - - - - -",
                        inline=False)
                    endembed.set_author(name='Giveaway đã kết thúc')
                    endembed.set_footer(
                        text="Đã kết thúc vào {} trước".format(counter))
                    await msg.edit(embed=endembed)
                    jumpembed = Embed(description=f"[Link giveaway]({url})")
                    await ctx.send("Chúc mừng {} đã thắng {}".format(
                        winner_string, prize),
                                   embed=jumpembed)

            except Exception as e:
                await ctx.send(e)
            except:
                nowinembed = Embed(title='Giveaway đã kết thúc',
                                   description='Không có ai thắng cả',
                                   timestamp=datetime.datetime.utcnow())
                nowinembed.set_footer(
                    text=f"Giveaway đã kết thúc vào {counter} trước")
                await msg.edit(embed=nowinembed)


@start.error
async def ga_error(ctx, error):
    if isinstance(error, MissingRequiredArgument):
        await ctx.send('Hình như bạn đã ghi thiếu gì đó :/')
    elif isinstance(error, commands.errors.BadArgument):
        await ctx.send(
            'Có vẻ như bạn đã ghi sai gì đó,hãy nhớ là: \n **Cú pháp:** ' +
            pf +
            'ga <thoigian> <songuoithang><phanthuong> \n **Lưu ý:** <thoigian> phải là một số + [s,m,h,d],chữ khác và những kí tự khác sẽ dẫn đến lỗi này \n Mong bạn sài bot vui vẻ'
        )
    else:
        raise error


@bot.command()
async def test(ctx):
    contents = [
        "This is page 1!", "This is page 2!", "This is page 3!",
        "This is page 4!"
    ]
    pages = 4
    cur_page = 1
    message = await ctx.send(
        f"Trang {cur_page}/{pages}:\n{contents[cur_page-1]}")

    await message.add_reaction("◀️")
    await message.add_reaction("⏹")
    await message.add_reaction("▶️")

    def check(reaction, user):
        return user == ctx.author and str(reaction.emoji) in ["◀️", "⏹", "▶️"]

    while True:
        try:
            reaction, user = await bot.wait_for("reaction_add",
                                                timeout=60,
                                                check=check)

            if str(reaction.emoji) == "▶️" and cur_page != pages:
                cur_page += 1
                await message.edit(
                    content=f"Trang {cur_page}/{pages}:\n{contents[cur_page-1]}"
                )
                await message.remove_reaction(reaction, user)

            elif str(reaction.emoji) == "◀️" and cur_page > 1:
                cur_page -= 1
                await message.edit(
                    content=f"Trang {cur_page}/{pages}:\n{contents[cur_page-1]}"
                )
                await message.remove_reaction(reaction, user)
            elif str(reaction.emoji) == "⏹":
                await message.clear_reaction("◀️")
                await message.clear_reaction("⏹")
                await message.clear_reaction("▶️")
                break
            else:
                await message.remove_reaction(reaction, user)
        except asyncio.TimeoutError:
            await message.clear_reaction("◀️")
            await message.clear_reaction("⏹")
            await message.clear_reaction("▶️")
            break


import urllib.request


@bot.event
async def on_member_join(member):
    with open('userdata/welcome.json', 'r', encoding='utf-8') as f:
        guilds_dict = json.load(f)
        channel_id = guilds_dict[str(member.guild.id)]
        channel = bot.get_channel(int(channel_id))
        welem = Embed(
            title=
            f'Chào mừng bạn {member.mention} đến với server {channel.guild.name}'
        )
        welem.set_author(name=member, icon_url=member.avatar)
        welem.set_footer(text="Bạn là thành viên thứ {} của server đó uwu!".
                         format(channel.guild.member_count))
        welem.set_image(
            url=
            'https://st2.depositphotos.com/1001941/11443/v/950/depositphotos_114437356-stock-illustration-colorful-hand-drawn-doodle-welcome.jpg'
        )
        await channel.send(embed=welem)
    with open("userdata/logchannel.json", "r") as a:
        logid = json.load(a)
    logchannel = bot.get_channel(int(logid[str(member.guild.id)]))
    logem = Embed()
    logem.set_author(name="Một thành viên mới đã vào server!")
    logem.add_field(name="Tên:",
                    value=f"{member.mention} ({member})",
                    inline=False)
    await logchannel.send(embed=logem)


@bot.command(name='set_wel', aliases=['setwelchannel', 'wel'])
async def set_welcome_channel(ctx, channel: discord.TextChannel):
    with open('userdata/welcome.json', 'r', encoding='utf-8') as f:
        guilds_dict = json.load(f)

    guilds_dict[str(ctx.guild.id)] = str(channel.id)
    with open('userdata/welcome.json', 'w') as f:
        json.dump(guilds_dict, f, indent=4, ensure_ascii=False)

    await ctx.send(
        f'Đã set kênh welcome thành {channel.mention} cho server {ctx.message.guild.name}'
    )


@bot.command()
async def ship(ctx,
               member: discord.Member = None,
               member2: discord.Member = None):
    if member == None:
        await ctx.send('Vui lòng tag một hoặc hai người để ship!')
    elif member2 == None:
        member2 = ctx.author
    else:
        phantram = random.randint(0, 101)
        lem = Embed(title='Liệu hai bạn có hợp nhau?')
        lem.add_field(name='{} 💕{}'.format(member.name, member2.name),
                      value='Đang phân tích dữ liệu...',
                      inline=False)
        message = await ctx.send(embed=lem)
        loveem = Embed(title='Liệu hai bạn có hợp nhau không?',
                       color=Color.from_rgb(252, 3, 169))
        loveem.add_field(name='{} 💕 {}'.format(member.name, member2.name),
                         value='- - - - - - - - - -',
                         inline=False)
        loveem.set_footer(text=f'Đã đo vào lúc {datetime.datetime.utcnow()}')
        if int(phantram) == 0:
            loveem.add_field(name='🖤🖤🖤🖤🖤',
                             value='Tệ hại!Chỉ số của hai bạn là 0%',
                             inline=False)
        elif int(phantram) <= 20:
            loveem.add_field(
                name='❤️🖤🖤🖤🖤',
                value=
                'Có vẻ như hai bạn không hợp nhau lắm,chỉ số của hai bạn là {}%'
                .format(phantram),
                inline=False)
        elif int(phantram) <= 40:
            loveem.add_field(
                name='❤️❤️🖤🖤🖤',
                value='Hai bạn chỉ nên làm bạn thôi :(,chỉ số của hai bạn là {}%'
                .format(phantram),
                inline=False)
        elif int(phantram) <= 60:
            loveem.add_field(
                name='❤️❤️❤️🖤🖤',
                value=
                'Ba trái tim!Hai bạn thật sự khá hợp nhau á,chỉ số của hai bạn là {}%'
                .format(phantram),
                inline=False)
        elif int(phantram) <= 80:
            loveem.add_field(
                name='❤️❤️❤️❤️🖤',
                value=
                'Độ hợp nhau của hai bạn quá cao,đã gần chạm đến tuyệt đối! Ăn mừng đi, chỉ số của hai bạn là {}%'
                .format(phantram),
                inline=False)
        elif int(phantram) <= 100:
            loveem.add_field(
                name='❤️❤️❤️❤️❤️',
                value=
                'UwU,hai bạn quá hợp nhau rồi,cưới luôn chờ chi nữa.Chỉ số của hai bạn là {}%'
                .format(phantram),
                inline=False)
        elif int(phantram) == 101:
            loveem.add_field(
                name='❤️‍🔥❤️‍🔥❤️‍🔥❤️‍🔥❤️‍🔥',
                value=
                'ÓwÓ.Unbelivible,hai bạn đã chạm ngưỡng max của tình yêu!!!!.Chỉ số của hai bạn là 101%',
                inline=False)
        await sleep(5)
        await message.edit(embed=loveem)


#===========MONEY================
@bot.command(aliases=['money', 'cash', 'balance', 'tien'])
async def bal(ctx, mem: discord.Member = None):
    id = str(ctx.author.id)
    if id not in cashdata:
        await ctx.send(
            'Bạn chưa mở tài khoản!Hãy dùng lệnh {}motaikhoan để mở tài khoản!'
            .format(pf))
    elif mem == None:
        id = str(ctx.author.id)
        await ctx.send(
            '💵 || Bạn đang có **{} Ticoin** trong tài khoản '.format(
                cashdata[id]))

    else:
        id = str(mem.id)
        await ctx.send(
            '💵 || **{}** đang có **{} Ticoin** trong tài khoản '.format(
                mem.name, cashdata[id]))


@bot.command()
async def motaikhoan(ctx):
    id = str(ctx.author.id)
    if id not in cashdata:
        cashdata[id] = 0
        message = await ctx.send('Đang mở tài khoản...')
        await sleep(5)
        await message.edit(content='Bạn đã mở tài khoản thành công!')
        savecash()
    else:
        message1 = await ctx.send('Đang mở tài khoản...')
        await sleep(5)
        await message1.edit(content='Khoan đã,bạn đã có tài khoản rồi mà :/')


@bot.command(aliases=['chuyentien', 'give'])
async def transfer(ctx, other: discord.Member, amounts: int):
    this = str(ctx.author.id)
    that = str(other.id)
    if this not in cashdata:
        await ctx.send(
            'Bạn chưa mở tài khoản!Vui lòng mở bằng lệnh {}motaikhoan'.format(
                pf))
    elif that not in cashdata:
        await ctx.send('Người bạn chuyển vẫn chưa mở tài khoản :/')
    elif cashdata[this] < amounts:
        await ctx.send('Bạn không có đủ Ticoin để chuyển!')
    else:
        cashdata[this] -= amounts
        cashdata[that] += amounts
        await ctx.send(
            '💳 || Đã chuyển thành công **{} Ticoin** cho **{}**'.format(
                amounts, other.name))
        savecash()


def savecash():
    with open("userdata/cash.json", "w+") as f:
        json.dump(cashdata, f)


@bot.command()
@commands.is_owner()
async def addmoney(ctx, o: discord.Member, amounts: int):
    id = str(o.id)
    cashdata[id] += amounts
    await ctx.send('Đã thêm tiền cho {} thành công'.format(o.name))
    savecash()


@addmoney.error
async def addm_error(ctx, error):
    await ctx.send('Chỉ có Tin mới add tiền đc thôi :)')


@bot.command()
@commands.is_owner()
async def removemoney(ctx, mem: discord.Member, amounts):
    id = str(mem.id)
    if amounts == 'all':
        cashdata[id] -= cashdata[id]
        await ctx.send('Đã lấy hết Ticoin của {}'.format(mem.name))
        savecash()
    else:
        cashdata[id] -= amounts
        await ctx.send('Đã lấy {} Ticoin của {}'.format(amounts, mem.name))
        savecash()


@removemoney.error
async def removem_error(ctx, error):
    await ctx.send('Chỉ có thằng Tin mới sài đc lệnh này thôi :)')


@bot.command(aliases=['lamviec', 'dilam', 'lv', 'dl', 'kiemtien', 'kt'])
@commands.cooldown(1, 10, commands.BucketType.user)
async def work(ctx):
    id = str(ctx.author.id)
    if id not in cashdata:
        await ctx.send(
            'Bạn chưa có tài khoản!Hãy mở bằng lệnh {}motaikhoan'.format(pf))
    else:
        listwork = [
            'đi nhổ cỏ và được trả', 'đi chơi và lụm được',
            'móc túi quần cũ và lấy được', 'đi làm việc và nhận được',
            'đập ống heo và lấy được', 'đánh bài và thắng được',
            'làm việc nhà và được mẹ thưởng'
        ]
        ranwork = choice(listwork)
        ranmoney = randint(0, 100)
        await ctx.send('Bạn đã {} {} Ticoin'.format(ranwork, ranmoney))
        cashdata[id] += ranmoney
        savecash()


@bot.command(aliases=['anxin', 'ax'])
@commands.cooldown(1, 10, commands.BucketType.user)
async def beg(ctx):
    id = str(ctx.author.id)
    if id not in cashdata:
        await ctx.send(
            'Bạn chưa có tài khoản,vui lòng dùng lệnh {}motaikhoan để mở '.
            format(pf))
    else:
        luckybag = ['normal', 'many', 'nothing']
        choibeg = random.choices(luckybag, weights=[85, 10, 5])
        if choibeg == "normal":
            ranbeg = randint(1, 100)
            await ctx.send(
                'Bạn đã đi ăn xin và nhận được {} Ticoin'.format(ranbeg))
            cashdata[id] += ranbeg
            savecash()
        elif choibeg == "many":
            begem = Embed(title='HẢO THẬT ĐẤY!')
            begem.add_field(
                name='- - - - - - - - - -',
                value=
                'Bạn đi ăn xin và gặp chủ bot và nhận được 1000 Ticoin!Cơ hội gặp là 10%,bạn rất may mắn đấy :D',
                inline=False)
            await ctx.send('Hảo hán!', embed=begem)
            cashdata[id] += 1000
            savecash()
        else:
            await ctx.send(
                'Đỉnh cao của sự xui xẻo đây roài! Bạn đi ăn xin và thu về tay trắng :/'
            )


@bot.command(aliases=['prefix'])
@has_permissions(kick_members=True)
async def setprefix(ctx, *, newprefix):
    id = str(ctx.guild.id)
    with open('userdata/prefix.json', 'r') as f:
        prefix = json.load(f)
    if id not in prefix:
        prefix[id] = newprefix
    elif id in prefix:
        prefix[id] = newprefix
    server_prefix = prefix[id]
    with open('userdata/prefix.json', 'w') as f:
        json.dump(prefix, f)
    await ctx.send('{} là prefix mới của server!'.format(server_prefix))


@bot.command()
async def daily(ctx):
    id = str(ctx.author.id)
    if id not in cashdata:
        await ctx.send('Bạn chưa mở tài ')


@bot.command(case_insensitive=True,
             aliases=["remind", "remindme", "remind_me"])
@commands.bot_has_permissions(attach_files=True, embed_links=True)
async def reminder(ctx, time, *, reminder):
    print(time)
    print(reminder)
    user = ctx.author
    embed = discord.Embed(color=0x55a7f7, timestamp=datetime.datetime.utcnow())
    embed.set_footer(
        text="Nếu có lỗi hay bug gì,hãy dùng lệnh {}report bug để báo cáo".
        format(pf),
        icon_url=ctx.author.avatar_url)
    seconds = 0
    if reminder is None:
        embed.add_field(name='Lỗi lỗi!',
                        value='Hãy nói thứ bạn đang cần nhắc nhở')
    if time.lower().endswith("d"):
        seconds += int(time[:-1]) * 60 * 60 * 24
        counter = f"{seconds // 60 // 60 // 24} ngày"
    if time.lower().endswith("h"):
        seconds += int(time[:-1]) * 60 * 60
        counter = f"{seconds // 60 // 60} tiếng/giờ"
    elif time.lower().endswith("m"):
        seconds += int(time[:-1]) * 60
        counter = f"{seconds // 60} phút"
    elif time.lower().endswith("s"):
        seconds += int(time[:-1])
        counter = f"{seconds} giây"
    if seconds == 0:
        embed.add_field(
            name='Lỗi,lỗi!',
            value=
            'Hãy nhập thời gian tôi sẽ nhắc bạn\nLưu ý: Tối thiểu 1m(1 phút),tối đa 90d(90 ngày)'
        )
    elif seconds < 60:
        embed.add_field(
            name='Lỗi Lỗi!',
            value=
            'Thời gian bạn đã nhập quá ngắn\n Thời gian tối thiểu: 1m(1 phút)')
    elif seconds > 7776000:
        embed.add_field(
            name='Lỗi lỗi',
            value=
            'Thời gian bạn đã nhập quá dài\n Thời gian tối đa: 90d (90 ngày)')
    else:
        await ctx.send(
            f"Hợp lệ! Ok tôi sẽ nhắc bạn **{reminder}** trong **{counter}** nữa"
        )
        await asyncio.sleep(seconds)
        await ctx.author.send(
            f"UwU! Chào bạn,nếu ko nhớ thì bạn đã nói mình nhắc bạn **{reminder}** trong {counter} trước đó :D"
        )
        return
    await ctx.send(embed=embed)


@bot.command(aliases=['rp'])
async def report(ctx, sort, *, text):
    if sort == "bug" or sort == "loi":
        channel = bot.get_channel(922682831396806707)
        bugem = Embed(title='Có bug!!!', color=Color.red())
        bugem.add_field(name='Nội dung:', value=f"{text}", inline=False)
        bugem.add_field(name='Bug được gửi từ server: {}'.format(
            ctx.message.guild.name),
                        value='- - - - - - - - - -',
                        inline=False)
        bugem.set_footer(text='✅ = đã xử lý,⏰ = đang xử lý,⛔️ = không hợp lệ')
        bugem.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
        await channel.send(embed=bugem,
                           content='<@&922690425343602708> Có bug nè')
        await ctx.send('Bug đã được gửi đến kênh bug')
    elif sort == "suggest" or sort == "gopy":
        channel = bot.get_channel(922682861671309363)
        sugem = Embed(title='Có góp ý mới cho bot!', color=Color.random())
        sugem.add_field(name='Nội dung:', value=f"{text}", inline=False)
        sugem.add_field(name="Được gửi từ server: {}".format(
            ctx.message.guild.name),
                        value='- - - - - - - - - -',
                        inline=False)
        sugem.set_author(name=ctx.author, icon_url=ctx.author.avatar_url)
        sugem.set_footer(text='✅ = đã thêm vào,⛔️ = không hợp lệ')
        await channel.send(embed=sugem,
                           content='<@&922690425343602708> Có góp ý nè')
        await ctx.send('Góp ý đã được gửi đến kênh suggest')


async def lock_channel(channel):
    overwrite = channel.overwrites_for(channel.guild.default_role)
    overwrite.send_messages = False
    await channel.set_permissions(channel.guild.default_role,
                                  overwrite=overwrite)


async def unlock_channel(channel):
    overwrite = channel.overwrites_for(channel.guild.default_role)
    overwrite.send_messages = True
    await channel.set_permissions(channel.guild.default_role,
                                  overwrite=overwrite)


@bot.command(aliases=['doanso', 'ds', 'gtn'])
@has_role("HOST")
async def guessthenumber(ctx, limit: int, timeout: int):
    await lock_channel(ctx.channel)
    await ctx.send(
        'Tôi đang nghĩ đến số từ 1 đến {},hãy đoán nó nhé!\nBạn có {} giây\n3'.
        format(limit, timeout))
    await sleep(1)
    await ctx.send('2')
    await sleep(1)
    await ctx.send('1')
    await sleep(1)
    await unlock_channel(ctx.channel)
    await ctx.send('Bắt đầu!')

    def is_num(m):
        return m.content.isnumeric() and m.channel == ctx.channel

    gtn = random.randint(1, limit)
    while True:
        response = await bot.wait_for('message', check=is_num, timeout=timeout)
        guess = int(response.content)
        if guess == gtn:
            await response.reply('Đúng gòi')
            await response.pin()
            await lock_channel(ctx.channel)
            await ctx.send('Người chiến thắng là {}!!!'.format(
                response.author.mention))
            mes = await ctx.send(
                'Bạn có muốn xoá tất cả tin nhắn không?\nGiới hạn xoá: 100 tin nhắn'
            )
            await mes.add_reaction("✅")
            await mes.add_reaction("❌")

            def check(user, reaction):
                return user == ctx.author and str(reaction.emoji) in ['✅', '❌']

            try:
                reaction, user = await bot.wait_for('reaction_add',
                                                    check=check,
                                                    timeout=60)
            except asyncio.TimeoutError:
                await ctx.send('Đã hết thời gian :/')
            if str(reaction.emoji) == "✅":
                await ctx.channel.purge
            else:
                await mes.clear_reactions()
                await mes.edit(content='OK')
            break
        elif guess < gtn:
            await response.reply('Cao hơn')
        elif guess > gtn:
            await response.reply('Thấp hơn')


@bot.command()
@commands.bot_has_permissions(kick_members=True)
@has_permissions(ban_members=True)
async def kick(ctx, member: discord.Member, *, reason):
    await member.kick(reason=reason)
    kickem = Embed(title='Đã kick {}({}) ra khỏi server!\nLý do: {}'.format(
        member.mention, member, reason))
    kickem.set_footer(
        text='Đã kick vào lúc {} UTC'.format(datetime.datetime.utcnow()))
    await ctx.send(embed=kickem)


@kick.error
async def kick_error(ctx, error):
    if isinstance(error, commands.BotMissingPermissions):
        await ctx.send('Muốn t kick ai đó thì đưa quyền cho t trc đã')
    else:
        raise error


@bot.command()
async def test3(ctx):
    button1 = Button(style=discord.ButtonStyle.secondary,
                     label='Click me',
                     emoji='🤔')
    button2 = Button(style=discord.ButtonStyle.link,
                     url='https://google.com',
                     label='Đi tới google')

    async def response(interaction):
        await interaction.response.defer()
        button = Button(style=discord.ButtonStyle.green,
                        label='Click me',
                        emoji='🤔',
                        disabled=True)
        view1 = View()
        view1.add_item(button)
        await interaction.edit_original_message(
            content="Bạn đã nhấn vào nút UwU", view=view1)

    button1.callback = response
    view = View()
    view.add_item(button1)
    view.add_item(button2)
    await ctx.send('test', view=view)


@bot.command()
@commands.has_permissions(manage_channels=True)
@commands.bot_has_permissions(manage_channels=True)
async def lock(ctx, channel: discord.TextChannel = None):
    channel = channel or ctx.channel
    overwrite = channel.overwrites_for(ctx.guild.default_role)
    overwrite.send_messages = False
    await channel.set_permissions(ctx.guild.default_role, overwrite=overwrite)
    await ctx.send('Kênh đã bị khoá!')


@lock.error
async def lock_error(ctx, error):
    if isinstance(error, commands.BotMissingPermissons):
        await ctx.send('Bot thiếu quyền **quản lý kênh(manage channel)**')
    else:
        raise error


@bot.command()
@commands.has_permissions(manage_channels=True)
@commands.bot_has_permissions(manage_channels=True)
async def unlock(ctx, channel: discord.TextChannel = None):
    channel = channel or ctx.channel
    overwrite = channel.overwrites_for(ctx.guild.default_role)
    overwrite.send_messages = True
    await channel.set_permissions(ctx.guild.default_role, overwrite=overwrite)
    await ctx.send('Đã mở khoá kênh!')


@unlock.error
async def unlock_error(ctx, error):
    if isinstance(error, commands.BotMissingPermissons):
        await ctx.send('Bot thiếu quyền **quản lý kênh(manage channel)**')
    else:
        raise error


@bot.command()
async def ping(ctx):
    await ctx.send(
        f'Pong!\n Trả lời trong {round(bot.latency * 1000)}ms({round(bot.latency * 1000)}miligiây)'
    )


@bot.command()
async def ghim(ctx, msgid: int):
    msghere = await ctx.fetch_message(msgid)
    await msghere.pin()


@bot.command(name='test1')
async def test1(ctx):
    options1 = discord.SelectOption(label='Test test',
                                    value="uwu?",
                                    description="Hi everyone!",
                                    emoji="❤️")
    menu1 = Select(placeholder="Chọn đi")
    menu1.add_option(label="UwU?",
                     value="UwU!",
                     description="Hi?",
                     emoji='😚')
    menu1.add_option(label="DELETE",
                     value="THIS",
                     description="MESSAGE!!!!!!",
                     emoji="🗑")
    async def callback(interaction):
        await interaction.edit_original_message(content="test")
    menu1.callback = callback
    view = View()
    view.add_item(menu1)
    await ctx.send("Ok", view=view)


@bot.command()
async def testapihug(ctx):
    q = ["https://neko-love.xyz/api/v1/hug"]
    r = requests.get(random.choice(q)).json()
    url = r["url"]
    if url.endswith(".gif"):
        await ctx.send(url)
    else:
        while True:
            q = ["https://neko-love.xyz/api/v1/hug"]
            r = requests.get(random.choice(q)).json()
            url = r["url"]
            if url.endswith(".gif"):
                await ctx.send(url)
                break
            else:
                continue


@bot.event
async def on_message(ctx):
    await bot.process_commands(ctx)
    if ctx.author == bot.user:
        return
    with open("userdata/aichannel.json", "r") as f:
        channelid = json.load(f)
    if str(ctx.guild.id) in channelid:
        if ctx.channel.id == channelid[str(ctx.guild.id)]:
            message = ctx.content
            url = f"https://api.pgamerx.com/v5/ai"
            headers = {'Authorization': apikey}
            params = {
                "message": message,
                "server": "main",
                "bot_name": "Tinoy",
                "bot_gender": "male",
                "bot_master": "Tins",
                "bot_age": "1 ",
                "bot_company": "Tins family",
                "bot_location": "Vietnam",
                "bot_email": "I\'m don\'t have it :/ but my master has it :D ",
                "bot_build": "Puclic",
                "bot_birth_year": "2021",
                "bot_birth_date": "October 20th 2021",
                "bot_birth_place": "Vietnam",
                "bot_favorite_color": "Black",
                "bot_favorite_book": "Harry Potter ",
                "bot_favorite_band": "Nope",
                "bot_favorite_artist": "Son Tung MTP",
                "bot_favorite_actress": "Nope",
                "bot_favorite_actor": "Nope"
            }
            response = requests.request("GET",
                                        url,
                                        headers=headers,
                                        params=params)
            rep = response.json()
            await ctx.reply(rep[0]["response"])


@bot.command()
async def log_channel(ctx, channel: discord.TextChannel):
    with open("userdata/logchannel.json", "r") as f:
        logdata = json.load(f)
    logdata[str(ctx.guild.id)] = str(channel.id)
    with open("userdata/logchannel.json", "w") as f:
        json.dump(logdata, f)
    await ctx.send('Kênh log hiện tại của server là {}'.format(channel.mention)
                   )


@bot.event
async def on_command(ctx):
    try:
        with open("userdata/logchannel.json", "r") as f:
            logdata = json.load(f)
        if str(ctx.guild.id) in logdata:
            channel_id = logdata[str(ctx.guild.id)]
            channel = bot.get_channel(int(channel_id))
            logem = Embed(title="Command log:",
                          timestamp=datetime.datetime.utcnow())
            user = ctx.author
            channellog = ctx.channel.mention
            commandname = ctx.command
            logem.add_field(
                name="Chi tiết:",
                value=
                f"**{user}** đã dùng lệnh **{commandname}** trong kênh {channellog}",
                inline=False)
            await channel.send(embed=logem)
    except:
        pass


snipe1 = {}


@bot.event
async def on_message_delete(ctx):
    snipe1[ctx.channel.id] = (ctx.content, ctx.author, ctx.created_at,ctx.channel)


@bot.command()
async def snipe(ctx, hi=None):
    try:
        content, author, time, channel = snipe1[ctx.channel.id]
    except:
        await ctx.send("Không tim thấy tin nhắn đã xoá nào ở kênh này")
    if hi is None:
        snipeem = Embed(description=f" {content}", timestamp=time)
        snipeem.set_author(name=author, icon_url=author.avatar)
        snipeem.set_footer(text=f"Tin nhắn này được gửi ở kênh {channel}")
        await ctx.send(embed=snipeem)
    elif hi == "image" or hi == "hinhanh":
        async for message in ctx.channel.history(limit=100):
            if message.attachments == []:
                pass
            else:
                if message.author.id == bot.user.id:
                    return
                else:
                    snipeem = Embed(timestamp=time)
                    snipeem.set_author(name=message.author,
                                       icon_url=message.author.avatar)
                    snipeem.set_footer(
                        text=f"Tin nhắn này được gửi ở kênh {message.channel}")
                    snipeem.set_image(url=message.attachments[0].url)
                    await ctx.send(embed=snipeem)
                    return


@bot.command(aliases=["saic"])
async def setaichannel(ctx, channel: discord.TextChannel):
    with open("userdata/aichannel.json", "r") as f:
        channelid = json.load(f)
    channelid[ctx.guild.id] = channel.id
    with open("userdata/aichannel.json", "w") as f:
        json.dump(channelid, f)
    await ctx.send(f"Kênh AI đã được set thành kênh {channel.mention}")



@bot.command()
async def invites(ctx, usr: discord.Member = None):
    if usr == None:
        user = ctx.author
    else:
        user = usr
    total_invites = 0
    for i in await ctx.guild.invites():
        if i.inviter == user:
            total_invites += i.uses
    await ctx.send(f"{user} đã mời {total_invites} người vào server!")


@bot.command()
async def poll(ctx, *, text):
    await ctx.message.delete()
    msg = await ctx.send(text)
    await msg.add_reaction("👍")
    await msg.add_reaction("👎")


@bot.command()
@commands.check(not_everyone)
async def ask(ctx, *, question):
    await ctx.reply("Đã được gửi :D")
    with open("userdata/counter.json", "r") as f:
        counter = json.load(f)
    counter["ask"] += 1
    with open("userdata/counter.json", "w") as f:
        json.dump(counter, f)
        a = counter["ask"]
    channel = bot.get_channel(925589492939771914)
    await channel.send(f"Ask #{a}:{question}")

    def check(m):
        return m.channel == channel and m.guild == channel.guild

    try:
        msg = await bot.wait_for("message", check=check, timeout=600)
        if msg.author == bot.user:
            return
        else:
            await ctx.send(f"Answer #{a}: {msg.content}")
    except asyncio.TimeoutError:
        await ctx.send("Đã không ai trả lời câu hỏi của bạn :((( {}".format(
            ctx.author.mention))


@bot.command(aliases=["t2e"])
async def text2emo(ctx, *, text):
    emoji = []
    for i in text.lower():
        if i.isdecimal():
            num = {
                "0": "zero",
                "1": "one",
                "2": "two",
                "3": "three",
                "4": "four",
                "5": "five",
                "6": "six",
                "7": "seven",
                "8": "eight",
                "9": "nine"
            }
            emoji.append(f":{num.get(i)}:")
        elif i.isalpha():
            emoji.append(f":regional_indicator_{i}:")
        else:
            emoji.append(i)
    await ctx.send("".join(emoji))

@bot.event
async def on_message_delete(ctx):
    with open("userdata/logchannel.json", "r") as f:
        logc = json.load(f)
    if ctx.author.bot is True:
        return
    elif str(ctx.guild.id) in logc:
        logem = Embed(description=ctx.content,
                      timestamp=ctx.created_at,
                      color=Color.red())
        logem.set_author(name="Một tin nhắn đã bị xoá!")
        logem.set_footer(
            text=f"Được gửi bởi {ctx.author} trong kênh {ctx.channel}",
            icon_url=ctx.author.avatar)
        channelid = int(logc[str(ctx.guild.id)])
        channel = bot.get_channel(int(channelid))
        await channel.send(embed=logem)


@bot.event
async def on_message_edit(ctx, now):
    with open("userdata/logchannel.json", "r") as f:
        logc = json.load(f)
    if ctx.author.bot is True:
        return
    elif str(ctx.guild.id) in logc:
        channelid = int(logc[str(ctx.guild.id)])
        logchannel = bot.get_channel(channelid)
        logem = Embed(color=Color.blue())
        logem.add_field(name="Trước đó:", value=ctx.content, inline=False)
        logem.add_field(name="Bây giờ:", value=now.content, inline=False)
        logem.set_author(name="Một tin nhắn đã bị chỉnh sửa!")
        logem.set_footer(
            text=f"Được chỉnh sửa bởi {ctx.author} trong kênh {ctx.channel}")
        await logchannel.send(embed=logem)



@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def askgoogle(ctx, *, tukhoa, soluong=5):
    try:
        soluong = int(soluong)
    except:
        await ctx.send("Số lượng phải là 1 số chứ em :/")
        return
    author = ctx.author.mention
    async with ctx.typing():
        for j in search(tukhoa,
                        tld="co.in",
                        num=soluong,
                        stop=soluong,
                        pause=2):
            await ctx.send(f"\n:point_right: {j}")
    await ctx.send(
        f"{author} Nếu cần tìm thứ gì đoá nhớ dùng lệnh t!askgoogle để hỏi chị nha!Chị đưa đủ {soluong} kết quả rồi đó :D"
    )

@bot.group()
async def you(ctx):
	if ctx.invoked_subcommand is None:
		await ctx.send("test")

@you.command()
async def uwu(ctx):
	await ctx.send("Hi")
afklog = {}


@bot.command()
async def afk(ctx,*,reason="afk"):
	global afklog
	with open("userdata/afk.json","r") as f:
		afklog = json.load(f)
	if str(ctx.author.id) in afklog:
		del afklog[str(ctx.author.id)]
		with open("userdata/afk.json","w") as f:
			json.dump(afklog,f)
		try:
			cur_nick = ctx.author.nick
			await ctx.author.edit(nick=f"{cur_nick}")
		except Exception as e:
			print(e)
		await ctx.send("Chào mừng bạn trở lại discord :D "+ctx.author.mention,delete_after=3)

	else:
		afklog[str(ctx.author.id)] = str(reason)
		with open("userdata/afk.json","w")as f:
			json.dump(afklog,f)
		try:
			cur_nick = ctx.author.nick
			await ctx.author.edit(nick=f"[AFK] {cur_nick}")
		except Exception as e:
			print(e)
		await ctx.send(f"Bạn đã afk,lý do: {reason}")

@bot.event
async def on_message(message):
	await bot.process_commands(message)
	with open("userdata/afk.json","r") as f:
		afklog = json.load(f)
	if str(message.author.id) in afklog and "afk" not in message.content:
		del afklog[str(message.author.id)]
		with open("userdata/afk.json","w") as f:
			json.dump(afklog,f)
		try:
			cur_nick = message.author.nick
			await message.author.edit(nick=f" {cur_nick}")
		except Exception as e:
			print(e)
			print(f"Thiếu quyền tại guild {message.guild.name} ID:{message.guild.id}")
		await message.channel.send(f"Chào mừng trở lại discord {message.author.mention}",delete_after=3)
	for member in message.mentions:
		if str(member.id) != str(message.author.id):
			if str(member.id) in afklog:
				reason = afklog[str(member.id)]
				em=Embed(description=f"Lý do:\n{reason}")
				em.set_author(name=f" {member} đang afk")
				await message.channel.send(embed=em)

def testjson():
	with open("userdata/afk.json","r") as f:
		test = json.load(f)
	test['test1']['test2'] = 'test3'
	with open("userdata/afk.json","w") as f:
		json.dump(test,f)



@bot.command(aliases=["chơi bài","cards"])
async def choibai(ctx,tiencuoc):
	if tiencuoc == "all":
		if 10000 > cashdata[str(ctx.author.id)]:
			tiencuoc = cashdata[str(ctx.author.id)]
		else:
			tiencuoc = 10000
	if tiencuoc is None:
		tiencuoc = 1
	id = str(ctx.author.id)
	try:
		tiencuoc = int(tiencuoc)
	except:
		await ctx.send("Bạn phải nhập một số tự nhiên hoặc 'all'" )
		return
	if id not in cashdata:
		await ctx.send("Bạn chưa mở tài khoản :/ ")
	elif tiencuoc > int(cashdata[id]):
		await ctx.send("Bạn làm gì có nhiều tiền như thế :v")
	elif tiencuoc < 100:
		await ctx.send("Cược ít quá,chơi lớn hơn đi :)")
	elif tiencuoc > 10000:
		await ctx.send("Úi giồi ôi,cược nhiều quá sao tui trả nổi :/")
	else:
		me = []
		dealer = []
		while len(dealer) != 3:
			dealer.append(int(randint(0,10)))
		while len(me) != 3:
			me.append(int(randint(0,10)))
		sumd = sum(dealer)
		summ = sum(me)
		summ1 = int(me[0]) + int(me[1])
		if sum(dealer) >= 10:
			sumd = sum(dealer)- 10
		if sum(me) >= 10:
			summ = sum(me) - 10
		if sum(dealer) >= 20:
			sumd = sum(dealer) - 20
		if sum(me) >= 20:
			summ = sum(me) - 20
		if summ1 >= 10:
			summ1 = int(summ1) - 10
		if summ1 >= 20:
			summ1 = int(summ1) - 20
		if sum(dealer) >= 30:
			sumd = sum(dealer) - 30
		if sum(me) >= 30:
			summ = sum(me) - 30
		if dealer[0] == 0:
			choice = ["J","Q","K"]
			dealer[0] = random.choice(choice)
		if dealer[1] == 0:
			choice = ["J","Q","K"]
			dealer[1] = random.choice(choice)
		if dealer[2] == 0:
			choice = ["J","Q","K"]
			dealer[2] = random.choice(choice)
		if me[0] == 0:
			choice = ["J","Q","K"]
			me[0] = random.choice(choice)
		if me[1] == 0:
			choice = ["J","Q","K"]
			me[1] = random.choice(choice)
		if me[2] == 0:
			choice = ["J","Q","K"]
			me[2] = random.choice(choice)
		if dealer[0] == 1:
			dealer[0] = "A"
		if dealer[1] == 1:
			dealer[1] = "A"
		if dealer[2] == 1:
			dealer[2] = "A"
		if me[0] == 1:
			me[0] = "A"
		if me[1] == 1:
			me[1] = "A"
		if me[2] == 1:
			me[2] = "A"
		embed = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ")
		embed.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
		embed.add_field(name=f"Đối thủ:?", value="?,?,?", inline=False)
		embed.add_field(name=f"Bạn: {summ1}", value=f"{me[0]},{me[1]},?", inline=False)
		embed.set_footer(text="Ván bài vẫn đang diễn ra...Cược x2 bằng 👊")
		msg = await ctx.send(embed=embed)
		await msg.add_reaction("👊")
		await msg.add_reaction("❌")
		def check(reaction,user):
			return user == ctx.author and str(reaction.emoji) in ["👊","❌"]
		reaction,user = await bot.wait_for("reaction_add",check=check)
		if str(reaction.emoji) == "👊":
			if int(tiencuoc) * 2 > cashdata[id]:
				await ctx.send("Rất tiếc...Bạn không đủ Ticoin để cược x2 ")
			else:
				tiencuoc = int(tiencuoc) * 2

		if summ < sumd:
			embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ",color=Color.red())
			embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
			embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}",inline=False)
			embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
			embed1.set_footer(text='Bạn đã thua trận đấu này')
			cashdata[id] -= tiencuoc
			savecash()
		if summ > sumd:
			embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ",color=Color.green())
			embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
			embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}")
			embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
			embed1.set_footer(text='Bạn đã thắng trận đấu này')
			cashdata[id] += tiencuoc
			savecash()
		if summ == sumd:
			embed1 = Embed(title="Nếu bạn tự tin,hãy cược x2 :Đ")
			embed1.set_author(name=f"{ctx.author} đã cược {tiencuoc} Ticoin để cờ bạc!",icon_url=ctx.author.avatar)
			embed1.add_field(name=f"Đối thủ:{sumd}",value=f"{dealer[0]},{dealer[1]},{dealer[2]}")
			embed1.add_field(name=f"Bạn:{summ}", value=f"{me[0]},{me[1]},{me[2]}", inline=False)
			embed1.set_footer(text="Trận đấu này kết quả là HOÀ")
		await msg.edit(embed=embed1)

@choibai.error
async def cb_error(ctx,error):
	if isinstance(error,commands.MissingRequiredArgument):
		await ctx.send("Bạn đang ghi thiếu một thử gì đó (: (tiền cược)")
	else:
		raise error



@bot.group()
async def tester(ctx):
	if ctx.invoked_subcommand is None:
		pass

@tester.command()
async def pillow(ctx,text1,text2):
	image = Image.open("./monkey.png")
	txt = Image.new("RBG",image.size,(255,255,255,0))
	font = ImageFont.truetype("font.ttf",40)

	drawer = ImageDraw.Draw(txt)
	drawer.text((10,10),str(text1),font=font,fill=(255,255,255,128))
	drawer.text((10,60),str(text2),font=font,fill=(255,255,255,255))

	out = Image.alpha_composite(image,txt)
	out.save("test.png")
	await ctx.send(file=File("test.png"))

testserverid = 905031872084574238

@bot.slash_command(description="Lặp lại bất cứ thứ gì mà bạn nói :v")
async def repeat(interaction:Interaction,message):
	await interaction.response.send_message(message)

@bot.slash_command(name="ping",description="Pong!Show ping của bot")
async def ping(interaction:Interaction):
	latency = round(bot.latency * 1000)
	await interaction.send("Pong!!! \n"+str(latency)+"ms" )

#@bot.group()
#async def help(ctx):
	#if ctx.invoked_subcommmand is None:
		#embed = 
		#button1 =
		#button2 =
		#button3 =

from y.y.y.y.y import y
y()
#cons.commandPrompt("key",testjson)


import keep_alive

keep_alive.keep_alive()
bot.run(Token)
