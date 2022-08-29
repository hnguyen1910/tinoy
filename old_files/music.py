import nextcord
import asyncio
import functools
import itertools
import math
import random
import os
import audioread
import nextcord as discord
import youtube_dl
from async_timeout import timeout
from nextcord.ext import commands
from gtts import gTTS
from asyncio import sleep

youtube_dl.utils.bug_reports_message = lambda: ''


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

    ytdl = youtube_dl.YoutubeDL(YTDL_OPTIONS)

    def __init__(self, ctx: commands.Context, source: discord.FFmpegPCMAudio, *, data: dict, volume: float = 0.5):
        super().__init__(source, volume)

        self.requester = ctx.author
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
    async def create_source(cls, ctx: commands.Context, search: str, *, loop: asyncio.BaseEventLoop = None):
        loop = loop or asyncio.get_event_loop()

        partial = functools.partial(cls.ytdl.extract_info, search, download=False, process=False)
        data = await loop.run_in_executor(None, partial)

        if data is None:
            raise YTDLError('Không tìm được gì từ `{}`'.format(search))

        if 'entries' not in data:
            process_info = data
        else:
            process_info = None
            for entry in data['entries']:
                if entry:
                    process_info = entry
                    break

            if process_info is None:
                raise YTDLError('Không thể tìm được gì từ `{}`'.format(search))

        webpage_url = process_info['webpage_url']
        partial = functools.partial(cls.ytdl.extract_info, webpage_url, download=False)
        processed_info = await loop.run_in_executor(None, partial)

        if processed_info is None:
            raise YTDLError('Không thể quét `{}`'.format(webpage_url))

        if 'entries' not in processed_info:
            info = processed_info
        else:
            info = None
            while info is None:
                try:
                    info = processed_info['entries'].pop(0)
                except IndexError:
                    raise YTDLError('Không thể nhận được gì từ`{}`'.format(webpage_url))

        return cls(ctx, discord.FFmpegPCMAudio(info['url'], **cls.FFMPEG_OPTIONS), data=info)

    @staticmethod
    def parse_duration(duration: int):
        minutes, seconds = divmod(duration, 60)
        hours, minutes = divmod(minutes, 60)
        days, hours = divmod(hours, 24)

        duration = []
        if days > 0:
            duration.append('{} ngày'.format(days))
        if hours > 0:
            duration.append('{} giờ'.format(hours))
        if minutes > 0:
            duration.append('{} phút'.format(minutes))
        if seconds > 0:
            duration.append('{} giây'.format(seconds))

        return ', '.join(duration)
			



