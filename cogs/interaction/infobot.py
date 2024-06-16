import nextcord
import os
import sys #DEBUG
import datetime
from func import timed
from nextcord.ext import commands
from nextcord.abc import GuildChannel
from nextcord import slash_command,SlashOption,Interaction,user_command,Thread,Embed
from help import HelpEmbed,HelpMenu,HelpSelect

for_test = ([int(guild_id) for guild_id in os.getenv("test_ids").split(",")] if os.getenv("test_ids",None) else nextcord.utils.MISSING)
pf = os.getenv("prefix",".")

class SInfoBot(commands.Cog):
    def __init__(self,bot):
        self.bot = bot
    
    @slash_command(description="lệnh trợ giúp",guild_ids=for_test)
    async def help(self,inter:Interaction):
        try:
            all_cogs = []
            mapping = dict()
            for cog_name,cog in self.bot.cogs:
                cmds=cog.get_commands()
                mapping[cog] = cmds
            print(self.bot.cogs,file=sys.stdout) #DEBUG
            print(mapping,file=sys.stdout) #DEBUG

            for cog,cmds in mapping.items():
                if cog is not None and len(cmds) > 0 and cog.qualified_name.lower() != "nsfw" and cog.qualified_name.lower() != 'owneronly':
                    all_cogs.append(cog)
                if cog is not None and cog.qualified_name.lower() == 'nsfw':
                    nsfw_cog = cog
                if isinstance(inter.channel,Thread) and not isinstance(inter.channel,GuildChannel):
                    all_cogs.append(nsfw_cog)
                else:
                    if inter.channel.is_nsfw():
                        all_cogs.append(nsfw_cog)

            def s(e):
                return e.qualified_name
            all_cogs.sort(key=s)

            embed =  HelpEmbed(ctx=inter,title="Chào!",description=f"**Đây là các danh mục lệnh của tôi** :)\nBot có {len(inter.bot.commands)} lệnh \n\n" + "\n".join([ f"**{cog.qualified_name.title()}** [ `{len(cog.get_commands())}` ]" for cog in all_cogs]))
            embed.set_thumbnail(url=inter.bot.user.display_avatar.url)
            view = HelpMenu(inter, mapping)
            select = HelpSelect(
            inter,
            [nextcord.SelectOption(
            label=cog.qualified_name.title(),
            value=cog.qualified_name,
            description=cog.description
            ) for cog in all_cogs]
            )
            view.add_item(select)

            await inter.send(embed=embed,view=view)
        except:
            raise commands.CommandError()


    @slash_command(name="ping",description="Show ping của bot")
    async def ping(self, ctx:Interaction):
        """Get the bot's websocket and HTTP ping."""

        channel = ctx.channel
        send = await timed(channel.send("Đang thử gửi tin nhắn..."))
        msg = send[0]
        edit = await timed(msg.edit(content="Đang thử sửa tin nhắn..."))
        delete = await timed(msg.delete())

        results = Embed(
			colour=0x87CEEB,
			title="Ping của Tinoy",
			description=f"🌐 Ping Websocket: {self.bot.latency * 1000:.2f}ms\n▶️ Gửi tin nhắn: {send[1]}\n🔄 Sửa tin nhắn: {edit[1]}\n🚫 Xoá tin nhắn: {delete[1]}"
			)
        await ctx.send(embed=results)

    async def cog_command_error(self,ctx,e):
        raise commands.CommandError('Có lỗi:'+e)

def setup(bot):
    bot.add_cog(SInfoBot(bot))
