from flask import Flask, Blueprint

from src.view.collector import bp as collector_bp

bp = Blueprint('collector', __name__)

def register_bps(app: Flask):
    # bp.register_blueprint(collector_bp)
    app.register_blueprint(collector_bp)