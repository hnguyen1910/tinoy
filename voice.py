import nextcord
import main
import audioread
import os
from nextcord.ext import commands
import asyncio
import itertools
import random
from async_timeout import timeout
from gtts import gTTS

FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5','options': '-vn',}

class Source(nextcord.PCMVolumeTransformer):
	def __init__(self,source:nextcord.FFmpegPCMAudio,*,volume:float=1.0,ctx,inter):
		super().__init__(source, volume)
		self.requester = ctx.author or inter.user
		self.channel = ctx.channel or inter.channel
		self.type = "ctx" if ctx else "interaction"

	def __str__(self):
		return f"{self.requester} đã dùng lệnh voice trong kênh {self.channel}"

	@classmethod
	def create_random_source(cls,ctx):
		import os
		file = random.choice(os.listdir("audio/"))
		source = nextcord.FFmpegPCMAudio(f"audio/{file}")
		return cls(source,ctx=ctx)

	@classmethod
	def create_source_from_file(cls,ctx,file_path):
		source = nextcord.FFmpegPCMAudio(file_path)
		return cls(ctx,source)

class Song:
	def __init__(self,source:Source):
		self.requester = source.requester
		self._ctx = source._ctx
		self.source = source

class SongQueue(asyncio.Queue):
	def __getitem__(self,item):
		if isinstance(item, slice):
			return list(itertools.islice(self._queue, item.start, item.stop, item.step))
		else:
			return self._queue[item]

	def __len__(self):
		return self.qsize()

	def __iter__(self):
		return self._queue.__iter__()

	def clear(self):
		self._queue.clear()

	def shuffle(self):
		random.shuffle(self._queue)

	def remove(self,index:int):
		del self._queue[index]

class BotVoices:
	
	def __init__(self,bot:main.Tinoy,ctx):
		self.bot = bot
		self._ctx = ctx
		self.current = None
		self.voice = None
		self.next = asyncio.Event()
		self.songs = SongQueue()
		self._loop = False
		self._volume = 1.0
		self.skip_votes = set()
		self.audio_player = bot.loop.create_task(self.audio_player_task())

	def __del__(self):
		self.audio_player.cancel()

	@property
	def loop(self):
		return self._loop

	@loop.setter
	def loop(self,value:bool):
		self._loop = value

	@property
	def volume(self):
		return self._volume

	@volume.setter
	def volume(self,value:float):
		self._volume = value

	@property
	def is_playing(self):
		return self.current and self.voice

	def play_next_song(self,error=None):
		if error is not None:
			import errors as ex
			raise ex.VoiceError(error)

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
			await self.next.wait()

