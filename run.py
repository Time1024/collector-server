from src import create_app
from src.config.loadConfig import load_config

app = create_app()

if __name__ == '__main__':
    config = load_config()
    serverPort = config['server']['port']
    app.run(host='0.0.0.0', port=serverPort)
