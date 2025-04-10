import json
from urllib.parse import urlparse

import requests
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import sys
import time
from multiprocessing import freeze_support

from ..const.const import PLAYWRIGHT, SELENIUM
from ..utils.LogUtil import recordLog
from ..utils.StringUtil import replace_field_values
from ..utils.VerifyUtil import isnotnull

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

if sys.platform != "darwin":
    pass
desired_capabilities = DesiredCapabilities.CHROME
desired_capabilities["pageLoadStrategy"] = "none"


def scrollDown(self, param, rt=""):
    """
    向下滚动页面。

    参数:
    param (dict): 包含滚动相关参数的字典，如滚动类型、滚动次数和等待时间等。
    rt (object, 可选): 与滚动操作相关的对象，用于记录或操作滚动结果。默认为空字符串。

    返回:
    无
    """
    try:
        time.sleep(param["scrollWaitTime"])  # 下拉前的等待时间
    except:
        pass
    scrollType = int(param["scrollType"])
    try:
        param["scrollCount"] = int(param["scrollCount"])
    except:
        param["scrollCount"] = 1
    try:
        if scrollType != 0 and param["scrollCount"] > 0:
            # 根据滚动类型执行不同的滚动操作
            if scrollType == 1 or scrollType == 2:
                for i in range(param["scrollCount"]):
                    body = self.browser.find_element(
                        By.CSS_SELECTOR, "body", iframe=param["iframe"])
                    if scrollType == 1:
                        body.send_keys(Keys.PAGE_DOWN)
                    elif scrollType == 2:
                        body.send_keys(Keys.END)
                    try:
                        time.sleep(param["scrollWaitTime"])  # 滚动完成后的等待时间
                    except:
                        pass
                    recordLog("向下滚动，第", i + 1, "次。")
                    recordLog(
                        "Scroll down, the", i + 1, "time.")
            elif scrollType == 3:
                bodyText = ""
                i = 0
                while True:
                    newBodyText = self.browser.find_element(
                        By.CSS_SELECTOR, "body", iframe=False).text
                    # 检查iframe中的内容并合并
                    if param["iframe"]:
                        iframes = self.browser.find_elements(
                            By.CSS_SELECTOR, "iframe", iframe=False)
                        for iframe in iframes:
                            self.browser.switch_to.default_content()
                            self.browser.switch_to.frame(iframe)
                            iframe_text = super(self.browser.__class__, self.browser).find_element(
                                By.CSS_SELECTOR, "body").text
                            newBodyText += iframe_text
                            self.browser.switch_to.default_content()
                    if newBodyText == bodyText:
                        recordLog("页面已检测不到新内容，停止滚动。")
                        recordLog(
                            "No new content detected on the page, stop scrolling.")
                        break
                    else:
                        bodyText = newBodyText
                    body = self.browser.find_element(
                        By.CSS_SELECTOR, "body", iframe=param["iframe"])
                    body.send_keys(Keys.END)
                    recordLog("滚动到底部，第", i + 1, "次。")
                    recordLog(
                        "Scroll to the bottom, the", i + 1, "time.")
                    i = i + 1
                    try:
                        time.sleep(param["scrollWaitTime"])  # 滚动完成后的等待时间
                    except:
                        pass
    except Exception as e:
        recordLog("滚动屏幕时出错|Error scrolling screen:", e)
        try:
            self.browser.execute_script('window.stop()')
        except:
            pass
        # 在出现异常时重复滚动操作，确保功能完成
        if scrollType != 0 and param["scrollCount"] > 0:
            if scrollType == 1 or scrollType == 2:
                for i in range(param["scrollCount"]):
                    body = self.browser.find_element(
                        By.CSS_SELECTOR, "body", iframe=param["iframe"])
                    if scrollType == 1:
                        body.send_keys(Keys.PAGE_DOWN)
                    elif scrollType == 2:
                        body.send_keys(Keys.END)
                    try:
                        time.sleep(param["scrollWaitTime"])  # 滚动完成后的等待时间
                    except:
                        pass
                    recordLog("向下滚动，第", i + 1, "次。")
                    recordLog(
                        "Scroll down, the", i + 1, "time.")
            elif scrollType == 3:
                bodyText = ""
                i = 0
                while True:
                    newBodyText = self.browser.find_element(
                        By.CSS_SELECTOR, "body", iframe=False).text
                    # 检查iframe中的内容并合并
                    if param["iframe"]:
                        iframes = self.browser.find_elements(
                            By.CSS_SELECTOR, "iframe", iframe=False)
                        for iframe in iframes:
                            self.browser.switch_to.default_content()
                            self.browser.switch_to.frame(iframe)
                            iframe_text = super(self.browser.__class__, self.browser).find_element(
                                By.CSS_SELECTOR, "body").text
                            newBodyText += iframe_text
                            self.browser.switch_to.default_content()
                    if newBodyText == bodyText:
                        recordLog("页面已检测不到新内容，停止滚动。")
                        recordLog(
                            "No new content detected on the page, stop scrolling.")
                        break
                    else:
                        bodyText = newBodyText
                    body = self.browser.find_element(
                        By.CSS_SELECTOR, "body", iframe=param["iframe"])
                    body.send_keys(Keys.END)
                    recordLog("滚动到底部，第", i + 1, "次。")
                    recordLog(
                        "Scroll to the bottom, the", i + 1, "time.")
                    i = i + 1
                    try:
                        time.sleep(param["scrollWaitTime"])  # 滚动完成后的等待时间
                    except:
                        pass
        if rt != "":
            rt.end()


