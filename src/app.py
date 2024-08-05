from src import create_app
from src.config.config import load_bootstrap_config

app = create_app()
#

if __name__ == '__main__':
    config = load_bootstrap_config()
    serverPort = config['port']
    app.run(port=serverPort)