class Voice(commands.Cog):
	def __init__(self,bot:main.Tinoy):
		self.bot = bot
		self.bot_voices = {}

	def get_bot_voice(self,ctx):
		voice = self.bot_voices.get(ctx.guild.id)
		if not voice:
			voice = BotVoices(self.bot,ctx)
			self.bot_voices[ctx.guild.id] = voice
		return voice

	def cog_check(self,ctx):
		if not ctx.guild:
			raise commands.NoPrivateMessage("Lệnh này không dùng được trong tin nhắn trực tiếp")
		return True

	def cog_unload(self):
		for voices in self.bot_voices.values():
			self.bot.loop.create_task(voices.stop())

	async def cog_command_error(self,ctx,error):
		await ctx.send(f"Đã có lỗi xảy ra: {error}")

	async def cog_before_invoke(self,ctx):
		ctx.voice = self.get_bot_voice(ctx)

	@commands.command()
	async def join(self,ctx):
		if not ctx.voice.voice:
			ctx.voice.voice = await ctx.author.voice.channel.connect()
			await ctx.send(f"Đã vào kênh #{ctx.author.voice.channel}")

	@commands.command()
	async def play_test(self,ctx):
		if not ctx.voice.voice:
			await ctx.invoke(self.join)
		source = Source.create_random_source(ctx)
		song = Song(source)
		try:
			await ctx.voice.songs.put(song)
		except Exception as e:
			await ctx.send(e)
		await ctx.send("Tesstttt")

	@commands.command(name="volume")
	async def _volume(self,ctx,volume:int):
		if not ctx.voice.is_playing:
			await ctx.send("Không có âm thanh nào được bật cả")
			return
		if 0 > volume > 100:
			await ctx.send("Âm lượng phải là số từ 0 đến 100")
			return
		ctx.voice.volume = volume / 100
		await ctx.send("Âm lượng hiện tại đã được chỉnh thành {}%".format(volume))

	@commands.command()
	async def skip(self,ctx):
		if not ctx.voice.is_playing:
			await ctx.send("Không có gì đang phát cả")
			return
		voter = ctx.author
		if voter == ctx.voice.current.requester:
			await ctx.message.add_reaction("⏭")
			ctx.voice.skip()
			return
		elif voter.id not in ctx.voice.skip_votes:
			ctx.voice.skip_votes.add(voter.id)
			if len(ctx.voice.skip_votes) >= 3:
				await ctx.message.add_reaction("⏭")
				ctx.voice.skip()
			else:
				await ctx.message.add_reaction("➕")
				await ctx.send("Đã thêm lượt bầu,hiện tại lượt bầu là {}/3".format(len(ctx.voice.skip_voices)))

	@commands.command()
	async def pause(self,ctx):
		if not ctx.voice.is_playing and ctx.voice.voice.is_playing():
			ctx.voice.voice.pause()
			await ctx.message.add_reaction("⏯")
		else:
			await ctx.send("Khoan đã,từ từ!Đài phát đã dừng sẵn rồi mà :)?")

	@commands.command()
	async def resume(self,ctx):
		if not ctx.voice.is_playing and ctx.voice.voice.is_paused():
			ctx.voice.voice.resume()
			await ctx.message.add_reaction("⏯")
		else:
			await ctx.send("Có gì đấy sai sai,đài phát có dừng đâu mà bật tiếp :)))")

	@commands.command()
	async def stop(self,ctx):
		ctx.voice.songs.clear()
		if ctx.voice.is_playing:
			ctx.voice.voice.stop()
		await ctx.send("Đã dừng và dọn danh sách đài")

	@commands.command()
	async def leave(self,ctx):
		if not ctx.voice.voice:
			await ctx.send("Bạn phải vào kênh nào đó để dùng lệnh này")
			return
		await ctx.invoke(self.stop)
		await ctx.voice.stop()
		del self.bot_voices[ctx.guild.id]
			
	@commands.command()
	@commands.cooldown(1,5,commands.BucketType.user)
	async def tts(self,ctx,*,text):
		authorid = ctx.author.id
		if not ctx.voice.voice:
			await ctx.invoke(self.join)
			return
		if ctx.voice_state.is_playing:
			await ctx.send("Hãy chờ tui nói xong cái kia đã")
			return
		audio = gTTS(text,lang="vi",lang_check=True)
		audio.save(f"databases/tts/tts-{authorid}.mp3")
		source = Source.create_source_from_file(ctx, f"databases/tts/tts-{authorid}.mp3")
		song = Song(source)
		await ctx.voice.songs.put(song)
		with audioread.audio_open(f"databases/tts/tts-{authorid}.mp3") as f:
			duration = f.duration
			await asyncio.sleep(duration)
			os.unlink(f"databases/tts/tts-{authorid}.mp3")
			
	@commands.command()
	async def playaudio(self,ctx,audioname=None):
		if audioname is None:
			a_list = []
			for file in os.listdir("audio/"):
				file= str(file)
				a_list.append(file[:-4])
			await ctx.send("Các file audio hiện có: `{}`".format("`,`".join(a_list)))
			return
		if not ctx.voice.voice:
			await ctx.invoke(self.join)
		for file in os.listdir("audio/"):
			if file[:-4] == audioname:
				source = Source.create_source_from_file(ctx,f"audio/{file}")
				song = Song(source)
				await ctx.voice.songs.put(song)

	@join.before_invoke
	@playaudio.before_invoke
	@tts.before_invoke
	@play_test.before_invoke
	async def check_before(self,ctx):
		if not ctx.author.voice or not ctx.author.voice.channel:
			raise commands.CommandError('Bạn chưa kết nối vào kênh đàm thoại nào cả.')
		if ctx.voice_client:
			if ctx.voice_client.channel != ctx.author.voice.channel:
				raise commands.CommandError('Bot đang ở trong một kênh đàm thoại khác rồi')

def setup(bot):
	pass
#	bot.add_cog(Voice(bot))