import os
answer = input("Go into test mode?")
if answer == "y":
	os.system("python test.py")
else:
	os.system("python main.py")