import shutil
import threading

from threading import Thread
import os
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.webdriver.support.ui import WebDriverWait
from datetime import datetime
import io  # 遇到错误退出时应执行的代码
import sys
import time
from multiprocessing import freeze_support

from ..utils.dataoutput.kafkaOutput.kafka_producer import MyKafkaProducer
from ..const.const import *
from ..handler.DataHandler import readFromExcel, saveData, removeDuplicateData
from ..handler.ExecuteHandler import executeNode
from ..handler.PreHandler import preprocess
from ..utils.DownLoadUtil import rename_downloaded_file
from ..utils.LogUtil import recordLog
from ..utils.VerifyUtil import isnotnull
from ..utils.dataoutput.MySQLOutput import myMySQL
freeze_support()  # 防止无限死循环多开
try:
    from ddddocr import DdddOcr
    import onnxruntime
    onnxruntime.set_default_logger_severity(3)  # 隐藏onnxruntime的日志
except:
    print("OCR recognition cannot be used in the current environment (ddddocr library is missing), please use the executor with ddddocr 'easyspider_executestage_full' to run the Task which requires OCR recognition.")
try:
    import pandas as pd
except:
    print("Data deduplication cannot be used in the current environment (pandas library is missing), please use the executor with pandas 'easyspider_executestage_full' to run the Task which requires data deduplication.")
    time.sleep(1)

if sys.platform != "darwin":
    pass
desired_capabilities = DesiredCapabilities.CHROME
desired_capabilities["pageLoadStrategy"] = "none"


