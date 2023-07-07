from hypercorn.config import Config

config = Config()

config.bind = ["0.0.0.0:8080"]
config.server_names = ["tinoy.tinvn.eu.org","tinoy.fly.dev"]