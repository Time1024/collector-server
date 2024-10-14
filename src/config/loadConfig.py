import os
import yaml


def load_config():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(current_dir, 'config.yml')

    with open(config_path, 'r', encoding='utf-8') as file:
        yaml_data = yaml.safe_load(file)

    return yaml_data
