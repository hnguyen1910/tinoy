import nextcord
import itertools
import main
import random
import asyncio
import os
from nextcord.ext import commands
from async_timeout import timeout
from nextcord import SlashOption

def get_file():
		a_list = []
		for file in os.listdir("audio/"):
			file= str(file)
			a_list.append(file[:-4])
		return a_list

class Source(nextcord.PCMVolumeTransformer):
	def __init__(self,interaction:nextcord.Interaction,source:nextcord.FFmpegPCMAudio,*,volume:float=1.0):
		super().__init__(source, volume)
		self.requester = interaction.user
		self.channel = interaction.channel
		self._inter = interaction

	def __str__(self):
		return f"{self.requester} đã dùng lệnh voice trong kênh {self.channel}"

	@classmethod
	def create_random_source(cls,interaction):
		import os
		file = random.choice(os.listdir("audio/"))
		source = nextcord.FFmpegPCMAudio(f"audio/{file}")
		return cls(interaction,source)

	@classmethod
	def create_source_from_file(cls,interaction,file_path):
		source = nextcord.FFmpegPCMAudio(file_path)
		return cls(interaction,source)

class Song:
	def __init__(self,source:Source):
		self.requester = source.requester
		self._inter = source._inter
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
	
	def __init__(self,bot:main.Tinoy,interaction:nextcord.Interaction):
		self.bot = bot
		self._inter = interaction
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

class Voice_Slash(commands.Cog):
	def __init__(self,bot:main.Tinoy):
		self.bot = bot
		self.bot_voices = {}

	for_test = [916933498500153414,905031872084574238]

	def get_bot_voice(self,inter:nextcord.Interaction):
		voice = self.bot_voices.get(inter.guild.id)
		if not voice:
			voice = BotVoices(self.bot,inter)
			self.bot_voices[inter.guild.id] = voice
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

def setup(bot):
	bot.add_cog(Voice_Slash(bot))