import os
from flask import Flask

from src.app_init import init_plugs
from src.config.loadConfig import BaseConfig
from src.view import register_bps


def create_app():
    app = Flask(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    # app.config.from_object(BaseConfig)
    # 注册flask组件
    # init_plugs(app)
    register_bps(app)

    return app
