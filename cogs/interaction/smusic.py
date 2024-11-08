import re
import os
import asyncio
import functools
import itertools
import math
import random
import nextcord
import yt_dlp
from src import Tinoy
from utils import get_file_size
from async_timeout import timeout
from nextcord.ext import commands,application_checks
from nextcord import HTTPException,Interaction,slash_command,SlashOption,ApplicationError
from typing import Literal,Union

# Silence useless bug reports messages
yt_dlp.utils.bug_reports_message = lambda: ''


class VoiceError(Exception):
    pass


class YTDLError(Exception):
    pass
    

class SlashError(ApplicationError):
    def __init__(self,interaction:Interaction,message,*args,**kwargs):
        super().__init__(self,message,*args,**kwargs)
        if not interaction.response.is_done():
            interaction.send(message)
        else:
            interaction.followup.send(message)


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

    def __init__(self, ctx: Interaction, source: nextcord.FFmpegPCMAudio, *, data: dict, volume: float = 0.5):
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
    async def create_source(cls, ctx: Interaction, search: str, *, loop: asyncio.BaseEventLoop = None):
        loop = loop or asyncio.get_event_loop()

        partial = functools.partial(cls.ytdl.extract_info, search, download=False, process=False)
        data = await loop.run_in_executor(None, partial)

        if data is None:
            raise YTDLError('Không tìm thấy gì khớp với `{}`'.format(search))

        if 'entries' not in data:
            process_info = data
        else:
            process_info = None
            for entry in data['entries']:
                if entry:
                    process_info = entry
                    break

            if process_info is None:
                raise YTDLError('Không tìm thấy gì khớp với `{}`'.format(search))

        webpage_url = process_info['webpage_url']
        partial = functools.partial(cls.ytdl.extract_info, webpage_url, download=False)
        processed_info = await loop.run_in_executor(None, partial)

        if processed_info is None:
            raise YTDLError('Không thể tải `{}`'.format(webpage_url))

        if 'entries' not in processed_info:
            info = processed_info
        else:
            info = None
            while info is None:
                try:
                    info = processed_info['entries'].pop(0)
                except IndexError:
                    raise YTDLError('Không thấy gì khớp với `{}`'.format(webpage_url))

        return cls(ctx, nextcord.FFmpegPCMAudio(info['url'], **cls.FFMPEG_OPTIONS), data=info)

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

        return ', '.join(duration)


