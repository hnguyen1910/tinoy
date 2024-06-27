import asyncio
import functools
import itertools
import math
import random
import re
import os
import nextcord
import yt_dlp
from nextcord.ext import commands,application_checks
from async_timeout import timeout
from nextcord import slash_command,SlashOption,HTTPException
from typing import Union
from src import Tinoy

yt_dlp.utils.bug_reports_message = lambda: ''
OWNER_ID = os.getenv("OWNER_ID","834446726445269090")
for_test = ([int(guild_id) for guild_id in os.getenv("test_ids").split(",")] if os.getenv("test_ids",None) else nextcord.utils.MISSING)


class VoiceError(Exception):
    pass


class YTDLError(Exception):
    pass


class YTDLSource(nextcord.PCMVolumeTransformer):
    YTDL_OPTIONS = {
        'format': 'bestaudio/best',
        'extractaudio': True,
        'audioformat': 'mp3',
        'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
        'restrictfilenames': True,
        'noplaylist': True,
        'nocheckcertificate': True,
        'ignoreerrors': False,
        'logtostderr': False,
        'quiet': True,
        'no_warnings': True,
        'default_search': 'auto',
        'source_address': '0.0.0.0',
    }

    FFMPEG_OPTIONS = {
        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
        'options': '-vn',
    }

    ytdl = yt_dlp.YoutubeDL(YTDL_OPTIONS)
    
    def __init__(self, ctx: nextcord.Interaction, source: nextcord.FFmpegPCMAudio, *, data: dict, volume: float = 0.5):
        super().__init__(source, volume)
	
        self.requester = ctx.user
        self.channel = ctx.channel
        self.data = data

        self.uploader = data.get('uploader')
        self.uploader_url = data.get('uploader_url')
        date = data.get('upload_date')
        self.upload_date = date[6:8] + '.' + date[4:6] + '.' + date[0:4]
        self.title = data.get('title')
        self.thumbnail = data.get('thumbnail')
        self.description = data.get('description')
        self.duration = self.parse_duration(int(data.get('duration')))
        self.tags = data.get('tags')
        self.url = data.get('webpage_url')
        self.views = data.get('view_count')
        self.likes = data.get('like_count')
        self.dislikes = data.get('dislike_count')
        self.stream_url = data.get('url')

    def __str__(self):
        return '**{0.title}** bởi **{0.uploader}**'.format(self)

    @classmethod
    async def create_source(cls, ctx: nextcord.Interaction, search: str, *, loop: asyncio.BaseEventLoop = None):
        loop = loop or asyncio.get_event_loop()

        partial = functools.partial(cls.ytdl.extract_info, search, download=False, process=False)
        data = await loop.run_in_executor(None, partial)

        if data is None:
            raise YTDLError('Không thể tìm thấy `{}`'.format(search))

        if 'entries' not in data:
            process_info = data
        else:
            process_info = None
            for entry in data['entries']:
                if entry:
                    process_info = entry
                    break

            if process_info is None:
                raise YTDLError('Không thể tìm thấy `{}`'.format(search))

        webpage_url = process_info['webpage_url']
        partial = functools.partial(cls.ytdl.extract_info, webpage_url, download=False)
        processed_info = await loop.run_in_executor(None, partial)

        if processed_info is None:
            raise YTDLError('Không thể quét trang `{}`'.format(webpage_url))

        if 'entries' not in processed_info:
            info = processed_info
        else:
            info = None
            while info is None:
                try:
                    info = processed_info['entries'].pop(0)
                except IndexError:
                    raise YTDLError('Không tìm thấy  `{}`'.format(webpage_url))

        try:
            cls = cls(ctx, nextcord.FFmpegPCMAudio(info['url'], **cls.FFMPEG_OPTIONS), data=info)
        except nextcord.ClientException:
            raise YTDLError("Có một chút lỗi về FFmpegPCMAudio.Vui lòng thử lại sau!")
        return cls
    @staticmethod
    def parse_duration(duration: int):
        minutes, seconds = divmod(duration, 60)
        hours, minutes = divmod(minutes, 60)
        days, hours = divmod(hours, 24)

        duration = []
        if days > 0:
            duration.append('{}d'.format(days))
        if hours > 0:
            duration.append('{}h'.format(hours))
        if minutes > 0:
            duration.append('{}m'.format(minutes))
        if seconds > 0:
            duration.append('{}s'.format(seconds))

        return ''.join(duration)


