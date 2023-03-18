FROM python:3.8
WORKDIR /bot
RUN apt-get -y update && apt-get -y upgrade && apt-get install -y --no-install-recommends ffmpeg 
RUN type -p curl >/dev/null || sudo apt install curl -y && curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg && sudo chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null && sudo apt update && sudo apt install gh -y
ENV GITHUB_TOKEN=$GITHUB_TOKEN
RUN gh auth login
RUN gh release download -p "*.sqlite" -d /databases
RUN pip install --upgrade pip
COPY requirements.txt /bot/
RUN pip install -r requirements.txt
COPY . /bot
CMD python runner.py
