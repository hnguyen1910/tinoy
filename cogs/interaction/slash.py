import os
import nextcord
from nextcord import slash_command,Interaction
from nextcord.ext import commands
from func import ModalTest

for_test = ([int(guild_id) for guild_id in os.getenv("test_ids").split(",")] if os.getenv("test_ids",None) else nextcord.utils.MISSING)


class STest(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @slash_command(description="Lặp lại bất cứ thứ gì mà bạn nói :v",guild_ids=for_test)
    async def repeat(self,interaction:Interaction,message):
        await interaction.response.send_message(message)
        

        
    @slash_command(name="whatttttt",description="UwU lệnh gì đây",guild_ids=for_test)
    async def hidden(self,inter:Interaction):
        await inter.send("ÓwÒ Bạn đã tìm ra lệnh hidden của bot vì tin nhắn này chỉ có bạn thấy thôi :D",ephemeral=True)

    @slash_command(guild_ids=for_test)
    async def modal(self,inter:Interaction):
        await inter.response.send_modal(ModalTest())


def setup(bot):
    bot.add_cog(STest(bot))