class Song:
    __slots__ = ('source', 'requester')

    def __init__(self, source: YTDLSource):
        self.source = source
        self.requester = source.requester

    def create_embed(self):
        embed = (nextcord.Embed(title='Đang nghe...',
                               description='```css\n{0.source.title}\n```'.format(self),
                               color=nextcord.Color.blurple())
                 .add_field(name='Thời gian', value=self.source.duration)
                 .add_field(name='Yêu cầu bởi', value=self.requester.mention)
                 .add_field(name='Người đăng', value='[{0.source.uploader}]({0.source.uploader_url})'.format(self))
                 .add_field(name='URL', value='[Click]({0.source.url})'.format(self))
                 .set_thumbnail(url=self.source.thumbnail))

        return embed


class SongQueue(asyncio.Queue):
    def __getitem__(self, item):
        if isinstance(item, slice):
            return list(itertools.islice(self._queue, item.start, item.stop, item.step))
        else:
            return self._queue[item]

    def __iter__(self):
        return self._queue.__iter__()

    def __len__(self):
        return self.qsize()

    def clear(self):
        self._queue.clear()

    def shuffle(self):
        random.shuffle(self._queue)

    def remove(self, index: int):
        del self._queue[index]


class VoiceState:
    def __init__(self, bot: Tinoy, ctx: nextcord.Interaction):
        self.bot = bot
        self._ctx = ctx

        self.current = None
        self.voice = None
        self.next = asyncio.Event()
        self.songs = SongQueue()
        
        self._loop = False
        self._volume = 0.5
        self.skip_votes = set()
        self.NowPlayingMessage = None
        self.audio_player = bot.loop.create_task(self.audio_player_task())

    def __del__(self):
        self.audio_player.cancel()
        
    @property
    def loop(self):
        return self._loop

    async def resume_music(self):
        if self.current and not self.voice.is_playing():
            self.voice.play(self.current.source, after=self.play_next_song)

    @loop.setter
    def loop(self, value: bool):
        self._loop = value

    @property
    async def is_in_channel(self):
        guild = self._ctx.guild
        if guild.voice_client is None:
            await self._ctx.send('Vui lòng kết nối vào một kênh voice.',ephemeral=True)
            return False
        else:
            return True
    @property
    def volume(self):
        return self._volume

    @volume.setter
    def volume(self, value: float):
        self._volume = value
        try: 
            self.voice_client.source.volume = float(value) /100.0
        except Exception as e:
            pass

    @property
    def is_playing(self):
        return self.voice and self.current

    async def audio_player_task(self):
        while True:
            self.next.clear()
            if not self.loop or self.current is None:
                try:
                    async with timeout(5):
                        self.current = await self.songs.get()
                except asyncio.TimeoutError:
                    self.bot.loop.create_task(self.stop())    
                    return False

            self.current.source.volume = self._volume
            try:
                self.voice.play(self.current.source, after=self.play_next_song)
            except Exception as e:
                print('Có lỗi khi bật nhạc:  `{}`'.format(e))
                await self.stop()
                return


            self.NowPlayingMessage = await self.current.source.channel.send(embed=self.current.create_embed())

            await self.next.wait()

    def play_next_song(self, error=None):
        if error:
            raise VoiceError(str(error))

        self.next.set()

    def skip(self):
        self.skip_votes.clear()

        if self.is_playing:
            self.voice.stop()

    async def stop(self):
        self.songs.clear()
        if self.voice:
            self.voice.stop()
            await self.voice.disconnect()
            self.voice = None
        if self.audio_player:
            self.audio_player.cancel()
            self.audio_player = None
        
            

