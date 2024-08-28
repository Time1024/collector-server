import platform

from flask import Blueprint, request, Response

from src.config.config import load_config
from src.handler.browser.myChrome import MyChrome
from threading import Event
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
import sys
from multiprocessing import freeze_support

from src.handler.browser.myPlaywright import MyPlaywright
from src.service.BrowserThread import BrowserThread
from src.utils.KeyboardMonitor import monitor_keyboard
from src.utils.OptionsUtil import *
from src.utils.VerifyUtil import check_job_exists, check_data_dir

freeze_support()  # 防止无限死循环多开
try:
    from ddddocr import DdddOcr
    import onnxruntime
    onnxruntime.set_default_logger_severity(3)  # 隐藏onnxruntime的日志
except:
    print("OCR识别无法在当前环境下使用（ddddocr库缺失），请使用完整版执行器easyspider_executestage_full来运行需要OCR识别的任务。")
    print("OCR recognition cannot be used in the current environment (ddddocr library is missing), please use the executor with ddddocr 'easyspider_executestage_full' to run the Task which requires OCR recognition.")

try:
    import pandas as pd
except:
    print("数据去重无法在当前环境下使用（pandas库缺失），请使用完整版执行器easyspider_executestage_full来运行需要去重的任务。")
    print("Data deduplication cannot be used in the current environment (pandas library is missing), please use the executor with pandas 'easyspider_executestage_full' to run the Task which requires data deduplication.")
    time.sleep(1)

# if sys.platform != "darwin":
#     from src.handler.browser.myChrome import MyUCChrome
desired_capabilities = DesiredCapabilities.CHROME
desired_capabilities["pageLoadStrategy"] = "none"


bp = Blueprint('collector', __name__, url_prefix='/collector')


@bp.get('/job')
def collector():
    id = request.args.get('id')
    # 如果需要调试程序，请在命令行参数中加入--keyboard 0 来禁用键盘监听以提升调试速度
    # config = json.load(open("src/config/bootstrap_config.json"))
    # 初始化配置并打印
    c = load_config()
    # print(c)
    c['ids'] = [id]
    # c.user_data = True

    # 创建Chrome选项
    options = webdriver.ChromeOptions()

    # 打印系统平台和架构信息
    print(sys.platform, platform.architecture())

    # 设置options
    set_options_value(options)

    # 检查并创建Data目录
    driver_path = check_data_dir(options)

    # 从json文件中读取配置
    # configFile = c.config_folder + c.config_file_name
    # config = load_config_from_json(configFile)
    absolute_user_data_folder = c["absolute_user_data_folder"]

    # 如果是无头模式，则添加无头参数
    if c.headless:
        print("Headless mode")
        print("无头模式")
        options.add_argument("--headless")

    # 初始化临时选项列表
    tmp_options = []
    init_tmp_options(c, options, tmp_options, absolute_user_data_folder)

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

        # 处理Cloudflare反爬策略
        try:
            cloudflare = service["cloudflare"]
        except:
            cloudflare = 0

        if cloudflare == 0:
            # 配置无日志、下载路径等选项
            add_argument_for_options(options, id, service)

            # 根据服务信息中的浏览器类型创建对应的浏览器实例
            if service['render_type'] == 'selenium':
                try:
                    browser = service["browser"]
                except:
                    browser = "chrome"
                if browser == "chrome":
                    selenium_service = Service(executable_path=driver_path)
                    browser_t = MyChrome(service=selenium_service, options=options)
            else:
                browser_t = MyPlaywright()
                browser_t.start_browser(headless=False, args=options)

        # 创建并启动浏览器线程
        event = Event()
        event.set()
        thread = BrowserThread(browser_t, id, service,
                               c.version, event, c.saved_file_name, config=c, option=tmp_options[i], render_type=service['render_type'])
        print("Thread with Task id: ", id, " is created")
        threads.append(thread)
        thread.start()

    time.sleep(3)  # 程序暂停3秒，给予用户反应时间

    # 监听键盘操作
    monitor_keyboard(c, service, event)

    # 等待所有线程完成执行
    for thread in threads:
        print()
        thread.join()

    # 构建响应内容
    content = '{"message": "执行成功"}'

    # 创建响应对象
    response = Response(content, status=200, content_type='application/json')

    # 返回响应
    return response