import os
import nextcord
from nextcord.ext import commands
from utils import update_prefix,set_logging

pf = os.getenv("prefix",".")

class Config(commands.Cog,description="Các lệnh dùng để tuỳ chỉnh các chức năng"):
    def __init__(self,bot):
        self.bot = bot

    @commands.command(description="Chỉnh sửa kênh log",aliases=["setlog","setlogchannel","logging"])
    @commands.has_permissions(administrator=True)
    async def logchannel(self,ctx, channel: nextcord.TextChannel):
        try:
            await set_logging(channel.id,channel.guild.id,self.bot)
        except Exception as e:
            await ctx.send("Đã có lỗi khi đặt kênh log.")
            raise e
        await ctx.send(f"Thành công! Đã đặt kênh log thành {channel.mention}")

    @commands.command(description="Chỉnh sửa prefix",aliases=["sp"])
    @commands.has_permissions(administrator=True)
    async def setprefix(self,ctx,*,newprefix):
        try:
            await update_prefix(newprefix,ctx.guild.id)
        except Exception as e:
            await ctx.send("Đã có lỗi khi sửa prefix.")
            raise e
        await ctx.send(f"Thành công! Prefix mới của bạn là {newprefix}")

def setup(bot):
    bot.add_cog(Config(bot))