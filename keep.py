from flask import Flask
from threading import Thread

app = Flask("bot")

@app.route("/")
def main():
	return "<h1> Bot đang ONLINE <h1/>"

def run():
	app.run(host="0.0.0.0",port=8080,debug=True)

def keep():
	server = Thread(target=run)
	server.start()