from urllib.parse import urlparse
import os

from src.const.const import LINUX
from src.utils.LogUtil import recordLog


def detect_optimizable(param, ignoreWaitElement=True, waitElement=""):
    try:
        splitLine = param["splitLine"]
    except:
        param["splitLine"] = 0
    if param["beforeJS"] == "" and param["afterJS"] == "" and param["contentType"] <= 1 and param["splitLine"] == 0:
        if param["nodeType"] <= 2:
            if ignoreWaitElement or waitElement == "":
                return True
            else:
                return False
        elif param["nodeType"] == 4: # 如果是图片
            if param["downloadPic"]:
                return False
            else:
                return True
    else:
        return False

def isnotnull(s):
    return len(s) != 0

def is_valid_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except ValueError:
        return False


def check_job_exists(service, id):
    isExists = True
    try:
        recordLog("Task Name:" + service["name"])
        # recordLog("任务名称:", service["name"])
    except:
        recordLog(
            f"Cannot find Task with id: {str(id)}, please check whether {str(id)}.json exists in the 'execution_instances' folder.")
        isExists = False
    return isExists


def check_data_dir(options, deploy_os):
    driver_path = ""
    # 获取当前脚本的绝对路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 获取父目录的绝对路径
    parent_dir = os.path.dirname(current_dir)
    # 拼接路径
    third_tools_dir = os.path.join(parent_dir, "third_tools")

    data_path = os.path.join(parent_dir, "Data")
    if not os.path.exists(data_path):
        os.mkdir(data_path)

    if deploy_os == LINUX:
        options.add_extension(os.path.join(third_tools_dir, "XPathHelper.crx"))

        third_tools_dir = os.path.join(third_tools_dir, "linux_driver")
        driver_path = os.path.join(third_tools_dir, "chromedriver")

        third_tools_dir = os.path.join(third_tools_dir, "chrome-linux")
        options.binary_location = os.path.join(third_tools_dir, "chrome")
    else:
        options.add_extension(os.path.join(third_tools_dir, "XPathHelper.crx"))

        third_tools_dir = os.path.join(third_tools_dir, "windows_driver")
        options.binary_location = os.path.join(third_tools_dir, "chrome.exe")
        driver_path = os.path.join(third_tools_dir, "chromedriver_win64.exe")

    return driver_path


def set_plugin_path(options):
    # 获取当前脚本的绝对路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 获取父目录的绝对路径
    parent_dir = os.path.dirname(current_dir)
    # 拼接路径
    third_tools_dir = os.path.join(parent_dir, "third_tools")
    path = os.path.join(third_tools_dir, "XPathHelper.crx")
    # options["pluginPath"] = third_tools_dir
    options.append(f"--load-extension={path}")
    return options



