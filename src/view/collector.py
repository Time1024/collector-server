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
# from src.utils.KeyboardMonitor import monitor_keyboard
# from src.utils.LogUtil import recordLog
from src.utils.OptionsUtil import *
from src.utils.VerifyUtil import check_job_exists, check_data_dir, set_plugin_path

freeze_support()  # 防止无限死循环多开

# if sys.platform != "darwin":
#     from src.handler.browser.myChrome import MyUCChrome
desired_capabilities = DesiredCapabilities.CHROME
desired_capabilities["pageLoadStrategy"] = "none"

bp = Blueprint('collector', __name__, url_prefix='/collector')


@bp.get('/job')
def collector():
    id = request.args.get('id')
    run(id)
    # 构建响应内容
    content = '{"message": "执行成功"}'
    # 创建响应对象
    response = Response(content, status=200, content_type='application/json')
    # 返回响应
    return response


def run(id):
    global browser_t, driver_path
    # 初始化配置并打印
    c = load_config()

    render_type = c['collector']['render_type']
    deploy_os = c['server']['deploy_os']
    recordLog("render type: " + render_type)

    # options = {}
    options = []
    if render_type == SELENIUM:
        # 创建Chrome选项
        options = webdriver.ChromeOptions()
        # 设置options
        set_options_value(options, deploy_os)
        # 检查并创建Data目录
        driver_path = check_data_dir(options, deploy_os)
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

