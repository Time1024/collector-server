
import os
import subprocess
from datetime import datetime, timedelta
import time

from selenium.webdriver.common.by import By

from src.utils.DateUtil import set_current_date, break_by_date
from src.utils.LogUtil import recordLog, recordLog
from src.utils.StringUtil import replace_field_values


def get_output_code(output):
    try:
        if output.find("true") != -1:  # 如果返回值中包含true
            code = 1
        else:
            code = int(output)
    except:
        code = 0
    return code

def readCode(code):
    if code.startswith("outside:"):
        file_name = os.path.join(os.path.abspath("./"), code[8:])
        with open(file_name, 'r', encoding='utf-8-sig') as file_obj:
            code = file_obj.read()
    return code


def execute_code(self, codeMode, code, max_wait_time, element=None, iframe=False):
    """
    执行不同类型的代码，包括JavaScript、Python评估和系统命令。

    参数:
    codeMode: 执行代码的模式。0代表执行JavaScript代码，2代表对元素执行JavaScript代码，5代表执行Python代码，6代表评估Python表达式，1代表执行系统命令。
    code: 要执行的代码字符串。
    max_wait_time: 等待代码执行的最大时间（秒）。
    element: 当codeMode为2时，用于执行JavaScript代码的DOM元素。
    iframe: 指示是否在iframe环境下执行代码。

    返回值:
    执行代码后的输出字符串。
    """
    output = ""
    if code == "":
        return ""
    if max_wait_time == 0:
        max_wait_time = 999999

    # if "break:" in code:
        # new code
        # break:date@<@yesterday
        # res = break_by_date(self, code)
        # print("break handler: " + str(res))
        # return str(res)
        # print()

    # 替换代码中的字段值为输出参数中的键值对
    code = replace_field_values(code, self.outputParameters, self)
    # 切换到iframe环境或退出iframe环境
    if iframe and self.browser.iframe_env == False:
        self.browser.switch_to.default_content()
        iframes = self.browser.find_elements(
            By.CSS_SELECTOR, "iframe", iframe=False)
        for iframe in iframes:
            try:
                self.browser.switch_to.default_content()
                self.browser.switch_to.frame(iframe)
                self.browser.iframe_env = True
                break
            except:
                recordLog("Iframe switch failed")
    elif not iframe and self.browser.iframe_env == True:
        self.browser.switch_to.default_content()
        self.browser.iframe_env = False
    # 根据codeMode执行不同的代码类型
    if int(codeMode) == 0:
        recordLog("Execute JavaScript:" + code)
        self.browser.set_script_timeout(max_wait_time)
        try:
            output = self.browser.execute_script(code)
        except Exception as e:
            output = ""
            print(e)
            recordLog("JavaScript execution failed")
    elif int(codeMode) == 2:
        recordLog("Execute JavaScript for element:" + code)
        self.browser.set_script_timeout(max_wait_time)
        try:
            """
            return Array.from(document.evaluate("./td[10]", document, null, XPathResult.ANY_TYPE, null)).some(node => node.innerText.trim() >= new Date().toISOString().split('T')[0]);
            """
            output = self.browser.execute_script(code, element)
        except:
            output = ""
            recordLog("JavaScript execution failed")
    elif int(codeMode) == 5:
        try:
            code = readCode(code)
            output = exec(code)
            recordLog("执行下面的代码:" + code)
        except Exception as e:
            recordLog("执行下面的代码时出错:" + code, "，错误为：", e)
    elif int(codeMode) == 100:
        try:
            output = execute_exec_code(self, code, 'output')
            # 达到退出条件后，将outputParameters清空
            if int(output) <= 0:
                self.outputParameters={}
            recordLog("执行下面的代码:" + code)
        except Exception as e:
            recordLog("执行下面的代码时出错:" + code, "，错误为：", e)
    elif int(codeMode) == 6:
        try:
            # new code
            # self.str_today > self.outputParameters["date"]
            set_current_date(self)
            code = readCode(code)
            output = eval(code)
            print("code: " + str(code) + ", output: " + str(output) + ", input date:" + self.outputParameters["date"])
            recordLog("获得下面的代码返回值:" + code)
        except Exception as e:
            recordLog("获得下面的代码返回值时出错:" + code, "，错误为：", e)
    elif int(codeMode) == 1:
        recordLog("Execute System Call:" + code)
        try:
            output = subprocess.run(
                code, capture_output=True, text=True, timeout=max_wait_time, shell=True)
            output = output.stdout
            recordLog(output)
        except subprocess.TimeoutExpired:
            recordLog("Command timed out")
        except Exception as e:
            recordLog(e)
            recordLog("Command execution failed")
    try:
        output = str(output)
    except:
        output = "无法转换为字符串|Unable to convert to string"
        recordLog(output)
    return output


def execute_exec_code(self, code, output):
    global value
    try:
        local_vars = {'params': self.outputParameters, 'time': time, 'datetime': datetime}
        exec(code, globals(), local_vars)
        value = local_vars.get(output, '')
    except Exception as e:
        recordLog("执行下面的代码时出错:" + code, "，错误为：", e)
        value = ""
    return value
