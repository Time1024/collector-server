import shutil
import random
import string

from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.common.exceptions import StaleElementReferenceException
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import sys
from multiprocessing import freeze_support

from concurrent.futures import ThreadPoolExecutor
import threading

from .DataHandler import saveData, getData, clearOutputParameters, inputInfo
from .ElementHandler import moveToElement, clickElement
from .HistoryHandler import handleHistory
from .PageHandler import openPage, switchSelect, scrollDown
from ..const.const import SELENIUM, PLAYWRIGHT
from ..utils.StringUtil import replace_field_values, new_line
from ..utils.VerifyUtil import isnotnull
from ..utils.CodeUtil import *
from ..utils.EmailUtil import send_email

freeze_support()  # 防止无限死循环多开
try:
    from ddddocr import DdddOcr
    import onnxruntime

    onnxruntime.set_default_logger_severity(3)  # 隐藏onnxruntime的日志
except:
    print(
        "OCR recognition cannot be used in the current environment (ddddocr library is missing), please use the executor with ddddocr 'easyspider_executestage_full' to run the Task which requires OCR recognition.")
from urllib.parse import urljoin
from lxml import html

try:
    import pandas as pd
except:
    print(
        "Data deduplication cannot be used in the current environment (pandas library is missing), please use the executor with pandas 'easyspider_executestage_full' to run the Task which requires data deduplication.")
    time.sleep(1)

if sys.platform != "darwin":
    pass
desired_capabilities = DesiredCapabilities.CHROME
desired_capabilities["pageLoadStrategy"] = "none"


def customOperation(self, node, loopValue, loopPath, index):
    params = node["parameters"]
    if params["clear"] == 1:
        clearOutputParameters(self)
    codeMode = int(params["codeMode"])
    code = params["code"]
    output = ""
    max_wait_time = int(params["waitTime"])
    if codeMode == 2:  # 使用循环的情况下，传入的clickPath就是实际的xpath
        try:
            loopPath = replace_field_values(
                loopPath, self.outputParameters, self)
            elements = self.browser.find_elements(
                By.XPATH, loopPath, iframe=params["iframe"])
            element = elements[index]
            output = execute_code(self,
                                  codeMode, code, max_wait_time, element, iframe=params["iframe"])
        except:
            output = ""
            recordLog("JavaScript execution failed")
    elif codeMode == 3:
        self.BREAK = True
        recordLog("跳出循环|Break the loop")
    elif codeMode == 4:
        self.CONTINUE = True
        recordLog("跳过本次循环|Skip this loop")
    elif codeMode == 7:  # 暂停程序执行
        self.event.clear()
        recordLog(
            f"根据设置的自定义操作，任务已暂停，长按{self.service['pauseKey']}键继续执行...|Task paused according to custom operation, long press '{self.service['pauseKey']}' to continue...")
    elif codeMode == 8:  # 刷新页面
        self.browser.refresh()
        recordLog("根据设置的自定义操作，任务已刷新页面|Task refreshed page according to custom operation")
    elif codeMode == 9:  # 发送邮件
        send_email(node["parameters"]["emailConfig"])
    elif codeMode == 10:  # 清空所有字段值
        clearOutputParameters(self)
    elif codeMode == 11:  # 生成新的数据行
        line = new_line(self.outputParameters,
                        self.maxViewLength, self.outputParametersRecord, self.outputFormat)
        self.OUTPUT.append(line)
    elif codeMode == 12:  # 退出程序
        recordLog("根据设置的自定义操作，任务已退出|Task exited according to custom operation")
        saveData(self, exit=True)
        self.browser.quit()
        recordLog("正在清理临时用户目录……|Cleaning up temporary user directory...")
        try:
            shutil.rmtree(self.option["tmp_user_data_folder"])
        except:
            pass
        recordLog("清理完成！|Clean up completed!")
        os._exit(0)
    else:  # 0 1 5 6
        output = execute_code(self,
                              codeMode, code, max_wait_time, iframe=params["iframe"])
    recordASField = bool(params["recordASField"])
    # if recordASField:
    # recordLog("操作<" + node["title"] + ">的返回值为：" + output)
    # recordLog("The return value of operation <" + node["title"] + "> is: " + output)
    self.outputParameters[node["title"]] = output
    if recordASField and params["newLine"]:
        line = new_line(self.outputParameters,
                        self.maxViewLength, self.outputParametersRecord, self.outputFormat)
        self.OUTPUT.append(line)


