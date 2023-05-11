import nextcord
import os
import datetime
from nextcord.ext import commands
from nextcord import slash_command,SlashOption,Interaction,user_command

for_test = ([int(guild_id) for guild_id in os.getenv("test_ids").split(",")] if os.getenv("test_ids",None) else nextcord.utils.MISSING)
pf = os.getenv("prefix",".")


class SInfoBot(commands.Cog):
    def __init__(self,bot):
        self.bot = bot
    
    @slash_command(description="lệnh trợ giúp")
    async def help(self,inter:Interaction,visible:bool=SlashOption(name='visible',description="will this command be visible for everyone",default=False)):
        embed = HelpEmbed(title=f"{self.bot.user.display_name} Help")
        embed.set_thumbnail(url=self.bot.user.avatar.url)
        all_cm = []
        for cname,cog in self.bot.cogs:
            
            cog_commands = cog.get_commands()
            _cl = []
            for command in cog_commands:
                all_cm.append(command)
                if command.hidden is False:
                    _cl.append(command.name)
            commands_str ="`{}`".format("`, `".join(_cl))
            print(commands_str)
            if cog_commands is None:
                print("\n")
            elif cog_commands == []:
                print("\n")
            else:
                embed.add_field(name=cname,value=commands_str)
        len_command = len(self.bot.commands)
        embed.description = f"Bot có {len_command} lệnh\nBạn cần trợ giúp thêm hay phát hiện ra bug? Hãy liên hệ {(await self.bot.application_info()).owner}" 
        for i in range(len(embed.fields)-2):
            if embed.fields[i].value is None or embed.fields[i].value == "``":
                embed.remove_field(i)

        view = DropdownView(self.bot)
        delbtn = nextcord.ui.button(emoji="🗑️")
        async def dbcallback(button,inter:Interaction):
            await inter.delete_original_message()
        delbtn.callback = dbcallback
        view.add_item(delbtn)
            
        if visible:
            await inter.send(embed=embed,view=view)

        else:
            await inter.send(embed=embed,view=view,ephemeral=True)

    @slash_command(name="ping",description="Pong!Show ping của bot")
    async def ping(self,interaction:Interaction):
        latency = round(self.bot.latency * 1000)
        await interaction.send("Pong!!! \n"+str(latency)+"ms" )

def setup(bot):
    bot.add_cog(SInfoBot(bot))

class HelpEmbed(nextcord.Embed):
	def __init__(self, **kwargs):
		super().__init__(**kwargs)
		self.timestamp = datetime.datetime.utcnow()
		text = f"Dùng {pf}help [tên lệnh] và {pf}<tên lệnh> -h để xem chi tiết về lệnh hoặc {pf}help [tên danh mục] để xem chi tiết về danh mục đó | <> là bắt buộc"" | [] là tuỳ chọn"
		self.set_footer(text=text)
		self.color = nextcord.Color.blurple()
                
class Dropdown(nextcord.ui.Select):
    def __init__(self,bot):
        self.bot = bot
        self.options = []
        for cname,cog in bot.cogs:
            self.options.append(nextcord.SelectOption(label=cname,description=cog.description,value=cname))
        super().__init__(
            placeholder="Chọn danh mục",
            min_values=1,
            max_values=1,
            options=self.options,
        )

    async def callback(self, interaction: nextcord.Interaction):
        choose = self.values[0]
        cog = self.bot.get_cog(str(choose))
        title = cog.qualified_name or "none"
        em = HelpEmbed(title=f'{title}', description= cog.description or "Không có mô tả")
        for com in cog.get_commands():
            em.add_field(name=com.name, value=com.description or com.help or "Không có mô tả")
        await interaction.edit(embed=em)


class DropdownView(nextcord.ui.View):
    def __init__(self,bot,invi):
        super().__init__()
        self.add_item(Dropdown(bot))
