from flask import Flask

from src.app_init.init_sqlalchemy import init_databases


def init_plugs(app: Flask) -> None:
    init_databases(app)
