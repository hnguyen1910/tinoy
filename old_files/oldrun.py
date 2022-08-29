import os
import keep

os.system("cls" if os.name == "nt" else "clear")

class run():
	class run():
		def project():
			os.system("python3 main.py")
		def server():
			keep.keep()
		def poetry():
			os.system("poetry lock")
			os.system("poetry install")
			os.system("poetry update")
		def common():
			run.run.project()
			run.run.server()
		def all():
			run.run.common()
			run.run.poetry()


run.run.project()
