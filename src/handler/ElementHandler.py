
from PIL import Image
import os
import random
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
import io  # 遇到错误退出时应执行的代码
import sys
import time
from multiprocessing import freeze_support

from .PageHandler import scrollDown
from ..const.const import SELENIUM
from ..utils.CodeUtil import execute_code
from ..utils.LogUtil import recordLog, recordLog
from ..utils.StringUtil import *
from ..utils.DownLoadUtil import download_image
from ..utils.HtmlUtil import extract_text_from_html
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

def moveToElement(self, param, loopElement=None, loopPath="", index=0):
    time.sleep(0.1)  # 移动之前等待0.1秒
    loopPath = replace_field_values(loopPath, self.outputParameters, self)
    xpath = replace_field_values(
        param["xpath"], self.outputParameters, self)
    if param["useLoop"]:  # 使用循环的情况下，传入的clickPath就是实际的xpath
        if xpath == "":
            path = loopPath
        else:
            path = "(" + loopPath + ")" + \
                   "[" + str(index + 1) + "]" + \
                   xpath
            index = 0  # 如果是相对循环内元素的点击，在定位到元素后，index应该重置为0
        # element = loopElement
    else:
        index = 0
        path = xpath  # 不然使用元素定义的xpath
    path = replace_field_values(path, self.outputParameters, self)
    try:
        elements = self.browser.find_elements(
            By.XPATH, path, iframe=param["iframe"])
        element = elements[index]
        try:
            ActionChains(self.browser).move_to_element(element).perform()
            # recordLog("移动到元素|Move to element:", path)
        except:
            recordLog("移动鼠标到元素失败:", xpath)
            recordLog("Failed to move mouse to element:", xpath)
    except:
        recordLog("找不到元素:", xpath)
        recordLog("Cannot find element:", xpath)

