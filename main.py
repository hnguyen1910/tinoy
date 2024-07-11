import os
import sys
import signal
import logging
import nextcord
from src import Tinoy
from dotenv import load_dotenv


#? ENVIRONMENT VARIABLES
load_dotenv()
pf = os.getenv('prefix',".")
token = os.getenv('TOKEN')

bot = Tinoy()

root = logging.getLogger()
root.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
handler.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
root.addHandler(handler)

class GatewayEventFilter(logging.Filter):
    def __init__(self) -> None:
        super().__init__('nextcord.gateway')

    def filter(self, record: logging.LogRecord) -> bool:
        if record.exc_info is not None and isinstance(record.exc_info[1], nextcord.ConnectionClosed):
            return False
        return True

logging.getLogger('nextcord.gateway').addFilter(GatewayEventFilter())
logging.getLogger("nextcord.ext.ipc.client").setLevel(logging.ERROR)

folders = ["message","interaction"]
disabled = ['music.py','smusic.py']

for filename in os.listdir('./cogs'):
	if filename in disabled:
		continue
	print("Đang cài thư mục: cogs\n------------------------")
	if filename.endswith('.py'):
		try:
			bot.load_extension(f'cogs.{filename[:-3]}')
			print(f"Đã cài {filename[:-3]}")
		except Exception as e:
			print(f"Không thể cài {filename[:-3]}")
			raise e
		
for f in folders:
	if filename in disabled:
		continue
	print(f"Đang cài thư mục: {f}\n------------------------")
	for filename in os.listdir(f'./cogs/{f}'):
		if filename.endswith('.py'):
			try:
				bot.load_extension(f'cogs.{f}.{filename[:-3]}')
				print(f"Đã cài {filename[:-3]}")
			except Exception as e:
				print(f"Không thể cài {filename[:-3]}")
				raise e
			

def sigint_handler(sig,fra):
	for filename in os.listdir('./cogs'):
		if filename.endswith('.py'):
				bot.unload_extension(f'cogs.{filename[:-3]}')
	for f in folders:
		for filename in os.listdir(f'./cogs/{f}'):
			if filename.endswith('.py'):
					bot.unload_extension(f'cogs.{f}.{filename[:-3]}')
				
def main():
	bot.load_extension('cogs.server.server')
	bot.load_extension('cogs.server.ipcroute')

	signal.signal(signal.SIGINT,sigint_handler)
	bot.ipc.start()
	bot.version = "0.4.5"
	bot.vername = "DATABASES UPDATE"
	bot.load_extension('cogs.server')
	bot.run(token,reconnect=True)

if __name__ == "__main__":
	main()