def switchSelect(self, param, loopValue):
    optionMode = param["optionMode"]
    optionValue = param["optionValue"]
    if param["useLoop"]:
        index = param["index"]
        if index != 0:
            try:
                optionValue = loopValue.split("~")[index - 1]
            except:
                recordLog("取值失败，可能是因为取值索引超出范围，将使用整个文本值")
                recordLog(
                    "Failed to get value, maybe because the index is out of range, will use the entire text value")
        else:
            optionValue = loopValue
        optionMode = 1
    try:
        xpath = replace_field_values(
            param["xpath"], self.outputParameters, self)
        dropdown = Select(self.browser.find_element(
            By.XPATH, xpath, iframe=param["iframe"]))
        try:
            if optionMode == 0:
                # 获取当前选中的选项索引
                current_index = dropdown.options.index(
                    dropdown.first_selected_option)
                # 计算下一个选项的索引
                next_index = (current_index + 1) % len(dropdown.options)
                # 选择下一个选项
                dropdown.select_by_index(next_index)
            elif optionMode == 1:
                dropdown.select_by_index(int(optionValue))
            elif optionMode == 2:
                dropdown.select_by_value(optionValue)
            elif optionMode == 3:
                dropdown.select_by_visible_text(optionValue)
            # self.recordLog("切换到下拉框选项|Change to drop-down box option:", xpath)
        except:
            recordLog("切换下拉框选项失败:", xpath,
                      param["optionMode"], param["optionValue"])
            recordLog("Failed to change drop-down box option:",
                      xpath, param["optionMode"], param["optionValue"])
    except:
        recordLog("找不到下拉框元素:", xpath)
        recordLog("Cannot find drop-down box element:", xpath)


