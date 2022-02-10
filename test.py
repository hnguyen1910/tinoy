from cogs.ipcroute import IpcRoutes
from main import Tinoy

routes = IpcRoutes(Tinoy)

def a():
	print(routes.get_guild_count())

