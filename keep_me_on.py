import flask
import datetime
session = {}
flask_app = flask.Flask(__name__)

flask_app.secret_key = "tinoy"
@flask_app.before_request
def get():
	try:
		session["tr"] += 1
	except:
		session["tr"] = 0
		session["tr"] += 1

@flask_app.before_first_request
def get2():
	session["tr"] = 0
	session["ot"] =datetime.datetime.utcnow()
	
@flask_app.route("/")
def hello():
	try:
		return flask.render_template("on_build.html",total_request=session["tr"],on_time=session["ot"])
	except:
		session["ot"] = datetime.datetime.utcnow()
		return flask.render_template("on_build.html",total_request=session["tr"],on_time=session["ot"])

@flask_app.route("/invite/")
def invite_me():
	return flask.redirect("https://discord.com/oauth2/authorize?client_id=906191476113961071&permissions=8&scope=bot%20applications.commands")

@flask_app.route("/check-response/")
def check_res():
	return "Ok",200

import threading
def setup(bot):
	server = threading.Thread(flask_app.run(host="0.0.0.0",port=8080))
	return server