from urllib.parse import urlparse
import os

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


def check_data_dir(options):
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

    # 针对打包后路径的配置
    elif os.path.exists(os.getcwd() + "/EasySpider/resources"):
        recordLog("Finding chromedriver in EasySpider",
              os.getcwd() + "/EasySpider")

        options.binary_location = os.path.join(
            os.getcwd(), "ExecuteStage/src/third_tools/chrome.exe")
        driver_path = os.path.join(
            os.getcwd(), "ExecuteStage/src/third_tools/chromedriver_win64.exe")

        # 打印Chrome和Chrome驱动的路径
        recordLog("Chrome location:", options.binary_location)
        recordLog("Chromedriver location:", driver_path)

    # 针对开发环境中的配置
    elif os.path.exists(os.getcwd() + "/../ElectronJS"):
        recordLog("Finding chromedriver in EasySpider",
              os.getcwd() + "/ElectronJS")
        options.binary_location = "../ElectronJS/chrome_win64/chrome.exe"
        driver_path = "../ElectronJS/chrome_win64/chromedriver_win64.exe"

    # 默认配置
    else:
        options.binary_location = os.path.join(third_tools_dir, "chrome.exe")
        driver_path = os.path.join(third_tools_dir, "chromedriver_win64.exe")
        options.add_extension(os.path.join(third_tools_dir, "XPathHelper.crx"))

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