def openPage(self, param, loopValue):
    if self.render_type == PLAYWRIGHT:
        self.browser.start_browser()

    time.sleep(1)  # 打开网页后强行等待至少1秒
    if len(self.browser.window_handles) > 1:
        self.browser.switch_to.window(
            self.browser.window_handles[-1])  # 打开网页操作从第1个页面开始
        try:
            self.browser.close()
        except:
            pass
    self.browser.switch_to.window(
        self.browser.window_handles[0])  # 打开网页操作从第1个页面开始
    self.history["handle"] = self.browser.current_window_handle
    if param["useLoop"]:
        url = loopValue
    elif param["url"] != "about:blank":
        url = self.links[self.urlId]
        # clear output parameters
        for key in self.outputParameters:
            self.outputParameters[key] = ""
    else:  # 在流程图其他位置设置了打开网页的操作，读取的应该是第一个网址，如打开网页后登录，再打开第二个网页
        url = list(filter(isnotnull, param["links"].split("\n")))[0]
    # 将value中的Field[""]替换为outputParameters中的键值
    url = replace_field_values(url, self.outputParameters, self)
    try:
        maxWaitTime = int(param["maxWaitTime"])
    except:
        maxWaitTime = 10  # 默认最大等待时间为10秒
    try:
        self.browser.set_page_load_timeout(maxWaitTime)  # 加载页面最大超时时间
        self.browser.set_script_timeout(maxWaitTime)
        # 设置窗口大小和位置
        if self.render_type == SELENIUM:
            self.browser.set_window_size(1024, 768)
            self.browser.set_window_position(0, 0)
            # 使用 execute_script() 方法修改 window.navigator.webdriver 的值
            self.browser.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.browser.get(url)

        if param["cookies"] != "":
            self.browser.delete_all_cookies()  # 清除所有已有cookie
            cookies = param["cookies"].split('\n')
            for cookie in cookies:
                name, value = cookie.split('=', 1)
                cookie_dict = {'name': name, 'value': value}
                # 加载 cookie
                self.browser.add_cookie(cookie_dict)

        user_data = 0
        try:
            user_data = self.service['userData']
        except:
            pass

        if user_data == 1:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.split('.')
            web_name = ''
            domainStr = ""
            # 提取域名部分
            if len(domain) > 2:
                web_name = domain[-2]
                domainStr = "." + domain[-2] + "." + domain[-1]
            elif len(domain) == 2:
                web_name = domain[0]

            json_data = {
                'render_tool': self.render_type,
                'web_name': web_name
            }

            poolUrl = self.config['collector']['certification_url'] + '/get_storage_state'
            response = requests.post(poolUrl, json=json_data)

            if response.status_code == 200:
                resp = response.json()
                storage_state = json.loads(resp)
                local_storage = storage_state['local_storage']
                session_storage = storage_state['session_storage']
                cookies = storage_state['cookies']
                # 注入 Local Storage 和 Session Storage
                self.browser.execute_script("""
                        var localStorageData = arguments[0];
                        var sessionStorageData = arguments[1];
                        for (var key in localStorageData) {
                            if (localStorageData.hasOwnProperty(key)) {
                                localStorage.setItem(key, localStorageData[key]);
                            }
                        }
                        for (var key in sessionStorageData) {
                            if (sessionStorageData.hasOwnProperty(key)) {
                                sessionStorage.setItem(key, sessionStorageData[key]);
                            }
                        }
                    """, local_storage, session_storage)

                for cookie in cookies:
                    cookie['domain'] = domainStr
                    try:
                        self.browser.add_cookie(cookie)
                    except Exception as e:
                        recordLog(f'Cookie注入失败: {str(e)}')

                # 刷新页面以应用存储数据
                self.browser.refresh()
                self.browser.get(url)
        recordLog('加载页面|Loading page: ' + url)
    except TimeoutException:
        recordLog(
            'Time out after set seconds when loading page: ' + url)
        try:
            self.browser.execute_script('window.stop()')
        except:
            pass
    except Exception as e:
        recordLog("Failed to load page: " + url)
    try:
        if self.render_type == SELENIUM:
            history_command = 'return history.length'
            self.history["index"] = self.browser.execute_script(
                history_command)
    except TimeoutException:
        try:
            self.browser.execute_script('window.stop()')

            if self.render_type == SELENIUM:
                history_command = 'return history.length'
                self.history["index"] = self.browser.execute_script(
                    history_command)
        except:
            self.history["index"] = 0
    except Exception as e:
        recordLog("History Length Error")
        self.history["index"] = 0
    scrollDown(self, param)  # 控制屏幕向下滚动