def executeNode(self, nodeId, loopValue="", loopPath="", index=0):
    node = self.procedure[nodeId]
    # WebDriverWait(self.browser, 10).until
    # # 等待元素出现才进行操作，10秒内未出现则报错
    # (EC.visibility_of_element_located(
    #     (By.XPATH, node["parameters"]["xpath"])))
    try:
        if node["parameters"]["waitElement"] != "":
            waitElement = replace_field_values(
                node["parameters"]["waitElement"], self.outputParameters, self)
            waitElementTime = float(node["parameters"]["waitElementTime"])
            waitElementIframeIndex = node["parameters"]["waitElementIframeIndex"]
            recordLog(
                "Waiting for element to appear:", waitElement)
            if waitElementIframeIndex > 0:
                iframes = self.browser.find_elements(
                    By.CSS_SELECTOR, "iframe", iframe=False)
                iframe = iframes[waitElementIframeIndex - 1]
                self.browser.switch_to.frame(iframe)
            WebDriverWait(self.browser, waitElementTime).until(
                EC.presence_of_element_located((By.XPATH, waitElement))
            )
            if waitElementIframeIndex > 0:
                self.browser.switch_to.default_content()
    except Exception as e:
        if waitElement != "":
            recordLog("Timeout waiting for element to appear:",
                      waitElement, ", will continue to execute.")
            recordLog(e)
        recordLog("Wait element not found")
    recordLog("执行节点|Execute node:" + node["title"])
    try:
        # 根据不同选项执行不同操作
        if node["option"] == 0 or node["option"] == 10:  # root操作,条件分支操作
            for i in node["sequence"]:  # 从根节点开始向下读取
                executeNode(self, i, loopValue, loopPath, index)
        elif node["option"] == 1:  # 打开网页操作
            # if not (nodeId == 1 and self.service["cloudflare"] == 1):
            openPage(self, node["parameters"], loopValue)
            # time.sleep(20)
        elif node["option"] == 2:  # 点击元素
            clickElement(self, node["parameters"], loopValue, loopPath, index)
        elif node["option"] == 3:  # 提取数据
            # 针对提取数据操作，设置操作开始的步骤，用于不小心关闭后的恢复的增量采集
            if self.totalSteps >= self.startSteps:
                getData(self, node["parameters"], loopValue, node["isInLoop"],
                        parentPath=loopPath, index=index)
                saveData(self)
            else:
                # self.getDataStep += 1
                recordLog("跳过第" + str(self.totalSteps) + "次提取数据。")
                recordLog(
                    "Skip the " + str(self.totalSteps) + "th data extraction.")
            self.totalSteps += 1  # 总步数加一
        elif node["option"] == 4:  # 输入文字
            inputInfo(self, node["parameters"], loopValue)
        elif node["option"] == 5:  # 自定义操作
            customOperation(self, node, loopValue, loopPath, index)
            saveData(self)
        elif node["option"] == 6:  # 切换下拉框
            switchSelect(self, node["parameters"], loopValue)
        elif node["option"] == 7:  # 鼠标移动到元素上
            moveToElement(self, node["parameters"], loopValue, loopPath, index)
        elif node["option"] == 8:  # 循环
            loopExecute(self, node, loopValue, loopPath, index)  # 执行循环
        elif node["option"] == 9:  # 条件分支
            judgeExecute(self, node, loopValue, loopPath, index)
    except Exception as e:
        recordLog("Error executing node <" + node["title"] + ">, will continue to execute, error is:", e)

    # 执行完之后进行等待
    if node["option"] != 0 and node["option"] != 2:  # 点击元素操作单独定义等待时间操作
        waitTime = 0.01  # 默认等待0.01秒
        if node["parameters"]["wait"] >= 0:
            waitTime = node["parameters"]["wait"]
        try:
            waitType = int(node["parameters"]["waitType"])
        except:
            waitType = 0
        if waitType == 0:  # 固定等待时间
            time.sleep(waitTime)
        elif waitType == 1:  # 随机等待时间
            time.sleep(random.uniform(waitTime * 0.5, waitTime * 1.5))
    self.event.wait()  # 等待事件结束


