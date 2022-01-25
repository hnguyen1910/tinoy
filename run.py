import os
from main import bot

bot.run(os.environ["Token"])

os.system("python3 main.py")