import sys
import time
import os
import colorama

class Console:
  def nhap(words):
    punctuation = ['.', ',', '!', ';', ':']
    for char in words:
      if char in punctuation:
        time.sleep(0.1)
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(0.25)
      else:

        time.sleep(0.1)
        sys.stdout.write(char)
        sys.stdout.flush()

  def xoa(isServer=True):
    os.system("clear")
  def commandPrompt(key, function):
    main = input(">")
    if main == key:
      function()
  def lammo(text):
    print(colorama.Style.DIM+ text + colorama.Style.NORMAL)
  def canhbao(text):
    print(colorama.Fore.RED + text + colorama.Fore.RESET)