class BrowserThread(Thread):
    def __init__(self, browser_t, id, service, version, event, saveName, config, option, render_type):
        """
        初始化函数，用于创建一个新的任务实例。

        参数:
        - browser_t: 浏览器类型，指定使用的浏览器。
        - id: 任务ID，用于唯一标识任务。
        - service: 任务服务配置，包括各种任务执行的详细设置。
        - version: 任务版本号。
        - event: 事件对象，用于任务中的事件处理。
        - saveName: 保存文件的名称，默认为空字符串。
        - config: 通用配置信息，如数据库配置等。
        - option: 任务选项，指定任务的特定行为。
        """
        Thread.__init__(self)
        self.logs = io.StringIO()
        # 初始化日志记录设置
        try:
            self.log = bool(service["recordLog"])
        except:
            self.log = True

        self.render_type = render_type
        # 初始化浏览器和其他基本设置
        self.browser = browser_t
        self.option = option
        self.config = config
        self.version = version
        self.totalSteps = 0
        self.id = id
        self.event = event
        self.OUTPUT = ""
        self.SAVED = False
        self.BREAK = False
        self.CONTINUE = False
        self.topic = config['kafka']['topic']
        try:
            self.saveName = service["saveName"]  # 尝试从服务配置中获取保存文件名
        except:
            now = datetime.now()
            self.saveName = now.strftime("%Y_%m_%d_%H_%M_%S")  # 如果未指定保存文件名，则默认使用当前时间作为文件名
        # 处理保存文件名中的时间变量
        now = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
        self.saveName = self.saveName.replace("current_time", now)

        # 打印和记录任务的ID和保存文件名
        # recordLog("任务ID", id, "的保存文件名为:", self.saveName)
        # recordLog("Save Name for Task ID", id, "is:", self.saveName)

        # 创建任务数据目录
        task_dir = f"Data/Task_{id}"
        if not os.path.exists(task_dir):
            os.makedirs(task_dir)
        self.downloadFolder = "Data/Task_" + str(id) + "/" + self.saveName
        if not os.path.exists(self.downloadFolder):
            os.mkdir(self.downloadFolder)  # 创建保存文件夹用来保存截图和文件
        if not os.path.exists(self.downloadFolder + "/files"):
            os.mkdir(self.downloadFolder + "/files")
        if not os.path.exists(self.downloadFolder + "/images"):
            os.mkdir(self.downloadFolder + "/images")

        # 初始化步骤相关变量
        self.getDataStep = 0
        self.startSteps = 0
        try:
            startFromExit = service["startFromExit"]  # 从上次退出的步骤开始
            if startFromExit == 1:
                with open("Data/Task_" + str(self.id) + "/" + self.saveName + '_steps.txt', 'r',
                          encoding='utf-8-sig') as file_obj:
                    self.startSteps = int(file_obj.read())  # 读取已执行步数
        except:
            pass

        # 处理任务开始执行的步骤
        if self.startSteps != 0:
            recordLog("In this mode, Task ID", self.id, "will start from the last step, before we already collected", self.startSteps, " items.")
        else:
            recordLog("In this mode, Task ID", self.id, "will start from the beginning, if you want to start from the last step, please set the option 'start from the last step' to 'yes' when saving the Task.")

        if self.render_type == SELENIUM:
            # 加载并执行增强隐私的JavaScript代码
            # 获取当前工作目录
            current_dir = os.getcwd()
            # 构建目标文件的完整路径
            stealth_path = os.path.join(current_dir, "third_tools", "stealth.min.js")
            if config['server']['deploy_os'] == WINDOWS:
                stealth_path = os.path.join(current_dir, "src", "third_tools", "stealth.min.js")
            with open(stealth_path, 'r') as f:
                js = f.read()
                recordLog("Loading stealth.min.js")
            self.browser.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': js})  # TMALL 反扒
            self.browser.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
                "source": """
                Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
                })
            """
            })
            WebDriverWait(self.browser, 10)

            self.browser.command_executor._commands["send_command"] = ("POST", '/session/$sessionId/chromium/send_command')
            path = os.path.join(os.path.abspath("../"), "src\\Data", "Task_" + str(id), saveName, "files")
            self.paramss = {'cmd': 'Page.setDownloadBehavior', 'params': {'behavior': 'allow', 'downloadPath': path}}
            self.browser.execute("send_command", self.paramss)  # 下载目录改变

            # 启动文件名监控线程
            self.monitor_event = threading.Event()
            self.monitor_thread = threading.Thread(target=rename_downloaded_file, args=(path, self.monitor_event))
            self.monitor_thread.start()

        # 初始化任务流程和其他配置
        self.procedure = service["graph"]  # 程序执行流程
        try:
            self.maxViewLength = service["maxViewLength"]  # 最大显示长度
        except:
            self.maxViewLength = 15
        try:
            self.outputFormat = service["outputFormat"]  # 输出格式
        except:
            self.outputFormat = "csv"
        try:
            task_version = service["version"]  # 任务版本
            # 检查任务版本兼容性
            if service["version"] >= "0.3.1":
                pass
            else:
                if service["version"] != version:
                    recordLog("Version not match, please use EasySpider " +
                                       service["version"] + " to run this Task!")
                    self.browser.quit()
                    sys.exit()
        except:
            recordLog(
                "Version not match, please use EasySpider v0.2.0 to run this Task!")
            self.browser.quit()
            sys.exit()
        try:

            self.save_threshold = service["saveThreshold"]  # 保存最低阈值
            # 固定为1，即一条数据发送一次kafka
            if self.outputFormat == KAFKA:
                self.save_threshold = 1
        except:
            self.save_threshold = 10

        # 初始化链接列表
        try:
            self.links = list(
                filter(isnotnull, service["links"].split("\n")))  # 要执行的link的列表
        except:
            self.links = list(filter(isnotnull, service["url"]))  # 要执行的link

        self.OUTPUT = []  # 初始化采集的数据
        try:
            self.dataWriteMode = service["dataWriteMode"]  # 数据写入模式，1为追加，2为覆盖，3为重命名文件
        except:
            self.dataWriteMode = 1

        # 处理数据输出文件的模式和存在性
        if self.outputFormat == CSV or self.outputFormat == TXT or self.outputFormat == XLSX or self.outputFormat == JSON:
            if os.path.exists("Data/Task_" + str(self.id) + "/" + self.saveName + '.' + self.outputFormat):
                if self.dataWriteMode == 2:
                    os.remove("Data/Task_" + str(self.id) + "/" + self.saveName + '.' + self.outputFormat)
                elif self.dataWriteMode == 3:
                    i = 2
                    while os.path.exists(
                            "Data/Task_" + str(self.id) + "/" + self.saveName + '_' + str(i) + '.' + self.outputFormat):
                        i = i + 1
                    self.saveName = self.saveName + '_' + str(i)
                    recordLog("文件已存在，已重命名为", self.saveName)

        # 初始化写入模式
        self.writeMode = 1  # 写入模式，0为新建，1为追加
        if self.outputFormat == CSV or self.outputFormat == TXT or self.outputFormat == XLSX:
            if not os.path.exists("Data/Task_" + str(self.id) + "/" + self.saveName + '.' + self.outputFormat):
                self.OUTPUT.append([])  # 添加表头
                self.writeMode = 0
        elif self.outputFormat == JSON:
            self.writeMode = 3  # JSON模式无需判断是否存在文件
        elif self.outputFormat == MYSQL:
            self.mysql = myMySQL()
            self.mysql.create_table(self.saveName, service["outputParameters"], remove_if_exists=self.dataWriteMode == 2)
            self.writeMode = 2
        elif self.outputFormat == KAFKA:
            self.kafkaProducer = MyKafkaProducer(addr=config['kafka']['addr'])

        # 记录写入模式
        if self.writeMode == 0:
            recordLog("新建模式|Create Mode")
        elif self.writeMode == 1:
            recordLog("追加模式|Append Mode")
        elif self.writeMode == 2:
            recordLog("MySQL模式|MySQL Mode")
        elif self.writeMode == 3:
            recordLog("JSON模式|JSON Mode")

        self.containJudge = service["containJudge"]  # 是否含有判断语句
        self.outputParameters = {}
        self.service = service
        self.outputParametersTypes = []
        self.outputParametersRecord = []  # 字段是否被记录
        self.dataNotFoundKeys = {}  # 记录没有找到数据的key
        self.history = {"index": 0, "handle": None}  # 记录页面现在所以在的历史记录的位置
        self.SAVED = False  # 记录是否已经存储了

        # 初始化输出参数
        for param in service["outputParameters"]:
            if param["name"] not in self.outputParameters.keys():
                self.outputParameters[param["name"]] = ""
                self.dataNotFoundKeys[param["name"]] = False
                try:
                    self.outputParametersTypes.append(param["type"])
                except:
                    self.outputParametersTypes.append("text")
                try:
                    self.outputParametersRecord.append(
                        bool(param["recordASField"]))
                except:
                    self.outputParametersRecord.append(True)
                if self.outputFormat == CSV or self.outputFormat == XLSX:
                    if self.writeMode == 0:
                        # 当需要表头时打开注释
                        self.OUTPUT[0].append(param["name"])
                        # 这里不需要表头，所以赋空值
                        # self.OUTPUT = []

        self.urlId = 0  # 全局记录变量
        preprocess(self.procedure, task_version)  # 预处理，优化提取数据流程
        inputExcel = ""
        try:
            self.inputExcel = service["inputExcel"]  # 输入Excel
        except:
            self.inputExcel = ""
        readFromExcel(self, inputExcel)  # 读取Excel获得参数值


    def run(self):
        # 挨个执行程序
        for i in range(len(self.links)):
            recordLog("Executing link", i + 1, "/", len(self.links))
            executeNode(self, 0)
            self.urlId = self.urlId + 1
        # files = os.listdir("Data/Task_" + str(self.id) + "/" + self.saveName)
        # 如果目录为空，则删除该目录
        # if not files:
        #     os.rmdir("Data/Task_" + str(self.id) + "/" + self.saveName)
        recordLog("Done!")
        recordLog("执行完成！")
        saveData(self, exit=True)
        removeDuplicateData(self)
        if self.outputFormat == MYSQL:
            self.mysql.close()
        # try:
        #     quitWaitTime = self.service["quitWaitTime"]
        # except:
        #     quitWaitTime = 30
        quitWaitTime = 5
        recordLog(f"The Task is completed, the browser will exit automatically and the temporary user directory will be cleaned up after {quitWaitTime} seconds, the waiting time can be set in the save Task dialog.")
        time.sleep(quitWaitTime)
        self.browser.quit()
        recordLog("正在清理临时用户目录……|Cleaning up temporary user directory...")
        try:
            shutil.rmtree(self.option["tmp_user_data_folder"])
        except:
            pass
        # self.monitor_event.set()
        recordLog("清理完成！|Clean up completed!")
        recordLog("您现在可以安全的关闭此窗口了。|You can safely close this window now.")
