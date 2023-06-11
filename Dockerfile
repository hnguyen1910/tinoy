FROM python:3.8
WORKDIR /bot
RUN apt-get -y update && apt-get -y upgrade && apt-get install -y --no-install-recommends ffmpeg 

# #########USED TO GET DATABASES###############
#RUN type -p curl >/dev/null || apt install curl -y && curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg && chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | tee /etc/apt/sources.list.d/github-cli.list > /dev/null && apt update && apt install gh -y
#ENV GH_TOKEN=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
#ENV GITHUB_TOKEN=$GH_TOKEN
#RUN gh release download -p "*.sqlite" -D /databases -R hnguyen1910/tinoy

RUN pip install --upgrade pip
COPY requirements.txt /bot/
RUN pip install -r requirements.txt
COPY . /bot
RUN python checkdatabase.py
CMD python main.py
