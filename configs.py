from hypercorn.config import Config

class ProductionConfig(Config):
    def __init__(self):
        self.bind = ["0.0.0.0:8080"]
        self.server_names = ["tinoy.tinvn.eu.org","tinoy.fly.dev"]