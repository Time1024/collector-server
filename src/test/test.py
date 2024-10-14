import platform

from flask import Blueprint, request, Response

from src.config.loadConfig import load_config
from src.handler.browser.myChrome import MyChrome
from threading import Event
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
import sys
from multiprocessing import freeze_support

from src.service.BrowserThread import BrowserThread
from src.utils.KeyboardMonitor import monitor_keyboard
from src.utils.OptionsUtil import *
from src.utils.VerifyUtil import check_job_exists, check_data_dir

if __name__ == '__main__':
    # 如果需要调试程序，请在命令行参数中加入--keyboard 0 来禁用键盘监听以提升调试速度
    # config = json.load(open("src/config/bootstrap_config.json"))
    # 初始化配置并打印
    c = load_config()
    # print(c)
    c['ids'] = 0

    # 创建Chrome选项
    options = webdriver.ChromeOptions()

    # 打印系统平台和架构信息
    print(sys.platform, platform.architecture())

    # 设置options
    set_options_value(options)

    # 检查并创建Data目录
    driver_path = check_data_dir(options)

    # 从json文件中读取配置
    configFile = c.config_folder + c.config_file_name
    config = load_config_from_json(configFile)
    absolute_user_data_folder = config["absolute_user_data_folder"]


    # 初始化临时选项列表
    tmp_options = []
    # init_tmp_options(c, options, tmp_options, absolute_user_data_folder)

    # 创建并启动多个浏览器线程，每个线程负责处理一个任务
    threads = []
    for i in range(len(c.ids)):
        id = c.ids[i]
        options = tmp_options[i]["options"]
        # print("id: ", id)
        # 根据读取任务的方式（远程或本地），加载任务信息
        service = get_job_service(c, id)

        # 检查任务名称是否存在
        isExists = check_job_exists(service, id)
        if not isExists:
            continue

        # 配置无日志、下载路径等选项
        add_argument_for_options(options, id, service)

        selenium_service = Service(executable_path=driver_path)
        browser_t = MyChrome(service=selenium_service, options=options)
        res = browser_t.execute_script("return arguments[0].innerText.date == new Date().toISOString().split('T')[0];")
        print(res)
