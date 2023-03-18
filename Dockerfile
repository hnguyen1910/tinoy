FROM python:3.8
WORKDIR /bot
RUN apt-get -y update && apt-get -y upgrade && apt-get install -y --no-install-recommends ffmpeg && apt-get install gh
ENV GITHUB_TOKEN=$GITHUB_TOKEN
RUN gh auth login
RUN gh release download -p "*.sqlite" -d /databases
RUN pip install --upgrade pip
COPY requirements.txt /bot/
RUN pip install -r requirements.txt
COPY . /bot
CMD python runner.py