def clickElement(self, param, loopElement=None, clickPath="", index=0):
        global element
        try:
            maxWaitTime = int(param["maxWaitTime"])
        except:
            maxWaitTime = 10
        self.browser.set_page_load_timeout(maxWaitTime)  # 加载页面最大超时时间
        self.browser.set_script_timeout(maxWaitTime)
        # 点击前对该元素执行一段JavaScript代码
        try:
            # element = self.browser.find_element(
            #     By.XPATH, path, iframe=param["iframe"])
            clickPath = replace_field_values(
                clickPath, self.outputParameters, self)
            xpath = replace_field_values(
                param["xpath"], self.outputParameters, self)
            if xpath.find("point(") >= 0:  # 如果xpath中包含point()，说明是相对坐标的点击
                index = 0
                path = "//body"
            elif param["useLoop"]:  # 使用循环的情况下，传入的clickPath就是实际的xpath
                if xpath == "":
                    path = clickPath
                else:
                    path = "(" + clickPath + ")" + \
                           "[" + str(index + 1) + "]" + \
                           xpath
                    index = 0  # 如果是相对循环内元素的点击，在定位到元素后，index应该重置为0
                # element = loopElement
            else:
                index = 0
                path = xpath  # 不然使用元素定义的xpath
                # element = self.browser.find_element(
                #     By.XPATH, path, iframe=param["iframe"])
            elements = self.browser.find_elements(
                By.XPATH, path, iframe=param["iframe"])
            element = elements[index]
            if param["beforeJS"] != "":
                execute_code(2, param["beforeJS"],
                                  param["beforeJSWaitTime"], element, iframe=param["iframe"])
        except:
            recordLog("Cannot find element:" +
                               path + ", please try to set the wait time before executing this operation")
            recordLog("找不到要点击的元素:" + path + "，请尝试在执行此操作前设置等待时间")
        tempHandleNum = len(self.browser.window_handles())  # 记录之前的窗口位置
        try:
            click_way = int(param["clickWay"])
        except:
            click_way = 0
        try:
            newTab = int(param["newTab"])
        except:
            newTab = 0
        try:
            if xpath.find("point(") >= 0:  # 如果xpath中包含point()，说明是相对坐标的点击
                point = xpath.split("point(")[1].split(")")[0].split(",")
                x = int(point[0])
                y = int(point[1])
                # try:
                #     actions = ActionChains(self.browser)  # 实例化一个action对象
                #     actions.move_to_element(element).perform()
                #     actions.move_by_offset(x, y).perform()
                #     actions.click().perform()
                # except Exception as e:
                script = "document.elementFromPoint(" + str(x) + "," + str(y) + ").click();"
                self.browser.execute_script(script)
            elif click_way == 0:  # 用selenium的点击方法
                if self.render_type == SELENIUM:
                    try:
                        actions = ActionChains(self.browser)  # 实例化一个action对象
                        if newTab == 1:  # 在新标签页打开
                            # Ctrl + Click
                            actions.key_down(Keys.CONTROL).click(element).key_up(Keys.CONTROL).perform()
                        else:
                            actions.click(element).perform()
                    except Exception as e:
                        self.browser.execute_script("arguments[0].scrollIntoView();", element)
                        try:
                            actions = ActionChains(self.browser)  # 实例化一个action对象
                            actions.click(element).perform()
                        except Exception as e:
                            recordLog(f"Selenium点击元素{path}失败，将尝试使用JavaScript点击")
                            recordLog(f"Failed to click element {path} with Selenium, will try to click with JavaScript")
                            script = 'var result = document.evaluate(`' + path + \
                                '`, document, null, XPathResult.ANY_TYPE, null);for(let i=0;i<arguments[0];i++){result.iterateNext();} result.iterateNext().click();'
                            self.browser.execute_script(script, str(index))  # 用js的点击方法
                else:
                    self.browser.click_element(element=element)

            elif click_way == 1:  # 用js的点击方法
                script = 'var result = document.evaluate(`' + path + \
                         '`, document, null, XPathResult.ANY_TYPE, null);for(let i=0;i<arguments[0];i++){result.iterateNext();} result.iterateNext().click();'
                self.browser.execute_script(script, str(index))  # 用js的点击方法
            recordLog("点击元素|Click element: " + path)
        except TimeoutException:
            recordLog(
                'Time out after set seconds when loading clicked page')
            try:
                self.browser.execute_script('window.stop()')
            except:
                pass
        except Exception as e:
            # recordLog(
            #     "点击元素失败:" + path, "，请尝试将点击类型改为JavaScript点击后重试。")
            recordLog("Failed to click element:" + path,
                               ", please try to change the click type to JavaScript Click.")
            recordLog(e)

        # 弹窗处理
        if param["alertHandleType"] > 0:
            try:
                time.sleep(1.5)
                alert = self.browser.switch_to.alert
                alertHandleType = int(param["alertHandleType"])
                if alertHandleType == 1:
                    alert.accept()
                    recordLog("已点击确认|Clicked OK")
                elif alertHandleType == 2:
                    alert.dismiss()
                    recordLog("已点击取消|Clicked Cancel")
            except Exception as e:
                recordLog("找不到弹窗|Cannot find alert")

        # 点击后对该元素执行一段JavaScript代码
        try:
            if param["afterJS"] != "":
                element = self.browser.find_element(
                    By.XPATH, path, iframe=param["iframe"])
                execute_code(2, param["afterJS"],
                                  param["afterJSWaitTime"], element, iframe=param["iframe"])
        except:
            recordLog("Cannot find element:" + path)
            recordLog("找不到要点击的元素:" + path + "，请尝试在执行此操作前设置等待时间")
        waitTime = float(param["wait"]) + 0.01  # 点击之后等待
        try:
            waitType = int(param["waitType"])
        except:
            waitType = 0
        if waitType == 0:  # 固定等待时间
            time.sleep(waitTime)
        elif waitType == 1:  # 随机等待时间
            time.sleep(random.uniform(waitTime * 0.5, waitTime * 1.5))
        if tempHandleNum != len(self.browser.window_handles):  # 如果有新标签页的行为发生
            self.browser.switch_to.window(
                self.browser.window_handles[-1])  # 跳转到新的标签页
            self.history["handle"] = self.browser.current_window_handle
            try:
                self.history["index"] = self.browser.execute_script(
                    "return history.length")
            except TimeoutException:
                try:
                    self.browser.execute_script('window.stop()')
                except:
                    pass
                self.history["index"] = self.browser.execute_script(
                    "return history.length")
            except Exception as e:
                recordLog("History Length Error")
                self.history["index"] = 0
        else:
            try:
                self.history["index"] = self.browser.execute_script(
                    "return history.length")
            except TimeoutException:
                try:
                    self.browser.execute_script('window.stop()')
                except:
                    pass
                self.history["index"] = self.browser.execute_script(
                    "return history.length")
                # 如果打开了新窗口，切换到新窗口
            except Exception as e:
                recordLog("History Length Error")
                self.history["index"] = 0
        scrollDown(self, param)  # 根据参数配置向下滚动

