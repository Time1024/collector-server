import io

from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from datetime import datetime
import sys
import time
from multiprocessing import freeze_support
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

if sys.platform != "darwin":
    pass
desired_capabilities = DesiredCapabilities.CHROME
desired_capabilities["pageLoadStrategy"] = "none"

logs = io.StringIO()

def recordLog(self, *args, **kwargs):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    print(now + ":", *args, file=logs, **kwargs)
    print(now + ":", *args, **kwargs)

def print_and_log(self, *args, **kwargs):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
        # 将内容打印到屏幕
        print(*args, **kwargs)

        # 将内容写入文件
        print(now + ":", *args, file=logs, **kwargs)