def judgeExecute(self, node, loopElement, clickPath="", index=0):
    executeBranchId = 0  # 要执行的BranchId
    for i in node["sequence"]:
        cnode = self.procedure[i]  # 获得条件分支
        tType = int(cnode["parameters"]["class"])  # 获得判断条件类型
        if tType == 0:  # 什么条件都没有
            executeBranchId = i
            break
        elif tType == 1:  # 当前页面包含文本
            try:
                bodyText = self.browser.find_element(
                    By.CSS_SELECTOR, "body", iframe=cnode["parameters"]["iframe"]).text
                value = replace_field_values(
                    cnode["parameters"]["value"], self.outputParameters, self)
                if bodyText.find(value) >= 0:
                    executeBranchId = i
                    break
            except:  # 找不到元素下一个条件
                continue
        elif tType == 2:  # 当前页面包含元素
            try:
                xpath = replace_field_values(
                    cnode["parameters"]["value"], self.outputParameters, self)
                if self.browser.find_element(By.XPATH, xpath, iframe=cnode["parameters"]["iframe"]):
                    executeBranchId = i
                    break
            except:  # 找不到元素或者xpath写错了，下一个条件
                continue
        elif tType == 3:  # 当前循环元素包括文本
            try:
                value = replace_field_values(
                    cnode["parameters"]["value"], self.outputParameters, self)
                if loopElement.text.find(value) >= 0:
                    executeBranchId = i
                    break
            except:  # 找不到元素或者xpath写错了，下一个条件
                continue
        elif tType == 4:  # 当前循环元素包括元素
            try:
                xpath = replace_field_values(
                    cnode["parameters"]["value"][1:], self.outputParameters, self)
                if loopElement.find_element(By.XPATH, xpath):
                    executeBranchId = i
                    break
            except:  # 找不到元素或者xpath写错了，下一个条件
                continue
        elif tType <= 8:  # JS命令返回值
            if tType == 5:  # JS命令返回值等于
                output = execute_code(self,
                                      0, cnode["parameters"]["code"], cnode["parameters"]["waitTime"],
                                      iframe=cnode["parameters"]["iframe"])
            elif tType == 6:  # System
                output = execute_code(self,
                                      1, cnode["parameters"]["code"], cnode["parameters"]["waitTime"],
                                      iframe=cnode["parameters"]["iframe"])
            elif tType == 7:  # 针对当前循环项的JS命令返回值
                output = execute_code(self,
                                      2, cnode["parameters"]["code"], cnode["parameters"]["waitTime"], loopElement,
                                      iframe=cnode["parameters"]["iframe"])
            elif tType == 8:  # 针对当前循环项的System命令返回值
                output = execute_code(self,
                                      6, cnode["parameters"]["code"], cnode["parameters"]["waitTime"], loopElement,
                                      iframe=cnode["parameters"]["iframe"])
            try:
                if output.find("true") != -1:  # 如果返回值中包含true
                    code = 1
                else:
                    code = int(output)
            except:
                code = 0
            if code > 0:
                executeBranchId = i
                break
        elif tType == 101:
            code = execute_exec_code(self, cnode["parameters"]["code"], 'output')
            if code < 0:
                # print("skip course: " + self.outputParameters['course_name'])
                executeBranchId = i
                break
    if executeBranchId != 0:
        executeNode(self, executeBranchId, loopElement, clickPath, index)
    else:
        recordLog(
            "判断条件内所有条件分支的条件都不满足|None of the conditions in the judgment condition are met")