def get_content(self, p, element):
        content = ""
        if p["contentType"] == 0:
            # 先处理特殊节点类型
            if p["nodeType"] == 2:
                if element.get_attribute("href") != None:
                    content = element.get_attribute("href")
                else:
                    content = ""
            elif p["nodeType"] == 3:
                if element.get_attribute("value") != None:
                    content = element.get_attribute("value")
                else:
                    content = ""
            elif p["nodeType"] == 4:  # 图片
                if element.get_attribute("src") != None:
                    content = element.get_attribute("src")
                else:
                    content = ""
                try:
                    downloadPic = p["downloadPic"]
                except:
                    downloadPic = 0
                if downloadPic == 1:
                    download_image(self, content, "Data/Task_" +
                                   str(self.id) + "/" + self.saveName + "/images", element)
            else:  # 普通节点
                if p["splitLine"] == 1:
                    text = extract_text_from_html(element.get_attribute('outerHTML'))
                    content = split_text_by_lines(text)
                else:
                    content = element.text
        elif p["contentType"] == 1:  # 只采集当期元素下的文本，不包括子元素
            if p["nodeType"] == 2:
                if element.get_attribute("href") != None:
                    content = element.get_attribute("href")
                else:
                    content = ""
            elif p["nodeType"] == 3:
                if element.get_attribute("value") != None:
                    content = element.get_attribute("value")
                else:
                    content = ""
            elif p["nodeType"] == 4:  # 图片
                if element.get_attribute("src") != None:
                    content = element.get_attribute("src")
                else:
                    content = ""
                try:
                    downloadPic = p["downloadPic"]
                except:
                    downloadPic = 0
                if downloadPic == 1:
                    download_image(self, content, "Data/Task_" +
                                   str(self.id) + "/" + self.saveName + "/images", element)
            else:
                command = 'var arr = [];\
                var content = arguments[0];\
                for(var i = 0, len = content.childNodes.length; i < len; i++) {\
                    if(content.childNodes[i].nodeType === 3){  \
                        arr.push(content.childNodes[i].nodeValue);\
                    }\
                }\
                var str = arr.join(" "); \
                return str;'
                content = self.browser.execute_script(command, element).replace(
                    "\n", "").replace("\\s+", " ")
        elif p["contentType"] == 2:
            content = element.get_attribute('innerHTML')
        elif p["contentType"] == 3:
            content = element.get_attribute('outerHTML')
        elif p["contentType"] == 4:
            # 获取元素的背景图片地址
            bg_url = element.value_of_css_property('background-image')
            # 清除背景图片地址中的多余字符
            bg_url = bg_url.replace('url("', '').replace('")', '')
            content = bg_url
        elif p["contentType"] == 5:
            content = self.browser.current_url
        elif p["contentType"] == 6:
            content = self.browser.title
        elif p["contentType"] == 7:
            # 获取整个网页的高度和宽度
            size = self.browser.get_window_size()
            width = size["width"]
            height = size["height"]
            # 调整浏览器窗口的大小
            self.browser.set_window_size(width, height)
            element.screenshot("Data/Task_" + str(self.id) + "/" + self.saveName +
                               "/" + str(time.time()) + ".png")
            # 截图完成后，将浏览器的窗口大小设置为原来的大小
            self.browser.set_window_size(width, height)
        elif p["contentType"] == 8:
            try:
                size = self.browser.get_window_size()
                width = size["width"]
                height = size["height"]
                screenshot = element.screenshot_as_png
                screenshot_stream = io.BytesIO(screenshot)
                # 使用Pillow库打开截图，并转换为灰度图像
                image = Image.open(screenshot_stream).convert('L')
                temp_name = "OCR_" + str(time.time()) + ".png"
                location = "Data/Task_" + \
                           str(self.id) + "/" + self.saveName + "/" + temp_name
                image.save(location)
                ocr = DdddOcr(show_ad=False)
                with open(location, 'rb') as f:
                    image_bytes = f.read()
                content = ocr.classification(image_bytes)
                os.remove(location)
                self.browser.set_window_size(width, height)
                # 使用Tesseract OCR引擎识别图像中的文本
                # content = pytesseract.image_to_string(image,  lang='chi_sim+eng')
            except Exception as e:
                # try:
                #     recordLog(e)
                #     recordLog("识别中文失败，尝试只识别英文")
                #     recordLog("Failed to recognize Chinese, try to recognize English only")
                #     screenshot = element.screenshot_as_png
                #     screenshot_stream = io.BytesIO(screenshot)
                #     # 使用Pillow库打开截图，并转换为灰度图像
                #     image = Image.open(screenshot_stream).convert('L')
                #     # 使用Tesseract OCR引擎识别图像中的文本
                #     # content = pytesseract.image_to_string(image,  lang='eng')
                # except Exception as e:
                content = "OCR Error"
                recordLog(e)
                # if sys.platform == "win32":
                #     recordLog("要使用OCR识别功能，你需要安装Tesseract-OCR并将其添加到环境变量PATH中（添加后需重启EasySpider）：https://blog.csdn.net/u010454030/article/details/80515501")
                #     recordLog("\nhttps://www.bilibili.com/video/BV1GP411y7u4/")
                # elif sys.platform == "darwin":
                #     recordLog(
                #         "注意以上错误，要使用OCR识别功能，你需要安装Tesseract-OCR并将其添加到环境变量PATH中（添加后需重启EasySpider）：https://zhuanlan.zhihu.com/p/146044810")
                # elif sys.platform == "linux":
                #     recordLog(
                #         "注意以上错误，要使用OCR识别功能，你需要安装Tesseract-OCR并将其添加到环境变量PATH中（添加后需重启EasySpider）：https://zhuanlan.zhihu.com/p/420259031")
                # else:
                #     recordLog("注意以上错误，要使用OCR识别功能，你需要安装Tesseract-OCR并将其添加到环境变量PATH中（添加后需重启EasySpider）：https://blog.csdn.net/u010454030/article/details/80515501")
                #     recordLog("\nhttps://www.bilibili.com/video/BV1GP411y7u4/")
                # recordLog("To use OCR, You need to install Tesseract-OCR and add it to the environment variable PATH (need to restart EasySpider after you put in PATH): https://tesseract-ocr.github.io/tessdoc/Installation.html")
        elif p["contentType"] == 9:
            content = execute_code(
                2, p["JS"], p["JSWaitTime"], element, iframe=p["iframe"])
        elif p["contentType"] == 12:  # 系统命令返回值
            content = execute_code(1, p["JS"], p["JSWaitTime"])
        elif p["contentType"] == 13:  # eval返回值
            content = execute_code(6, p["JS"], p["JSWaitTime"])
        elif p["contentType"] == 10:  # 下拉框选中的值
            try:
                select_element = Select(element)
                content = select_element.first_selected_option.get_attribute(
                    "value")
            except:
                content = ""
        elif p["contentType"] == 11:  # 下拉框选中的文本
            try:
                select_element = Select(element)
                content = select_element.first_selected_option.text
            except:
                content = ""
        elif p["contentType"] == 14:  # 元素属性值
            attribute_name = p["JS"]
            try:
                content = element.get_attribute(attribute_name)
            except:
                content = ""
        if content == None:
            content = ""
        return content