class SMusic(commands.Cog):
    def __init__(self, bot: Tinoy):
        self.bot = bot

    def get_voice_state(self, ctx: nextcord.Interaction):
        state = self.bot.voice_states.get(ctx.guild.id)
        if not state:
            state = VoiceState(self.bot, ctx)
            self.bot.voice_states[ctx.guild.id] = state

        return state

    def cog_unload(self):
        for state in self.bot.voice_states.values():
            self.bot.loop.create_task(state.stop())

    def cog_check(self, ctx: nextcord.Interaction):
        if not ctx.guild:
            raise commands.NoPrivateMessage('Lệnh này không thể dùng trong DM.')
        return True

    async def cog_before_invoke(self, ctx: nextcord.Interaction):
        ctx.voice_state = self.get_voice_state(ctx)

    async def cog_command_error(self, ctx: nextcord.Interaction, error: commands.CommandError):
        await ctx.send('Đã có lỗi: `{}`'.format(str(error)),ephemeral=True)

    async def reconnect_voice_client(self,channel):
        try:
            await channel.connect()
            return True
        except:
            return False

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before,after):
        if member.id == self.bot.user.id and before.channel is not None and after.channel is None:
            voice_state = self.get_voice_state(before.channel.guild.id)
            if voice_state and voice_state.is_playing:
                successfully_reconnected = await self.reconnect_voice_client(before.channel)
            if successfully_reconnected:
                await voice_state.resume_music()
            if voice_state and not voice_state.is_playing:
                await voice_state.stop()
                del self.bot.voice_states[before.channel.guild.id]

    @slash_command(name='join',description="Tham gia kênh voice",guild_ids=for_test)
    async def _join(self, ctx: nextcord.Interaction):
        await ctx.response.defer()
        destination = ctx.user.voice.channel
        if ctx.voice_state.voice:
            await ctx.voice_state.voice.move_to(destination)
            return await ctx.followup.send("Đang join...")

        ctx.voice_state.voice = await destination.connect()
        await ctx.followup.send("Đang join...")

    @slash_command(name='summon',description="Triệu hồi bot vào kênh voice. Nếu không chỉ định kênh voice,nó sẽ vào kênh của bạn",guild_ids=for_test)
    @application_checks.has_permissions(manage_guild=True)
    async def _summon(self, ctx: nextcord.Interaction, *, channel: Union[nextcord.VoiceChannel,None] = SlashOption(name="channel",description="kênh voice",required=False,default=None)):
        if not channel and not ctx.user.voice:
            raise VoiceError('Bạn phải kết nối vào một kênh voice hoặc nhập một kênh voice.')

        destination = channel or ctx.user.voice.channel
        if ctx.voice_state.voice:
            await ctx.voice_state.voice.move_to(destination)
            return

        ctx.voice_state.voice = await destination.connect()

    @slash_command(name='leave',description="Dọn dẹp hàng chờ và rời kênh voice",guild_ids=for_test)
    @application_checks.has_permissions(manage_guild=True)
    async def _leave(self, ctx: nextcord.Interaction):
        if not ctx.voice_state.voice:
            return await ctx.send('Đang không kết nối vào kênh voice nào.')

        await ctx.voice_state.stop()
        del self.bot.voice_states[ctx.guild.id]

    @slash_command(name='volume',description="Đặt âm lượng",guild_ids=for_test)
    async def _volume(self, ctx: nextcord.Interaction, *, volume: int = SlashOption(name='volume',description="âm lượng",required=True)):
        if not ctx.voice_state.is_playing:
            return await ctx.send('Không có gì đang bật.')

        if 0 > volume > 100:
            return await ctx.send('Âm lượng phải từ 0 -> 100')

        ctx.voice_state.volume = volume / 100
        await ctx.send('Volume of the player set to {}%'.format(volume))	

    @slash_command(name='now',description="Hiện bài nhạc đang bật",guild_ids=for_test)
    async def _now(self, ctx: nextcord.Interaction):
        if not ctx.voice_state.current:
            return await ctx.send("Không có gì đang bật...")
        await ctx.send(embed=ctx.voice_state.current.create_embed())

    @slash_command(name='pause',description="Tạm dừng nhạc đang bật",guild_ids=for_test)
    @application_checks.has_permissions(manage_guild=True)
    async def _pause(self, ctx: nextcord.Interaction):
        if ctx.voice_state.is_playing and ctx.voice_state.voice.is_playing():
            ctx.voice_state.voice.pause()
            return await ctx.send("Đang dừng nhạc...")
        await ctx.send("Không có gì đang bật...")

    @slash_command(name='resume',description="Tiếp tục nhạc đang bật",guild_ids=for_test)
    @application_checks.has_permissions(manage_guild=True)
    async def _resume(self, ctx: nextcord.Interaction):
        if not ctx.voice_state.is_playing and ctx.voice_state.voice.is_paused():
            ctx.voice_state.voice.resume()
            await ctx.send("Đang tiếp tục nhạc...")

    @slash_command(name='stop',description="Dừng nhạc đang bật và dọn hàng chờ",guild_ids=for_test)
    @application_checks.has_permissions(manage_guild=True)
    async def _stop(self, ctx: nextcord.Interaction):
        ctx.voice_state.songs.clear()
        
        if not ctx.voice_state.voice:
            return await ctx.send('Đang không kết nối vào kênh nào.',ephemeral=True)

        await ctx.voice_state.stop()
        del self.bot.voice_states[ctx.guild.id]
        await ctx.send('Đang dừng...')

    @slash_command(name='skip',description="Thêm phiếu bầu bỏ qua nhạc,cần 3 phiếu để bỏ qua. Chủ phiên có thể bỏ qua ngay.",guild_ids=for_test)
    async def _skip(self, ctx: nextcord.Interaction):
        if not ctx.voice_state.is_playing:
            return await ctx.send('Đang không bật nhạc nào...',ephemeral=True)

        voter = ctx.user

        if voter == ctx.voice_state.current.requester:
            await ctx.send('Chủ phiên nghe đã yêu cầu bỏ qua nhạc')
            ctx.voice_state.skip()

        elif voter.id not in ctx.voice_state.skip_votes:
            ctx.voice_state.skip_votes.add(voter.id)
            total_votes = len(ctx.voice_state.skip_votes)

            if total_votes >= 3:
                await ctx.send('Đang bỏ qua nhạc, số phiếu bầu là **{}/3**'.format(total_votes))
                ctx.voice_state.skip()
            else:
                await ctx.send('Đã thêm phiếu bầu, số phiếu bầu là **{}/3**'.format(total_votes))

        else:
            await ctx.send('Bạn đã bầu để bỏ qua nhạc rồi.',ephemeral=True)

    @slash_command(name='queue',description="Hiện hàng chờ. Bạn có thể chọn trang để hiện,tối đa 10 bài/trang.",guild_ids=for_test)
    async def _queue(self, ctx: nextcord.Interaction, *, page: int = SlashOption(name="page",description="số trang",required=False,default=1)):
        if len(ctx.voice_state.songs) == 0:
            return await ctx.send('Hàng chờ trống.')

        items_per_page = 10
        pages = math.ceil(len(ctx.voice_state.songs) / items_per_page)

        start = (page - 1) * items_per_page
        end = start + items_per_page

        queue = ''
        for i, song in enumerate(ctx.voice_state.songs[start:end], start=start):
            queue += '`{0}.` [**{1.source.title}**]({1.source.url})\n'.format(i + 1, song)

        embed = (nextcord.Embed(description='**{} bài:**\n\n{}'.format(len(ctx.voice_state.songs), queue))
                 .set_footer(text='Trang {}/{}'.format(page, pages)))
        await ctx.send(embed=embed)

    @slash_command(name='shuffle',description="Xáo trộn hàng chờ",guild_ids=for_test)
    async def _shuffle(self, ctx: nextcord.Interaction):
        if len(ctx.voice_state.songs) == 0:
            return await ctx.send('Hàng chờ trống.')

        ctx.voice_state.songs.shuffle()
        await ctx.send('Đã trộn danh sách nhạc.')
    
    @slash_command(name='convert',description= 'Gửi file nhạc dưới dạng wav hoặc mp3',guild_ids=for_test)
    async def _convert(self, ctx:nextcord.Interaction, url:str = SlashOption(name="url",description="URL cần tải",required=True), format:str =  SlashOption(name="format",description="Định dạng tải", choices=['wav','mp3'])):
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': 'databases/converts/%(title)s.%(ext)s',
            'noplaylist': True,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': format,
                'preferredquality': '192',
            }],
            'quiet': True
        }
        await ctx.response.defer()
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            filename = filename.rsplit(".", 1)[0] + f'.{format}'

        song_title = info.get('title', 'Unknown')
        song_title = re.sub(r'[^\w\s-]', '', song_title).strip()
        song_title = re.sub(r'\s+', '_', song_title)
        song_title = song_title[:255-len(format)-1]

        try:
            with open(filename, 'rb') as fp:
                await ctx.followup.send(file=nextcord.File(fp, f'{song_title}.{format}'))
        except HTTPException as e:
            if e.code == 40005:
                await ctx.followup.send("File quá lớn :(")
            else:
                raise e
        os.remove(filename)


    @slash_command(name='remove',description="Bỏ một bài hát ở số thứ tự đã cho từ hàng chờ",guild_ids=for_test)
    async def _remove(self, ctx: nextcord.Interaction, index: int = SlashOption(name="index",description="Số thứ tự",required=True)):
        if len(ctx.voice_state.songs) == 0:
            return await ctx.send('Hàng chờ trống.')

        ctx.voice_state.songs.remove(index - 1)
        await ctx.send("Đang xoá bài số %d" %(index))

    @slash_command(name='loop',description="Bật lặp lại. Dùng lệnh thêm lần nữa để tắt.",guild_ids=for_test)
    async def _loop(self, ctx: nextcord.Interaction):
        if not ctx.voice_state.is_playing:
            return await ctx.send('Không có gì đang bật.')
        
        ctx.voice_state.loop = not ctx.voice_state.loop
        if(ctx.voice_state.loop == True):
            await ctx.send("Đã bật *lặp lại*")
        if(ctx.voice_state.loop == False):
            await ctx.send("Đã tắt *lặp lại*")


    @slash_command(name='play',description='Thêm bài vào hàng chờ.',guild_ids=for_test)
    async def _play(self, ctx: nextcord.Interaction, *, search: str = SlashOption(name="search",description="URL hoặc từ khoá",required=True)):
        if not ctx.voice_state.voice or not (await ctx.voice_state.is_in_channel()):
            destination = ctx.user.voice.channel
            if ctx.voice_state.voice:
                await ctx.voice_state.voice.move_to(destination)
                return await ctx.send("Đang join...")

            ctx.voice_state.voice = await destination.connect()
            await ctx.send("Đang join...")
        

        if ctx.voice_state.audio_player.done():
            ctx.voice_state.audio_player = self.bot.loop.create_task(ctx.voice_state.audio_player_task())
            await ctx.send("Đã khởi động lại bộ chơi nhạc.",ephemeral=True)

            
        async with ctx.channel.typing():
            try:
                source = await YTDLSource.create_source(ctx, search, loop=self.bot.loop)
                
            except YTDLError as e:
                await ctx.send('Đã có vấn đề khi thực hiện yêu cầu: `{}`'.format(str(e)))
            else:
                song = Song(source)

                await ctx.voice_state.songs.put(song)
                await ctx.send('Đã thêm bài {}'.format(str(source)))
                
                

    @_join.before_invoke
    @_play.before_invoke
    async def ensure_voice_state(self, ctx: nextcord.Interaction):
        if not ctx.user.voice or not ctx.user.voice.channel:
            raise commands.CommandError('Bạn chưa kết nối vào kênh voice nào.')

        if ctx.voice_client:
            if ctx.voice_client.channel != ctx.user.voice.channel:
                raise commands.CommandError('Bot đang ở kênh voice.')
            

def setup(bot):
    bot.add_cog(SMusic(bot))