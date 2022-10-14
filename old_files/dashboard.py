import os
import nextcord
import dotenv
import logging
import src
from func import readjson



app_du_phong = flask.Flask(__name__)

from multiprocessing import Process
import main
from errors import WebServerError
def run_du_phong(bot):
	bot.loop.create_task(app_du_phong.run_task(host="0.0.0.0",port=8080,debug=True))
def run(bot:main.Tinoy):
	pass
#	bot.loop.create_task(app.run(host="0.0.0.0",port=8080,debug=True))


				



logger = logging.getLogger("quart.serving")
logger.setLevel(logging.DEBUG)
file = logging.FileHandler("log/quart_debug.log")
logger.addHandler(file)

logger0 = logging.getLogger("quart.serving")
logger0.setLevel(logging.ERROR)
file = logging.FileHandler("log/quart_error.log")
logger0.addHandler(file)