class Song:
    __slots__ = ('source', 'requester')

    def __init__(self, source: YTDLSource):
        self.source = source
        self.requester = source.requester

    def create_embed(self):
        embed = (nextcord.Embed(title='Đang bật...',
                               description='```css\n{0.source.title}\n```'.format(self),
                               color=nextcord.Color.blurple())
                 .add_field(name='Thời lượng', value=self.source.duration)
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
    def __init__(self, bot: Tinoy, ctx: Interaction):
        self.bot = bot
        self._ctx = ctx

        self.current = None
        self.voice = None
        self.next = asyncio.Event()
        self.songs = SongQueue()

        self._loop = False
        self._volume = 0.5
        self.skip_votes = set()

        self.audio_player = bot.loop.create_task(self.audio_player_task())

    def __del__(self):
        self.audio_player.cancel()

    @property
    def loop(self):
        return self._loop

    @loop.setter
    def loop(self, value: bool):
        self._loop = value

    @property
    def volume(self):
        return self._volume

    @volume.setter
    def volume(self, value: float):
        self._volume = value

    @property
    def is_playing(self):
        return self.voice and self.current

    async def audio_player_task(self):
        while True:
            self.next.clear()

            if not self.loop:
                try:
                    async with timeout(180):
                        self.current = await self.songs.get()
                except asyncio.TimeoutError:
                    self.bot.loop.create_task(self.stop())
                    return

            self.current.source.volume = self._volume
            self.voice.play(self.current.source, after=self.play_next_song)
            await self.current.source.channel.send(embed=self.current.create_embed())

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
            await self.voice.disconnect()
            self.voice = None


class SMusic(commands.Cog,description="Lệnh về nhạc"):
    def __init__(self, bot: Tinoy):
        self.bot = bot
        self.bot.voice_states = {}

    def get_voice_state(self, ctx: Interaction):
        state = self.bot.voice_states.get(ctx.guild.id)
        if not state:
            state = VoiceState(self.bot, ctx)
            self.bot.voice_states[ctx.guild.id] = state

        return state

    def cog_unload(self):
        for state in self.bot.voice_states.values():
            self.bot.loop.create_task(state.stop())

    def cog_application_command_check(self, ctx: Interaction):
        if not ctx.guild:
            raise application_checks.ApplicationNoPrivateMessage('Lệnh này không được dùng trong DM.')

        return True
    
    async def cog_application_command_after_invoke(self,ctx: Interaction):
        if not ctx.response.is_done():
            await ctx.send("Đã có lỗi hoặc đã hoàn thành yêu cầu.")

    @slash_command(name='join')
    async def _join(self, ctx: Interaction):
        """Tham gia vào kênh voice."""

        voice_state = self.get_voice_state(ctx)
        destination = ctx.user.voice.channel
        if voice_state.voice:
            await voice_state.voice.move_to(destination)
            await ctx.send("Đã join!")
            return

        voice_state.voice = await destination.connect()
        await ctx.send("Đã join!")

    @slash_command(name='summon')
    @application_checks.has_permissions(manage_guild=True)
    async def _summon(self, ctx: Interaction,
                      channel: Union[nextcord.VoiceChannel,None] = SlashOption(name='channel',description="Kênh để bot vào",required=False,default=None)):
        """Triệu hồi bot vào kênh đã cho hoặc kênh của bạn."""

        if not channel and not ctx.user.voice:
            raise VoiceError('Bạn phải kết nối vào một kênh voice hoặc chỉ định một kênh.')

        voice_state = self.get_voice_state(ctx)
        destination = channel or ctx.user.voice.channel
        if voice_state.voice:
            await voice_state.voice.move_to(destination)
            await ctx.send(f"Đã vào kênh {destination.name}")
            return
        
        voice_state.voice = await destination.connect()
        await ctx.send(f"Đã vào kênh {destination.name}")

    @slash_command(name='leave')
    @application_checks.has_permissions(manage_guild=True)
    async def _leave(self, ctx: Interaction):
        """Dọn dẹp hàng chờ và rời kênh voice."""

        voice_state = self.get_voice_state(ctx)
        if not voice_state.voice:
            return await ctx.send('Đang không kết nối vào kênh voice nào.')

        await voice_state.stop()
        del self.bot.voice_states[ctx.guild.id]
        await ctx.send("Đã rời kênh")

    @slash_command(name='volume')
    async def _volume(self, ctx: Interaction, volume: int = SlashOption(name="volume",description="Âm lượng",default=5)):
        """Chỉnh âm lượng của bộ nghe nhạc."""

        voice_state = self.get_voice_state(ctx)
        if not voice_state.is_playing:
            return await ctx.send('Hiện không có gì đang bật.')

        if 0 > volume > 100:
            return await ctx.send('Âm lượng phải từ 0 -> 100')

        voice_state.volume = volume / 100
        await ctx.send('Âm lượng của bộ nghe nhạc hiện là {}%'.format(volume))

    @slash_command(name='now')
    async def _now(self, ctx: Interaction):
        """Hiện bài hát hiện đang bật."""

        voice_state = self.get_voice_state(ctx)
        await ctx.send(embed=voice_state.current.create_embed())

    @slash_command(name='pause')
    @application_checks.has_permissions(manage_guild=True)
    async def _pause(self, ctx: Interaction):
        """Tạm dừng bài hát đang bật."""

        voice_state = self.get_voice_state(ctx)
        if not voice_state.is_playing and voice_state.voice.is_playing():
            voice_state.voice.pause()
            await ctx.send("Đã tạm dừng bài hát")

    @slash_command(name='resume')
    @application_checks.has_permissions(manage_guild=True)
    async def _resume(self, ctx: Interaction):
        """Tiếp tục bài hát đang tạm dừng."""

        voice_state = self.get_voice_state(ctx)
        if not voice_state.is_playing and voice_state.voice.is_paused():
            voice_state.voice.resume()
            await ctx.send("Đã tiếp tục bài hát")

    @slash_command(name='stop')
    @application_checks.has_permissions(manage_guild=True)
    async def _stop(self, ctx: Interaction):
        """Dừng bật nhạc và dọn dẹp hàng chờ."""

        voice_state = self.get_voice_state(ctx)
        voice_state.songs.clear()

        if not voice_state.is_playing:
            voice_state.voice.stop()
            await ctx.send("Đã dừng nhạc")

    @slash_command(name='skip')
    async def _skip(self, ctx: Interaction):
        """Bầu để bỏ qua bài hát,cần 3 phiếu để thực hiện. Người yêu cầu có thể trực tiếp bỏ qua."""

        voice_state = self.get_voice_state(ctx)
        if not voice_state.is_playing:
            return await ctx.send('Đang không bật gì cả...')

        voter = ctx.message.author
        if voter == voice_state.current.requester:
            await ctx.send("Đã bỏ qua bài hát")
            voice_state.skip()

        elif voter.id not in voice_state.skip_votes:
            voice_state.skip_votes.add(voter.id)
            total_votes = len(voice_state.skip_votes)

            if total_votes >= 3:
                await ctx.send("Đã bỏ qua bài hát")
                voice_state.skip()
            else:
                await ctx.send('Đã thêm phiếu bầu,hiện là **{}/3**'.format(total_votes))

        else:
            await ctx.send('Bạn đã bỏ phiếu bầu rồi')

    @slash_command(name='queue')
    async def _queue(self, ctx: Interaction,page: int = SlashOption(name='page',description='Số trang',required=False,default=1)):
        """Hiện hàng chờ,tối đa 10 bài/trang. Bạn có thể chỉ định trang để hiện."""

        voice_state = self.get_voice_state(ctx)
        if len(voice_state.songs) == 0:
            return await ctx.send('Hàng chờ trống.')

        items_per_page = 10
        pages = math.ceil(len(voice_state.songs) / items_per_page)

        start = (page - 1) * items_per_page
        end = start + items_per_page

        queue = ''
        for i, song in enumerate(voice_state.songs[start:end], start=start):
            queue += '`{0}.` [**{1.source.title}**]({1.source.url})\n'.format(i + 1, song)

        embed = (nextcord.Embed(description='**{} bài hát:**\n\n{}'.format(len(voice_state.songs), queue))
                 .set_footer(text='Trang {}/{}'.format(page, pages)))
        await ctx.send(embed=embed)

    @slash_command(name='shuffle')
    async def _shuffle(self, ctx: Interaction):
        """Xáo trộn hàng chờ."""

        voice_state = self.get_voice_state(ctx)
        if len(voice_state.songs) == 0:
            return await ctx.send('Hàng chờ trống.')

        voice_state.songs.shuffle()
        await ctx.send("Đã xáo trộn hàng chờ")

    @slash_command(name='remove')
    async def _remove(self, ctx: Interaction, index: int):
        """Bỏ bài hát khỏi hàng chờ ở số thứ tự đã chỉ định."""

        voice_state = self.get_voice_state(ctx)
        if len(voice_state.songs) == 0:
            return await ctx.send('Hàng chờ trống.')

        voice_state.songs.remove(index - 1)
        await ctx.send("Đã bỏ bài hát khỏi hàng chờ")

    @slash_command(name='loop')
    async def _loop(self, ctx: Interaction):
        """Lặp lại/Ngưng lặp lại bài đang bật."""

        voice_state = self.get_voice_state(ctx)
        if not voice_state.is_playing:
            return await ctx.send('Không có gì đang bật.')

        # Inverse boolean value to loop and unloop.
        voice_state.loop = not voice_state.loop
        state = "bật" if voice_state.loop == True else "tắt"
        await ctx.send(f"Đã {state} lặp lại")

    @slash_command(name='play')
    async def _play(self, ctx: Interaction,search: str = SlashOption(name='url_or_keyword',description="URL hoặc từ khoá")):
        """Thêm bài hát vào hàng chờ."""

        voice_state = self.get_voice_state(ctx)
        if not voice_state.voice:
            destination = ctx.user.voice.channel
            voice_state.voice = await destination.connect()

        await ctx.response.defer()
        try:
            source = await YTDLSource.create_source(ctx, search, loop=self.bot.loop)
        except YTDLError as e:
            await ctx.followup.send('Đã có lỗi khi xử lí yêu cầu: {}'.format(str(e)))
        else:
            song = Song(source)

            await voice_state.songs.put(song)
            await ctx.followup.send('Đã thêm vào hàng chờ {}'.format(str(source)))

    @slash_command(name='convert',description= 'Gửi file nhạc dưới dạng wav hoặc mp3')
    async def _convert(self, ctx:Interaction, 
                       url:str = SlashOption(name='url',description="URL để tải"), 
                       format:Literal["wav","mp3"] = SlashOption(name='format',description='Định dạng tải về',default='mp3')):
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
                await ctx.send(file=nextcord.File(fp, f'{song_title}.{format}'))
        except HTTPException as e:
            os.remove(filename)
            if e.code == 40005:
                size = get_file_size(filename)
                await ctx.send("File quá lớn :( | {}".format(size))
            else:
                raise e


    @_join.before_invoke
    @_play.before_invoke
    async def ensure_voice_state(interaction: Interaction):
        if not interaction.user.voice or not interaction.user.voice.channel:
            raise SlashError(interaction=interaction,message='Bạn chưa kết nối vào kênh voice nào.')

        if interaction.guild.voice_client:
            if interaction.guild.voice_client.channel != interaction.user.voice.channel:
                raise SlashError(interaction=interaction,message='Bot đang ở trong kênh voice.')

            

def setup(bot):
    # bot.add_cog(SMusic(bot))
    pass