def loopExecute(self, node, loopValue, clickPath="", index=0):
    time.sleep(0.1)  # 第一次执行循环的时候强制等待1秒
    thisHandle = self.browser.current_window_handle  # 记录本次循环内的标签页的ID
    try:
        if self.render_type == SELENIUM:
            history_command = 'return history.length'
            thisHistoryLength = self.browser.execute_script(history_command)
        else:
            thisHistoryLength = 0
    except:
        thisHistoryLength = 0
    self.history["index"] = thisHistoryLength
    self.history["handle"] = thisHandle
    thisHistoryURL = self.browser.current_url
    # 快速提取处理
    if node["parameters"]["quickExtractable"]:
        self.browser.switch_to.default_content()  # 切换到主页面
        tree = html.fromstring(self.browser.page_source)
        if int(node["parameters"]["loopType"]) == 1:  # 不固定元素列表
            baseXPath = replace_field_values(node["parameters"]["baseXPath"], self.outputParameters, self)
            rows = tree.xpath(baseXPath)
        elif int(node["parameters"]["loopType"]) == 2:  # 固定元素列表
            rows = []
            for path in node["parameters"]["baseXPath"].split("\n"):
                baseXPath = replace_field_values(path, self.outputParameters, self)
                rows.extend(tree.xpath(baseXPath))

        for row in rows:
            if node["parameters"]["clear"] == 1:
                clearOutputParameters(self)
            for param in node["parameters"]["quickParams"]:
                xpath = replace_field_values(param["xpath"], self.outputParameters, self)
                content = row.xpath(xpath)
                try:
                    content = ' '.join(result.strip()
                                       for result in content if result.strip())
                    # 链接或者图片的情况下，合并链接相对路径为绝对路径
                    if param["nodeType"] == 2 or param["nodeType"] == 4:
                        base_url = self.browser.current_url
                        # 合并链接相对路径为绝对路径
                        content = urljoin(base_url, content)
                    if len(content) == 0:
                        content = param["default"]
                except:
                    content = param["default"]
                self.outputParameters[param["name"]] = content
            if node["parameters"]["newLine"]:
                line = new_line(self.outputParameters,
                                self.maxViewLength, self.outputParametersRecord, self.outputFormat)
                self.OUTPUT.append(line)
        saveData(self, )
    elif int(node["parameters"]["loopType"]) == 0:  # 单个元素循环
        # 无跳转标签页操作
        count = 0  # 执行次数
        bodyText = "-"
        while True:  # do while循环
            try:
                finished = False
                if node["parameters"]["exitCount"] == 0:
                    # newBodyText = self.browser.find_element(By.XPATH, node["parameters"]["exitElement"], iframe=node["parameters"]["iframe"]).text
                    # 用find_elements获取所有匹配到的文本
                    try:
                        exitElements = self.browser.find_elements(By.XPATH, node["parameters"]["exitElement"],
                                                                  iframe=node["parameters"]["iframe"])
                        newBodyText = ""
                        for exitElement in exitElements:
                            newBodyText += exitElement.text
                    except Exception as e:
                        recordLog(
                            f"设定的退出循环元素：{node['parameters']['exitElement']}的文本无法获取，本次循环将不再检测元素文本是否变化，将会继续执行，为解决此问题，您可以修改检测元素文本不变的元素为其他元素，或者将循环次数设定为固定次数大于0的值。")
                        recordLog(
                            f"The text of the exit loop element set: {node['parameters']['exitElement']} cannot be obtained, this loop will no longer check whether the text of the element has changed, and will continue to execute. To solve this problem, you can modify the element whose text does not change to other elements, or set the number of loops to a fixed number greater than 0.")
                        recordLog(e)
                        exitElements = []
                        # newBodyText为随机文本，保证一直执行
                        newBodyText = str(random.random())
                    if node["parameters"]["iframe"]:  # 如果标记了iframe
                        iframes = self.browser.find_elements(
                            By.CSS_SELECTOR, "iframe", iframe=False)
                        for iframe in iframes:
                            self.browser.switch_to.default_content()
                            self.browser.switch_to.frame(iframe)
                            iframe_text = super(self.browser.__class__, self.browser).find_element(
                                By.CSS_SELECTOR, "body").text  # 用super调用父类的方法
                            newBodyText += iframe_text
                            self.browser.switch_to.default_content()
                    if newBodyText == bodyText:  # 如果页面内容无变化
                        recordLog("页面已检测不到新内容，停止循环。")
                        recordLog(
                            "No new content detected on the page, stop loop.")
                        finished = True
                        break
                    else:
                        recordLog("检测到页面变化，继续循环。")
                        recordLog(
                            "Page changed detected, continue loop.")
                        bodyText = newBodyText
                xpath = replace_field_values(
                    node["parameters"]["xpath"], self.outputParameters, self)
                # recordLog("循环元素|Loop element:", xpath)
                element = self.browser.find_element(
                    By.XPATH, xpath, iframe=node["parameters"]["iframe"])
                for i in node["sequence"]:  # 挨个执行操作
                    executeNode(self, i, element, xpath, 0)
                    if self.BREAK or self.CONTINUE:  # 如果有break操作，下面的操作不执行
                        self.CONTINUE = False
                        break
                if self.BREAK:  # 如果有break操作，退出循环
                    self.BREAK = False
                    finished = True
                    break
                finished = True
            except NoSuchElementException:
                # except:
                recordLog("Single loop element not found: ",
                          xpath)
                recordLog("找不到要循环的单个元素: ", xpath)
                for i in node["sequence"]:  # 不带点击元素的把剩余的如提取数据的操作执行一遍
                    if node["option"] != 2:
                        executeNode(self,
                                    i, None, xpath, 0)
                finished = True
                break  # 如果找不到元素，退出循环
            finally:
                if not finished:
                    recordLog("\n\n-------Retrying-------\n\n")
                    recordLog("-------Retrying-------: ",
                              node["parameters"]["xpath"])
                    for i in node["sequence"]:  # 不带点击元素的把剩余的如提取数据的操作执行一遍
                        if node["option"] != 2:
                            executeNode(self,
                                        i, None, xpath, 0)
                    break  # 如果找不到元素，退出循环
            count = count + 1
            recordLog("Page: ", count)
            # recordLog(node["parameters"]["exitCount"], "-------")
            if node["parameters"]["exitCount"] == count:  # 如果达到设置的退出循环条件的话
                break
            if int(node["parameters"]["breakMode"]) > 0:  # 如果设置了退出循环的脚本条件
                output = execute_code(self, int(
                    node["parameters"]["breakMode"]) - 1, node["parameters"]["breakCode"],
                                      node["parameters"]["breakCodeWaitTime"],
                                      iframe=node["parameters"]["iframe"])
                code = get_output_code(output)
                if code <= 0:
                    break
    elif int(node["parameters"]["loopType"]) == 1:  # 不固定元素列表
        try:
            xpath = replace_field_values(
                node["parameters"]["xpath"], self.outputParameters, self)
            elements = self.browser.find_elements(By.XPATH,
                                                  xpath, iframe=node["parameters"]["iframe"])
            # recordLog("循环元素|Loop element:", xpath)
            if len(elements) == 0:
                recordLog("Loop element not found: ",
                          xpath)
                recordLog("找不到循环元素：", xpath)
            index = 0
            skipCount = node["parameters"]["skipCount"]
            while index < len(elements):
                if index < skipCount:
                    index += 1
                    recordLog("跳过第" + str(index) + "个元素")
                    recordLog("Skip the " + str(index) + "th element")
                    continue
                try:
                    element = elements[index]
                    # element_text = element.text
                except StaleElementReferenceException:  # 如果元素已经失效，重试
                    recordLog("元素已失效，重新获取元素|Element has expired, reacquiring element")
                    elements = self.browser.find_elements(By.XPATH,
                                                          xpath, iframe=node["parameters"]["iframe"])
                    element = elements[index]
                for i in node["sequence"]:  # 挨个顺序执行循环里所有的操作
                    executeNode(self, i, element,
                                xpath, index)
                    if self.BREAK or self.CONTINUE:  # 如果有break操作，下面的操作不执行
                        self.CONTINUE = False
                        break
                if self.BREAK:
                    self.BREAK = False
                    break
                index, elements = handleHistory(self, node, xpath, thisHandle, thisHistoryURL, thisHistoryLength, index,
                                                elements=elements)
                if int(node["parameters"]["breakMode"]) > 0:  # 如果设置了退出循环的脚本条件
                    output = execute_code(self, int(
                        node["parameters"]["breakMode"]) - 1, node["parameters"]["breakCode"],
                                          node["parameters"]["breakCodeWaitTime"],
                                          iframe=node["parameters"]["iframe"])
                    code = get_output_code(output)
                    if code <= 0:
                        break
                index = index + 1
        except NoSuchElementException:
            recordLog("Loop element not found: ", xpath)
            recordLog("找不到循环元素：", xpath)
        except Exception as e:
            raise
    elif int(node["parameters"]["loopType"]) == 2:  # 固定元素列表
        # 千万不要忘了分割！！
        paths = node["parameters"]["pathList"].split("\n")
        # for path in node["parameters"]["pathList"].split("\n"):
        index = 0
        skipCount = node["parameters"]["skipCount"]
        while index < len(paths):
            if index < skipCount:
                index += 1
                recordLog("跳过第" + str(index) + "个元素")
                recordLog("Skip the " + str(index) + "th element")
                continue
            path = paths[index]
            try:
                path = replace_field_values(
                    path, self.outputParameters, self)
                element = self.browser.find_element(
                    By.XPATH, path, iframe=node["parameters"]["iframe"])
                # recordLog("循环元素|Loop element:", path)
                for i in node["sequence"]:  # 挨个执行操作
                    executeNode(self, i, element, path, 0)
                    if self.BREAK or self.CONTINUE:  # 如果有break操作，下面的操作不执行
                        self.CONTINUE = False
                        break
                if self.BREAK:
                    self.BREAK = False
                    break
                index, element = handleHistory(self, node, path, thisHandle, thisHistoryURL, thisHistoryLength, index,
                                               element)
            except NoSuchElementException:
                recordLog("Loop element not found: ", path)
                recordLog("找不到循环元素：", path)
                index += 1
                continue  # 循环中找不到元素就略过操作
            except Exception as e:
                raise
            if int(node["parameters"]["breakMode"]) > 0:  # 如果设置了退出循环的脚本条件
                output = execute_code(self, int(
                    node["parameters"]["breakMode"]) - 1, node["parameters"]["breakCode"],
                                      node["parameters"]["breakCodeWaitTime"],
                                      iframe=node["parameters"]["iframe"])
                code = get_output_code(output)
                if code <= 0:
                    break
            index = index + 1
    elif int(node["parameters"]["loopType"]) == 3:  # 固定文本列表
        textList = node["parameters"]["textList"].split("\n")
        if len(textList) == 1:  # 如果固定文本列表只有一行，现在就可以替换变量
            textList = replace_field_values(
                node["parameters"]["textList"], self.outputParameters, self).split("\n")
        skipCount = node["parameters"]["skipCount"]

        index = 0
        max_workers = 5

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = []

            for text in textList:
                if index < skipCount:
                    index += 1
                    recordLog("跳过第" + str(index) + "个文本")
                    recordLog("Skip the " + str(index) + "th text")
                    continue
                print("start run task: ", index)
                index += 1
                futures.append(executor.submit(loopText, self, node, text))
                # is_break = loopText(self, node, text)
                # if is_break:
                #     break
                # index, _ = handleHistory(self, node, "", thisHandle, thisHistoryURL, thisHistoryLength, index)
            for future in futures:
                print("future result:")
                print(future.result())
    elif int(node["parameters"]["loopType"]) == 4:  # 固定网址列表
        # tempList = node["parameters"]["textList"].split("\r\n")
        urlList = list(
            filter(isnotnull, node["parameters"]["textList"].split("\n")))  # 去空行
        if len(urlList) == 1:  # 如果固定网址列表只有一行，现在就可以替换变量
            urlList = replace_field_values(
                node["parameters"]["textList"], self.outputParameters, self).split("\n")
        skipCount = node["parameters"]["skipCount"]
        index = 0
        for url in urlList:
            if index < skipCount:
                index += 1
                recordLog("跳过第" + str(index) + "个网址")
                recordLog("Skip the " + str(index) + "th url")
                continue
            url = replace_field_values(url, self.outputParameters, self)
            # recordLog("当前循环网址|Current loop url:", url)
            for i in node["sequence"]:
                executeNode(self, i, url, "", 0)
                if self.BREAK or self.CONTINUE:  # 如果有break操作，下面的操作不执行
                    self.CONTINUE = False
                    break
            if self.BREAK:
                self.BREAK = False
                break
            if int(node["parameters"]["breakMode"]) > 0:  # 如果设置了退出循环的脚本条件
                output = execute_code(self, int(
                    node["parameters"]["breakMode"]) - 1, node["parameters"]["breakCode"],
                                      node["parameters"]["breakCodeWaitTime"],
                                      iframe=node["parameters"]["iframe"])
                code = get_output_code(output)
                if code <= 0:
                    break
    elif int(node["parameters"]["loopType"]) <= 7:  # 命令返回值
        while True:  # do while循环
            if int(node["parameters"]["loopType"]) == 5:  # JS
                output = execute_code(self,
                                      0, node["parameters"]["code"], node["parameters"]["waitTime"],
                                      iframe=node["parameters"]["iframe"])
            elif int(node["parameters"]["loopType"]) == 6:  # System
                output = execute_code(self,
                                      1, node["parameters"]["code"], node["parameters"]["waitTime"],
                                      iframe=node["parameters"]["iframe"])
            elif int(node["parameters"]["loopType"]) == 7:  # Python
                output = execute_code(self,
                                      6, node["parameters"]["code"], node["parameters"]["waitTime"],
                                      iframe=node["parameters"]["iframe"])
            code = get_output_code(output)
            if code <= 0:
                break
            for i in node["sequence"]:  # 挨个执行操作
                executeNode(self, i, code, node["parameters"]["xpath"], 0)
                if self.BREAK or self.CONTINUE:  # 如果有break操作，下面的操作不执行
                    self.CONTINUE = False
                    break
            if self.BREAK:
                self.BREAK = False
                break
    self.history["index"] = thisHistoryLength
    self.history["handle"] = self.browser.current_window_handle
    scrollDown(self, node["parameters"])


# 固定文本列表循环
def loopText(self, node, text) -> string:
    # textList = node["parameters"]["textList"].split("\n")
    # if len(textList) == 1:  # 如果固定文本列表只有一行，现在就可以替换变量
    #     textList = replace_field_values(
    #         node["parameters"]["textList"], self.outputParameters, self).split("\n")
    # skipCount = node["parameters"]["skipCount"]
    # index = 0
    # for text in textList:
    text = replace_field_values(text, self.outputParameters, self)
    # recordLog("当前循环文本|Current loop text:", text)
    for i in node["sequence"]:  # 挨个执行操作
        executeNode(self, i, text, "", 0)
        if self.BREAK or self.CONTINUE:  # 如果有break操作，下面的操作不执行
            self.CONTINUE = False
            break
    if self.BREAK:
        self.BREAK = False
        return "break"
        # break
    if int(node["parameters"]["breakMode"]) > 0:  # 如果设置了退出循环的脚本条件
        output = execute_code(self, int(
            node["parameters"]["breakMode"]) - 1, node["parameters"]["breakCode"],
                              node["parameters"]["breakCodeWaitTime"],
                              iframe=node["parameters"]["iframe"])
        code = get_output_code(output)
        if code <= 0:
            # break
            return "break"
