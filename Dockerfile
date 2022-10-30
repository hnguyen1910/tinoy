FROM python:3.8
WORKDIR /bot
RUN apk add ffmpeg
RUN pip install --upgrade pip
COPY requirements.txt /bot/
RUN pip install -r requirements.txt
COPY . /bot
CMD python runner.py
