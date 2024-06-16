FROM python:3.8
WORKDIR /bot
RUN apt-get -y update && apt-get -y upgrade && apt-get install -y --no-install-recommends ffmpeg 
RUN pip install --upgrade pip
COPY requirements.txt /bot/
RUN pip install -r requirements.txt
COPY . /bot
# RUN python checkdatabase.py
CMD python main.py
