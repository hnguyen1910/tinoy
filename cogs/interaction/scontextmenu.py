import nextcord
import os
from utils import TransModal
from nextcord import message_command,Interaction,Message,HTTPException
from nextcord.ext import commands

for_test = ([int(guild_id) for guild_id in os.getenv("test_ids").split(",")] if os.getenv("test_ids",None) else nextcord.utils.MISSING)

class ContextMenu(commands.Cog):
    def __init__(self,bot):
        self.bot = bot

    @message_command(name='Dịch tin nhắn này')
    async def translate(self,inter:Interaction,message:Message):
        await inter.response.defer()
        try:
            await inter.response.send_modal(TransModal(message))
        except HTTPException as e: 
            await inter.followup.send(e)


def setup(bot):
    bot.add_cog(ContextMenu(bot))