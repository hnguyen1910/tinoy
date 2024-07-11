import os
import nextcord
from nextcord.ext import commands,application_checks
from nextcord import slash_command,SlashOption
from utils import update_prefix,set_logging

pf = os.getenv("prefix",".")

class SConfig(commands.Cog,description="Các lệnh dùng để chỉnh sửa (VD: prefix)"):
    def __init__(self,bot):
        self.bot = bot

    @slash_command(description="Chỉnh sửa kênh log")
    @application_checks.has_permissions(administrator=True)
    async def logchannel(self,ctx, channel: nextcord.TextChannel = SlashOption(name="channel",description="kênh",required=True)):
        try:
            await set_logging(channel.id,channel.guild.id,self.bot)
        except Exception as e:
            await ctx.send("Đã có lỗi khi đặt kênh log.")
            raise e
        await ctx.send(f"Thành công! Đã đặt kênh log thành {channel.mention}")

    @slash_command(description="Chỉnh sửa prefix")
    @application_checks.has_permissions(administrator=True)
    async def setprefix(self,ctx,*,newprefix:str = SlashOption(name="newprefix",description="prefix mới",required=True)):
        try:
            await update_prefix(newprefix,ctx.guild.id)
        except Exception as e:
            await ctx.send("Đã có lỗi khi sửa prefix.")
            raise e
        await ctx.send(f"Thành công! Prefix mới của bạn là {newprefix}")

def setup(bot):
    bot.add_cog(SConfig(bot))