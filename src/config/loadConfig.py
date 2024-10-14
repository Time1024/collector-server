import json
import os
import yaml

from commandline_config import Config


class BaseConfig:
    DEBUG = True
    HOST = '127.0.0.1'
    PORT = 5001

    # SUPERADMIN = 'system'
    #
    # SYSTEM_NAME = 'Pear Admin'
    # # 主题面板的链接列表配置
    # SYSTEM_PANEL_LINKS = [
    #     {
    #         "icon": "layui-icon layui-icon-auz",
    #         "title": "官方网站",
    #         "href": "http://www.pearadmin.com"
    #     },
    #     {
    #         "icon": "layui-icon layui-icon-auz",
    #         "title": "开发文档",
    #         "href": "http://www.pearadmin.com"
    #     },
    #     {
    #         "icon": "layui-icon layui-icon-auz",
    #         "title": "开源地址",
    #         "href": "https://gitee.com/Jmysy/Pear-Admin-Layui"
    #     }
    # ]
    #
    # UPLOADED_PHOTOS_DEST = 'static/upload'
    # UPLOADED_FILES_ALLOW = ['gif', 'jpg']
    # UPLOADS_AUTOSERVE = True
    #
    # # JSON配置
    # JSON_AS_ASCII = False
    #
    # SECRET_KEY = "pear-system-flask"
    #
    # # redis配置
    # REDIS_HOST = "127.0.0.1"
    # REDIS_PORT = 6379

    # mysql 配置
    MYSQL_USERNAME = "root"
    MYSQL_PASSWORD = "123456"
    MYSQL_HOST = "172.10.1.31"
    MYSQL_PORT = 3306
    MYSQL_DATABASE = "PearAdminFlask"


def load_config():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(current_dir, 'config.yml')

    with open(config_path, 'r', encoding='utf-8') as file:
        yaml_data = yaml.safe_load(file)

    return yaml_data
