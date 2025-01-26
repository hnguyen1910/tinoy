from quart import Quart,render_template,request,redirect,url_for

app = Quart(__name__,template_folder="/bot/templates/retire/",static_folder='/bot/static',static_url_path='/static')

@app.route("/byebyetinoy")
async def byebyetinoy():
    return await render_template("byebye.html")

@app.before_request
async def redirect_to_byebyetinoy():
    if request.path != "byebyetinoy":
        return redirect(url_for(byebyetinoy))

app.run(host="0.0.0.0",port=8080)