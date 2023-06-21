from hypercorn.config import Config

config = Config()

config.bind = ["0.0.0.0:8080"]
config.server_names = ["fwt.tinvn.eu.org","tinoy.fly.dev"]
config.certfile= 'cogs/fwt.tinvn.eu.org.pem'
config.keyfile= 'cogs/fwt.tinvn.eu.org.key'