class Song:
    __slots__ = ('source', 'requester')

    def __init__(self, source: YTDLSource):
        self.source = source
        self.requester = source.requester

    def create_embed(self):
        embed = (discord.Embed(title='Đang bật...',
                               description='```css\n{0.source.title}\n```'.format(self),
                               color=discord.Color.blurple())
                 .add_field(name='Thời lượng', value=self.source.duration)
                 .add_field(name='Yêu cầu bởi', value=self.requester.mention)
                 .add_field(name='Người đăng', value='[{0.source.uploader}]({0.source.uploader_url})'.format(self))
                 .add_field(name='URL', value='[Bấm vào]({0.source.url})'.format(self))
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
    def __init__(self, bot: commands.Bot, ctx: commands.Context):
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

    def play_next_song(self,error=None):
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


class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.voice_states = {}

    def get_voice_state(self, ctx: commands.Context):
        state = self.voice_states.get(ctx.guild.id)
        if not state:
            state = VoiceState(self.bot, ctx)
            self.voice_states[ctx.guild.id] = state

        return state

    def cog_unload(self):
        for state in self.voice_states.values():
            self.bot.loop.create_task(state.stop())

    def cog_check(self, ctx: commands.Context):
        if not ctx.guild:
            raise commands.NoPrivateMessage('Lệnh này không dùng được trong DM.')

        return True

    async def cog_before_invoke(self, ctx: commands.Context):
        ctx.voice_state = self.get_voice_state(ctx)

    async def cog_command_error(self, ctx: commands.Context, error: commands.CommandError):
        await ctx.send('Một lỗi đã xảy ra: {}'.format(str(error)))

    @commands.command(name='join', invoke_without_subcommand=True)
    async def _join(self, ctx: commands.Context):
        destination = ctx.author.voice.channel
        if ctx.voice_state.voice:
            await ctx.voice_state.voice.move_to(destination)
            await ctx.send("Đã chuyển đến kênh của bạn")		
            return

        ctx.voice_state.voice = await destination.connect()
        await ctx.send("Đã vào kênh của bạn")


    @commands.command(name='leave', aliases=['disconnect'])
    async def _leave(self, ctx: commands.Context):
        if not ctx.voice_state.voice:
            return await ctx.send('Bạn phải vào kênh nào đó.')

        await ctx.voice_state.stop()
        del self.voice_states[ctx.guild.id]
        await ctx.send("Đã rời khỏi kênh!")

    @commands.command(name='volume')
    async def _volume(self, ctx: commands.Context, *, volume: int):

        if not ctx.voice_state.is_playing:
            return await ctx.send('Không có bài hát nào đang bật lúc này cả.')

        if 0 > volume > 100:
            return await ctx.send('Âm lượng phải từ 0 > 100')

        ctx.voice_state.volume = volume / 100
        await ctx.send('Âm lượng đã được cài đặt thành {}%'.format(volume))

    @commands.command(name='now', aliases=['current', 'playing'])
    async def _now(self, ctx: commands.Context):
        await ctx.send(embed=ctx.voice_state.current.create_embed())

    @commands.command(name='pause')
    async def _pause(self, ctx: commands.Context):

        if not ctx.voice_state.is_playing and ctx.voice_state.voice.is_playing():
            ctx.voice_state.voice.pause()
            await ctx.message.add_reaction('⏯')

    @commands.command(name='resume')
    @commands.has_permissions(manage_guild=True)
    async def _resume(self, ctx: commands.Context):
        if not ctx.voice_state.is_playing and ctx.voice_state.voice.is_paused():
            ctx.voice_state.voice.resume()
            await ctx.message.add_reaction('⏯')

    @commands.command(name='stop')
    @commands.has_permissions(manage_guild=True)
    async def _stop(self, ctx: commands.Context):
        ctx.voice_state.songs.clear()
        await ctx.send("Đã dừng lại")

        if not ctx.voice_state.is_playing:
            ctx.voice_state.voice.stop()
            await ctx.message.add_reaction('⏹')

    @commands.command(name='skip')
    async def _skip(self, ctx: commands.Context):
        if not ctx.voice_state.is_playing:
            return await ctx.send('Không có bài nào hiện đang bật cả!')

        voter = ctx.message.author
        if voter == ctx.voice_state.current.requester:
            await ctx.message.add_reaction('⏭')
            ctx.voice_state.skip()

        elif voter.id not in ctx.voice_state.skip_votes:
            ctx.voice_state.skip_votes.add(voter.id)
            total_votes = len(ctx.voice_state.skip_votes)

            if total_votes >= 3:
                await ctx.message.add_reaction('⏭')
                ctx.voice_state.skip()
            else:
                await ctx.send('Đã thêm lượt bầu chọn.Hiện tại có **{}/3**'.format(total_votes))

        else:
            await ctx.send('Bạn đã bầu chọn sẵn rồi.')

    @commands.command(name='queue')
    async def _queue(self, ctx: commands.Context, *, page: int = 1):

        if len(ctx.voice_state.songs) == 0:
            return await ctx.send('Danh sách nhạc trống.')

        items_per_page = 10
        pages = math.ceil(len(ctx.voice_state.songs) / items_per_page)

        start = (page - 1) * items_per_page
        end = start + items_per_page

        queue = ''
        for i, song in enumerate(ctx.voice_state.songs[start:end], start=start):
            queue += '`{0}.` [**{1.source.title}**]({1.source.url})\n'.format(i + 1, song)

        embed = (discord.Embed(description='**{} bài hát:**\n\n{}'.format(len(ctx.voice_state.songs), queue))
                 .set_footer(text='Trang {}/{}'.format(page, pages)))
        await ctx.send(embed=embed)

    @commands.command(name='shuffle')
    async def _shuffle(self, ctx: commands.Context):


        if len(ctx.voice_state.songs) == 0:
            return await ctx.send('Danh sách nhạc trống.')

        ctx.voice_state.songs.shuffle()
        await ctx.message.add_reaction('✅')

    @commands.command(name='remove')
    async def _remove(self, ctx: commands.Context, index: int):


        if len(ctx.voice_state.songs) == 0:
            return await ctx.send('Khoan đã...Có gì trong danh sách nhạc đâu :/')

        ctx.voice_state.songs.remove(index - 1)
        await ctx.message.add_reaction('✅')

    @commands.command(name='loop')
    async def _loop(self, ctx: commands.Context):

        if not ctx.voice_state.is_playing:
            return await ctx.send('Chả có nhạc nào đang được bật cả.')
        ctx.voice_state.loop = not ctx.voice_state.loop
        await ctx.message.add_reaction('✅')

    @commands.command(name='play')
    async def _play(self, ctx: commands.Context, *, search: str):


        if not ctx.voice_state.voice:
            await ctx.invoke(self._join)

        async with ctx.typing():
            try:
                source = await YTDLSource.create_source(ctx, search, loop=self.bot.loop)
            except YTDLError as e:
                await ctx.send('Một lỗi đã xảy ra trong khi đang xử lý :  {}'.format(str(e)))
            else:
                song = Song(source)

                await ctx.voice_state.songs.put(song)
                await ctx.send('Đã thêm bài {} vào danh sách nhạc!'.format(str(source)))

    @commands.command()
    @commands.cooldown(1,5,commands.BucketType.user)
    async def tts(self,ctx,*,text):
        authorid = ctx.author.id
        if not ctx.voice_state.voice:
            await ctx.invoke(self._join)
        if ctx.voice_state.is_playing:
            return await ctx.send("Hãy chờ tui nói xong cái kia đã")
        try:
            audio = gTTS(text,lang="vi",lang_check=True)		
        except ValueError as e:
            return await ctx.send(f"Ngôn ngữ bạn vừa nhập không hợp lệ! | {e}")
        audio.save(f"tts-{authorid}.mp3")
        source = nextcord.PCMVolumeTransformer(nextcord.FFmpegPCMAudio(f"tts-{authorid}.mp3"))
        ctx.voice_client.play(source)
        with audioread.audio_open(f"tts-{authorid}.mp3") as f:
            duration = f.duration
        await sleep(duration)
        os.unlink(f"tts-{authorid}.mp3")

    @commands.command()
    async def playaudio(self,ctx,audioname=None):
        if audioname is None:
            a_list = []
            for file in os.listdir("audio/"):
                file= str(file)
                a_list.append(file[:-4])
            await ctx.send("Các file audio hiện có: `{}`".format("`,`".join(a_list)))
            return
        if not ctx.voice_state.voice:
            await ctx.invoke(self._join)

        for file in os.listdir("audio/"):
            if file[:-4] == audioname:
                source = nextcord.PCMVolumeTransformer(nextcord.FFmpegPCMAudio(f"audio/{file}"))
                ctx.voice_client.play(source)
				
	@nextcord.slash_command(guild_ids=for_test)
	async def join(self,inter):
		bot_voice = self.get_bot_voice(inter)
		await self.check_before(inter)
		if not bot_voice.voice:
			bot_voice.voice = await inter.user.voice.channel.connect()
			await inter.send(f"Đã vào kênh #{inter.user.voice.channel}")

	@nextcord.slash_command(guild_ids=for_test)
	async def play_test(self,inter):
		bot_voice = self.get_bot_voice(inter)
		await self.check_before(inter)
		if not bot_voice.voice:
			await self.join(inter)
		source = Source.create_random_source(inter)
		song = Song(source)
		try:
			await bot_voice.songs.put(song)
		except Exception as e:
			await inter.send(e)
		await inter.send("Tesstttt")

	@nextcord.slash_command(name="volume",guild_ids=for_test)
	async def _volume(self,inter,volume:int):
		bot_voice = self.get_bot_voice(inter)
		if not bot_voice.is_playing:
			await inter.send("Không có âm thanh nào được bật cả")
			return
		if 0 > volume > 100:
			await inter.send("Âm lượng phải là số từ 0 đến 100")
			return
		bot_voice.volume = volume / 100
		await inter.send("Âm lượng hiện tại đã được chỉnh thành {}%".format(volume))

	@nextcord.slash_command(guild_ids=for_test)
	async def skip(self,inter):
		bot_voice = self.get_bot_voice(inter)
		if not bot_voice.is_playing:
			await inter.send("Không có gì đang phát cả")
			return
		voter = inter.user
		if voter == bot_voice.current.requester:
			await inter.send("Đã bỏ qua!")
			bot_voice.skip()
			return
		elif voter.id not in bot_voice.skip_votes:
			bot_voice.skip_votes.add(voter.id)
			if len(bot_voice.skip_votes) >= 3:
				await inter.send("Đã bỏ qua!")
				bot_voice.skip()
			else:
				await inter.send("Đã thêm lượt bầu,hiện tại lượt bầu là {}/3".format(len(bot_voice.skip_voices)))
				
	@nextcord.slash_command(guild_ids=for_test)
	async def tts(self,inter,text:str):
		await self.check_before(inter)
		bot_voice = self.get_bot_voice(inter)
		authorid = inter.user.id
		if not bot_voice.voice:
			bot_voice.voice = await inter.user.voice.channel.connect()
			await inter.send(f"Đã vào kênh #{inter.user.voice.channel}")
		if bot_voice.voice.is_playing():
			await inter.send("Hình như đang phát thứ gì khác rồi!")
			return
		from gtts import gTTS
		import audioread
		audio = gTTS(text,lang="vi",lang_check=True)
		audio.save(f"databases/tts/tts-{authorid}.mp3")
		source = Source.create_source_from_file(inter, f"databases/tts/tts-{authorid}.mp3")
		song = Song(source)
		await bot_voice.songs.put(song)
		await inter.send("Đang phát TTS")
		with audioread.audio_open(f"databases/tts/tts-{authorid}.mp3") as f:
			duration = f.duration
			await asyncio.sleep(duration)
			os.unlink(f"databases/tts/tts-{authorid}.mp3")


			
	@nextcord.slash_command(guild_ids=for_test)
	async def playaudio(self,inter,audioname:str=SlashOption(name="file",description="Chọn file để bật",choices=get_file(),required=True)):
		await self.check_before(inter)
		bot_voice = self.get_bot_voice(inter)
		if not bot_voice.voice:
			bot_voice.voice = await inter.user.voice.channel.connect()
			await inter.send(f"Đã vào kênh #{inter.user.voice.channel}")
		if bot_voice.voice.is_playing():
			await inter.send("Hình như đang phát thứ gì khác rồi!")
			return
		for file in os.listdir("audio/"):
			if file[:-4] == audioname:
				source = Source.create_source_from_file(inter,f"audio/{file}")
				song = Song(source)
				await bot_voice.songs.put(song)
				await inter.send(f"Đang phát {file[:-4]}")

			
	async def check_before(self,ctx):
		if not ctx.user.voice or not ctx.user.voice.channel:
			await ctx.send('Bạn chưa kết nối vào kênh đàm thoại nào cả.')
		if ctx.guild.voice_client:
			if ctx.guild.voice_client.channel != ctx.user.voice.channel:
				await ctx.send('Bot đang ở trong một kênh đàm thoại khác')
				
	
    @_join.before_invoke
    @_play.before_invoke
    @tts.before_invoke
    @playaudio.before_invoke
    async def ensure_voice_state(self, ctx: commands.Context):
        if not ctx.author.voice or not ctx.author.voice.channel:
            raise commands.CommandError('Bạn chưa kết nối vào kênh đàm thoại nào cả.')

        if ctx.voice_client:
            if ctx.voice_client.channel != ctx.author.voice.channel:
                raise commands.CommandError('Bot đang ở trong một kênh đàm thoại khác rồi.')
						

def setup(bot):
	pass
#	bot.add_cog(Music(bot))
