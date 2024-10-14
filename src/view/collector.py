from flask import Blueprint, request, Response

from src.config.loadConfig import load_config
from src.const.const import SELENIUM
from src.handler.browser.myChrome import MyChrome
from threading import Event
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from multiprocessing import freeze_support

from src.handler.browser.myPlaywright import MyPlaywright
from src.service.BrowserThread import BrowserThread
from src.utils.KeyboardMonitor import monitor_keyboard
from src.utils.LogUtil import recordLog
from src.utils.OptionsUtil import *
from src.utils.VerifyUtil import check_job_exists, check_data_dir, set_plugin_path

freeze_support()  # 防止无限死循环多开
try:
    from ddddocr import DdddOcr
    import onnxruntime

    onnxruntime.set_default_logger_severity(3)  # 隐藏onnxruntime的日志
except:
    recordLog(
        "OCR识别无法在当前环境下使用（ddddocr库缺失），请使用完整版执行器easyspider_executestage_full来运行需要OCR识别的任务。")
    recordLog(
        "OCR recognition cannot be used in the current environment (ddddocr library is missing), please use the executor with ddddocr 'easyspider_executestage_full' to run the Task which requires OCR recognition.")

try:
    import pandas as pd
except:
    recordLog(
        "数据去重无法在当前环境下使用（pandas库缺失），请使用完整版执行器easyspider_executestage_full来运行需要去重的任务。")
    recordLog(
        "Data deduplication cannot be used in the current environment (pandas library is missing), please use the executor with pandas 'easyspider_executestage_full' to run the Task which requires data deduplication.")
    time.sleep(1)

# if sys.platform != "darwin":
#     from src.handler.browser.myChrome import MyUCChrome
desired_capabilities = DesiredCapabilities.CHROME
desired_capabilities["pageLoadStrategy"] = "none"

bp = Blueprint('collector', __name__, url_prefix='/collector')


@bp.get('/job')
def collector():
    global browser_t, driver_path
    id = request.args.get('id')
    # 初始化配置并打印
    c = load_config()

    render_type = c['collector']['render_type']

    # options = {}
    options = []
    if render_type == SELENIUM:
        # 创建Chrome选项
        options = webdriver.ChromeOptions()
        # 设置options
        set_options_value(options)
        # 检查并创建Data目录
        driver_path = check_data_dir(options, c['server']['deploy_os'])
        # 如果是无头模式，则添加无头参数
        if c['collector']['headless'] == True:
            recordLog("Headless mode")
            options.add_argument("--headless")
    else:
        options = set_plugin_path(options)

    # 根据读取任务的方式（远程或本地），加载任务信息
    service = get_job_service(c, id)

    # 检查任务名称是否存在
    isExists = check_job_exists(service, id)
    if not isExists:
        recordLog("task name does not exist")
        return Response("任务名称不存在", status=404)

    if render_type == SELENIUM:
        # 配置无日志、下载路径等选项
        add_argument_for_options(options, id, service)
        try:
            browser = service["browser"]
        except:
            browser = "chrome"
        if browser == "chrome":
            selenium_service = Service(executable_path=driver_path)
            browser_t = MyChrome(service=selenium_service, options=options)
    else:
        browser_t = MyPlaywright(headless=c['collector']['headless'], args=options, url=service["url"])

    # 创建并启动浏览器线程
    event = Event()
    event.set()
    thread = BrowserThread(browser_t, id, service,
                           c['server']['version'], event, c['task']['saved_file_name'], config=c, option=options,
                           render_type=render_type)
    recordLog("Thread with Task id: ", id, " is created")
    thread.start()

    # 监听键盘操作
    # monitor_keyboard(c, service, event)

    # 等待所有线程完成执行
    thread.join()

    # 构建响应内容
    content = '{"message": "执行成功"}'

    # 创建响应对象
    response = Response(content, status=200, content_type='application/json')

    # 返回响应
    return response
