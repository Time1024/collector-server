import json

import html2text
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.common.exceptions import StaleElementReferenceException, InvalidSelectorException
from selenium.common.exceptions import TimeoutException
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from playwright.sync_api import TimeoutError
import re
import sys
import time
from multiprocessing import freeze_support
import pdfkit
import random

from .ElementHandler import get_content
from ..config.kafka.kafka_producer import sendMsg
from ..utils.CodeUtil import execute_code, execute_exec_code
from ..utils.LogUtil import print_and_log
from ..utils.dataoutput.FileTypeOutput import *
from ..utils.StringUtil import new_line, replace_field_values
freeze_support()  # 防止无限死循环多开
try:
    from ddddocr import DdddOcr
    import onnxruntime
    onnxruntime.set_default_logger_severity(3)  # 隐藏onnxruntime的日志
except:
    print("OCR识别无法在当前环境下使用（ddddocr库缺失），请使用完整版执行器easyspider_executestage_full来运行需要OCR识别的任务。")
    print("OCR recognition cannot be used in the current environment (ddddocr library is missing), please use the executor with ddddocr 'easyspider_executestage_full' to run the Task which requires OCR recognition.")
from urllib.parse import urljoin
from lxml import etree

try:
    import pandas as pd
except:
    print("数据去重无法在当前环境下使用（pandas库缺失），请使用完整版执行器easyspider_executestage_full来运行需要去重的任务。")
    print("Data deduplication cannot be used in the current environment (pandas library is missing), please use the executor with pandas 'easyspider_executestage_full' to run the Task which requires data deduplication.")
    time.sleep(1)

# import numpy
# import pytesseract
# import uuid
if sys.platform != "darwin":
    pass
desired_capabilities = DesiredCapabilities.CHROME
desired_capabilities["pageLoadStrategy"] = "none"

def readFromExcel(self, inputExcel):
    if inputExcel == "":
        return 0
    try:
        workbook = load_workbook(inputExcel)
    except:
        print_and_log("读取Excel失败，将会使用默认参数执行任务，请检查文件路径是否正确：",
                           os.path.abspath(inputExcel))
        print_and_log(
            "Failed to read Excel, will execute the Task with default parameters, please check if the file path is correct: ",
            os.path.abspath(inputExcel))
        time.sleep(5)
        return 0

    sheet_name_list = workbook.sheetnames
    sheet = workbook[sheet_name_list[0]]
    data = []

    for row in sheet.iter_rows(values_only=True):
        data.append(list(row))

    result = list(zip(*data))
    result_dict = {}
    for row in result:
        key = row[0]
        values = [str(val) for val in row[1:] if val is not None]
        result_dict.setdefault(key, []).extend([values])

    data = {}
    for key, arr in result_dict.items():
        result = []
        for cols in zip(*arr):
            result.append("~".join(cols))
        data[key] = result

    try:
        if "urlList_0" in data.keys():
            self.links = data["urlList_0"]
    except:
        self.links = "about:blank"
    task = self.service
    for key, value in data.items():
        for i in range(len(task["inputParameters"])):
            if key == task["inputParameters"][i]["name"]:
                nodeId = int(task["inputParameters"][i]["nodeId"])
                node = task["graph"][nodeId]
                value = "\r\n".join(value)
                if node["option"] == 1:
                    node["parameters"]["links"] = value
                elif node["option"] == 4:
                    node["parameters"]["value"] = value
                elif node["option"] == 8 and node["parameters"]["loopType"] == 0:
                    node["parameters"]["exitCount"] = int(value)
                elif node["option"] == 8:
                    node["parameters"]["textList"] = value
                break
    print_and_log("已从Excel读取输入参数，覆盖了原有输入参数。")
    print_and_log(
        "Already read input parameters from Excel and overwrite the original input parameters.")

def removeDuplicateData(self):
        try:
            removeDuplicateData = self.service["removeDuplicate"]
        except:
            removeDuplicateData = 0
        if removeDuplicateData == 1:
            print_and_log("正在去除重复数据，请稍后……")
            print_and_log("Removing duplicate data, please wait...")
            if self.outputFormat == "csv" or self.outputFormat == "txt" or self.outputFormat == "json" or self.outputFormat == "xlsx":
                file_name = "Data/Task_" + \
                            str(self.id) + "/" + self.saveName + \
                            '.' + self.outputFormat
                if self.outputFormat == "csv" or self.outputFormat == "txt":
                    df = pd.read_csv(file_name)
                    df.drop_duplicates(inplace=True)
                    df.to_csv(file_name, index=False)
                elif self.outputFormat == "xlsx":
                    df = pd.read_excel(file_name)
                    df.drop_duplicates(inplace=True)
                    df.to_excel(file_name, index=False)
                elif self.outputFormat == "json":
                    df = pd.read_json(file_name)
                    df.drop_duplicates(inplace=True)
                    df.to_json(file_name, orient="records", force_ascii=False)
            elif self.outputFormat == "mysql":
                self.mysql.remove_duplicate_data()
            print_and_log("去重完成。")
            print_and_log("Duplicate data removed.")

def saveData(self, exit=False):
        # 每save_threshold条保存一次
        if exit == True or len(self.OUTPUT) >= self.save_threshold:
            # # 写入日志
            # # self.recordLog("持久化存储数据/Persistently store data")
            # if self.log:
            #     with open("Data/Task_" + str(self.id) + "/" + self.saveName + '.log', 'a',
            #               encoding='utf-8-sig') as file_obj:
            #         file_obj.write(self.logs.getvalue())
            #         file_obj.close()
            # # 写入已执行步数
            # with open("Data/Task_" + str(self.id) + "/" + self.saveName + '_steps.txt', 'w',
            #           encoding='utf-8-sig') as file_obj:
            #     file_obj.write(str(self.totalSteps + 1))
            #     file_obj.close()
            # # 写入数据
            # if self.outputFormat == "csv" or self.outputFormat == "txt":
            #     file_name = "Data/Task_" + \
            #                 str(self.id) + "/" + self.saveName + \
            #                 '.' + self.outputFormat
            #     write_to_csv(file_name, self.OUTPUT,
            #                  self.outputParametersRecord)
            # elif self.outputFormat == "xlsx":
            #     file_name = "Data/Task_" + \
            #                 str(self.id) + "/" + self.saveName + '.xlsx'
            #     write_to_excel(
            #         file_name, self.OUTPUT, self.outputParametersTypes, self.outputParametersRecord)
            # elif self.outputFormat == "json":
            #     file_name = "Data/Task_" + \
            #                 str(self.id) + "/" + self.saveName + '.json'
            #     write_to_json(file_name, self.OUTPUT, self.outputParametersTypes,
            #                   self.outputParametersRecord, self.outputParameters.keys())
            # elif self.outputFormat == "mysql":
            #     self.mysql.write_to_mysql(
            #         self.OUTPUT, self.outputParametersRecord, self.outputParametersTypes)

            if self.outputFormat == "mhtml":
                # save_page_as_md(self)
                # save_page_as_pdf(self)
                save_page_as_mhtml(self)
            elif self.outputFormat == "kafka":

                if self.topic == '':
                    self.topic = "defaultTopic"
                # 这里只取最终结果，其他信息不用
                result = ''
                if len(self.OUTPUT) > 0:
                    result = self.OUTPUT[0]
                else:
                    return
                msg = json.dumps(result, ensure_ascii=False)
                print("kafka topic: " + self.topic + ", kafka msg: " + msg)
                sendMsg(self.topic, msg)

            self.OUTPUT = []
            self.logs.truncate(0)  # 清空日志
            self.logs.seek(0)  # 清空日志

def inputInfo(self, param, loopValue):
        time.sleep(0.1)  # 输入之前等待0.1秒
        try:
            xpath = replace_field_values(
                param["xpath"], self.outputParameters, self)
            textbox = self.browser.find_element(
                By.XPATH, xpath, iframe=param["iframe"])
            #     textbox.send_keys(Keys.CONTROL, 'a')
            #     textbox.send_keys(Keys.BACKSPACE)
            execute_code(self,2, param["beforeJS"], param["beforeJSWaitTime"], textbox, iframe=param["iframe"])  # 执行前置JS
            # Send the HOME key
            textbox.send_keys(Keys.HOME)
            # Send the SHIFT + END key combination
            textbox.send_keys(Keys.SHIFT, Keys.END)
            # Send the DELETE key
            textbox.send_keys(Keys.DELETE)
            value = ""
            if param["useLoop"]:
                value = loopValue
            else:
                value = param["value"]
            # 将value中的Field[""]替换为outputParameters中的键值
            # pattern = r'Field\["([^"]+)"\]'
            try:
                # replaced_text = re.sub(
                    # pattern, lambda match: self.outputParameters.get(match.group(1), ''), value)
                replaced_text = replace_field_values(value, self.outputParameters, self)
                replaced_text = re.sub(
                    '<enter>', '', replaced_text, flags=re.IGNORECASE)
            except:
                replaced_text = value
            index = param["index"]
            if index != 0:
                try:
                    replaced_text = replaced_text.split("~")[index - 1]
                except:
                    print_and_log("取值失败，可能是因为取值索引超出范围，将使用整个文本值")
                    print_and_log(
                        "Failed to get value, maybe because the index is out of range, will use the entire text value")
            textbox.send_keys(replaced_text)
            if value.lower().find("<enter>") >= 0:
                textbox.send_keys(Keys.ENTER)
            self.recordLog("输入文字|Input text: " +
                           replaced_text + " to " + xpath)
            execute_code(
                2, param["afterJS"], param["afterJSWaitTime"], textbox, iframe=param["iframe"])  # 执行后置js
        except:
            print_and_log("Cannot find input box element:" +
                               xpath + ", please try to set the wait time before executing this operation")
            print_and_log("找不到输入框元素:" + xpath + "，请尝试在执行此操作前设置等待时间")

def clearOutputParameters(self):
        for key in self.outputParameters:
            self.outputParameters[key] = ""
        self.recordLog("清空输出参数|Clear output parameters")

    # 提取数据操作
def getData(self, param, loopElement, isInLoop=True, parentPath="", index=0):
    parentPath = replace_field_values(
        parentPath, self.outputParameters, self)
    if param["clear"] == 1:
        self.clearOutputParameters()
    try:
        pageHTML = etree.HTML(self.browser.page_source)
    except:
        pageHTML = etree.HTML("")
    if loopElement != "":  # 只在数据在循环中提取时才需要获取循环元素
        try:
            loopElementOuterHTML = loopElement.get_attribute('outerHTML')
        except:
            try:  # 循环点击每个链接如果没有新标签页打开，loopElement会丢失，此时需要重新获取
                elements = self.browser.find_elements(
                    By.XPATH, parentPath, iframe=param["params"][0]["iframe"])
                loopElement = elements[index]
                loopElementOuterHTML = loopElement.get_attribute(
                    'outerHTML')
            except:
                loopElementOuterHTML = ""
    else:
        loopElementOuterHTML = ""
    loopElementHTML = etree.HTML(loopElementOuterHTML)
    for p in param["params"]:
        if p["optimizable"]:
            # 如果有默认值
            if p.get("exec", '') != '':
                # local_vars = {'params': self.outputParameters, 'time': time}
                # exec(p["exec"], globals(), local_vars)
                # self.outputParameters[p['name']] = local_vars.get(p['name'], '')
                output = execute_exec_code(self, p["exec"], p['name'])
                self.outputParameters[p['name']] = output
                continue
            try:
                relativeXPath = replace_field_values(
                    p["relativeXPath"], self.outputParameters, self)
                # 只有当前环境不变变化才可以快速提取数据
                if self.browser.iframe_env != p["iframe"]:
                # if p["iframe"] or self.browser.iframe_env != p["iframe"]: # 如果是iframe，则不能快速提取数据，主要是各个上下文的iframe切换，但一般不会有人这么做
                    p["optimizable"] = False
                    continue
                # relativeXPath = relativeXPath.lower()
                # relativeXPath = lowercase_tags_in_xpath(relativeXPath)
                # 已经有text()或@href了，不需要再加
                content_type = ""
                if relativeXPath.find("/@href") >= 0 or relativeXPath.find("/text()") >= 0 or relativeXPath.find(
                        "::text()") >= 0:
                    content_type = ""
                elif p["nodeType"] == 2:
                    content_type = "//@href"
                elif p["nodeType"] == 4:
                    content_type = "//@src"
                elif p["contentType"] == 1:
                    content_type = "/text()"
                elif p["contentType"] == 0:
                    content_type = "//text()"
                xpath = relativeXPath + content_type
                if p["relative"]:
                    # if relativeXPath == "":
                    #     content = [loopElementHTML]
                    # else:
                    # 如果字串里有//即子孙查找，则不动语句
                    if relativeXPath.find("//") >= 0:
                        if xpath.startswith("/"):
                            full_path = "(" + parentPath + ")" + \
                                        "[" + str(index + 1) + "]" + \
                                        relativeXPath + content_type
                        else:  # 如果是id()这种形式，不需要包parentPath
                            full_path = xpath
                        try:
                            content = pageHTML.xpath(full_path)
                        except:
                            content = []
                    # 如果是id()这种形式，不需要包/html/body
                    elif not relativeXPath.startswith("/"):
                        try:
                            content = loopElementHTML.xpath(xpath)
                        except:
                            content = []
                    else:
                        content = loopElementHTML.xpath(
                            "/html/body/" + loopElementHTML[0][0].tag + xpath)
                else:
                    # 如果是id()或(//div)[1]这种形式，不需要包/html/body
                    if xpath.find("/body") < 0 and xpath.startswith("/"):
                        xpath = "/html/body" + xpath
                    content = pageHTML.xpath(xpath)
                if len(content) > 0:
                    # html = etree.tostring(content[0], encoding='utf-8').decode('utf-8')
                    # 拼接所有文本内容并去掉两边的空白
                    content = ' '.join(result.strip()
                                       for result in content if result.strip())
                    if p["nodeType"] == 2 or p["nodeType"] == 4:
                        base_url = self.browser.current_url
                        # 合并链接相对路径为绝对路径
                        content = urljoin(base_url, content)
                else:
                    content = p["default"]
                    if not self.dataNotFoundKeys[p["name"]]:
                        print_and_log(
                            'Element %s not found with parameter name %s when extracting data, use default, this error will only show once' % (
                                relativeXPath, p["name"]))
                        print_and_log(
                            "提取数据操作时，字段名 %s 对应XPath %s 未找到，使用默认值，本字段将不再重复报错" % (
                                p["name"], relativeXPath))
                        self.dataNotFoundKeys[p["name"]] = True
            except Exception as e:
                if not self.dataNotFoundKeys[p["name"]]:
                    print_and_log(
                        'Element %s not found with parameter name %s when extracting data, use default, this error will only show once' % (
                            relativeXPath, p["name"]))
                    print_and_log(
                        "提取数据操作时，字段名 %s 对应XPath %s 未找到（请查看原因，如是否翻页太快页面元素未加载出来），使用默认值，本字段将不再重复报错" % (
                            p["name"], relativeXPath))
                    self.dataNotFoundKeys[p["name"]] = True
            try:
                self.outputParameters[p["name"]] = content
            except:
                self.outputParameters[p["name"]] = p["default"]
    # 对于不能优化的操作，使用selenium执行
    for p in param["params"]:
        if not p["optimizable"]:
            # 如果有默认值
            if p.get("exec", '') != '':
                output = execute_exec_code(self, p["exec"], p['name'])
                self.outputParameters[p['name']] = output
                continue
            content = ""
            relativeXPath = replace_field_values(
                p["relativeXPath"], self.outputParameters, self)
            if not (p["contentType"] == 5 or p["contentType"] == 6):  # 如果不是页面标题或URL，去找元素
                try:
                    # relativeXPath = relativeXPath.lower()
                    # relativeXPath = lowercase_tags_in_xpath(relativeXPath)
                    if p["relative"]:  # 是否相对xpath
                        if relativeXPath == "":  # 相对xpath有时候就是元素本身，不需要二次查找
                            element = loopElement
                        else:
                            # 如果字串里有//即子孙查找，则不动语句
                            if relativeXPath.find("//") >= 0:
                                # full_path = "(" + parentPath + \
                                #     relativeXPath + ")" + \
                                #     "[" + str(index + 1) + "]"
                                full_path = "(" + parentPath + ")" + \
                                            "[" + str(index + 1) + "]" + \
                                            relativeXPath
                                element = self.browser.find_element(
                                    By.XPATH, full_path, iframe=p["iframe"])
                            else:
                                element = loopElement.find_element(By.XPATH,
                                                                   relativeXPath[1:])
                    else:
                        element = self.browser.find_element(
                            By.XPATH, relativeXPath, iframe=p["iframe"])
                except (
                NoSuchElementException, InvalidSelectorException, StaleElementReferenceException,
                ValueError) as e:  # 找不到元素的时候，使用默认值
                    # print_and_log(p)
                    try:
                        content = p["default"]
                    except Exception as e:
                        content = ""
                    self.outputParameters[p["name"]] = content
                    try:
                        if not self.dataNotFoundKeys[p["name"]]:
                            print_and_log(
                                'Element %s not found with parameter name %s when extracting data, use default, this error will only show once' % (
                                    relativeXPath, p["name"]))
                            print_and_log(
                                "提取数据操作时，字段名 %s 对应XPath %s 未找到，使用默认值，本字段将不再重复报错" % (
                                    p["name"], relativeXPath))
                            self.dataNotFoundKeys[p["name"]] = True
                    except:
                        pass
                    continue
                except (TimeoutException, TimeoutError) as e:  # 超时的时候设置超时值
                    print_and_log(
                        'Time out after set seconds when getting data')
                    try:
                        self.browser.execute_script('window.stop()')
                    except:
                        pass
                    if p["relative"]:  # 是否相对xpath
                        if relativeXPath == "":  # 相对xpath有时候就是元素本身，不需要二次查找
                            element = loopElement
                        else:
                            element = loopElement.find_element(By.XPATH,
                                                               relativeXPath[1:])
                    else:
                        element = self.browser.find_element(
                            By.XPATH, relativeXPath, iframe=p["iframe"])
                    # rt.end()
            else:
                element = self.browser.find_element(
                    By.XPATH, "//body", iframe=p["iframe"])
            try:
                execute_code(
                    2, p["beforeJS"], p["beforeJSWaitTime"], element, iframe=p["iframe"])  # 执行前置js
                content = get_content(p, element)
            except (StaleElementReferenceException, ValueError):  # 发生找不到元素的异常后，等待几秒重新查找
                self.recordLog(
                    'StaleElementReferenceException: ' + relativeXPath)
                time.sleep(3)
                try:
                    if p["relative"]:  # 是否相对xpath
                        if relativeXPath == "":  # 相对xpath有时候就是元素本身，不需要二次查找
                            element = loopElement
                            self.recordLog(
                                'StaleElementReferenceException: loopElement')
                        else:
                            element = loopElement.find_element(By.XPATH,
                                                               relativeXPath[1:])
                            self.recordLog(
                                'StaleElementReferenceException: loopElement+relativeXPath')
                    else:
                        element = self.browser.find_element(
                            By.XPATH, relativeXPath, iframe=p["iframe"])
                        self.recordLog(
                            'StaleElementReferenceException: relativeXPath')
                    content = get_content(p, element)
                except (StaleElementReferenceException, ValueError):
                    self.recordLog(
                        'StaleElementReferenceException: ' + relativeXPath)
                    continue  # 再出现类似问题直接跳过
            self.outputParameters[p["name"]] = content
            execute_code(
                2, p["afterJS"], p["afterJSWaitTime"], element, iframe=p["iframe"])  # 执行后置JS

    # 生成一些公共参数
    self.outputParameters['SourceUrl'] = self.links


    if param["recordASField"] > 0 and param["newLine"]:
        line = new_line(self.outputParameters,
                        self.maxViewLength, self.outputParametersRecord)
        self.OUTPUT.append(line)


# 保存整个网页为markdown
def save_page_as_md(self):
    dir = 'D:\\tmp\\file0806\\'
    file_path = dir + str(time.time()) + '_output.md'
    # 获取 HTML 内容
    page_html = self.browser.page_source

    # 创建 HTML 到 Markdown 的转换器
    h2t = html2text.HTML2Text()
    h2t.ignore_links = False  # 保持链接
    h2t.ignore_images = False  # 保持图片

    # 将 HTML 转换为 Markdown
    markdown_text = h2t.handle(page_html)

    # 保存为 .md 文件
    with open(file_path, 'w', encoding='utf-8') as md_file:
        md_file.write(markdown_text)

def save_page_as_pdf(self):
    dir = 'D:\\tmp\\file0806\\'
    file_path = dir + str(time.time()) + '_output.pdf'
    # 获取 HTML 内容
    page_html = self.browser.page_source
    time.sleep(10)
    pdfkit.from_string(page_html, file_path, options={"enable-local-file-access": ""})
    print("save html as pdf: " + file_path)
    time.sleep(20)

def save_page_as_mhtml(self):
    # 读取文件路径，没有则创建
    if len(self.OUTPUT) > 0:
        result = self.OUTPUT[0]
    else:
        return
    parent_path = result['file_path']
    if parent_path == '':
        parent_path = 'D:\\tmp\\file0806_null\\'
    if not os.path.exists(parent_path):
        os.makedirs(parent_path)

    if result['course_name'] == 'AI 大模型项目落地实战':
        return

    # 读取文件名
    name = result['page_name']
    if name == '':
        name = str(time.time())
    name = name + '.mhtml'
    name = (name.replace('/', "").replace('\\', "")
            .replace('|', '')).replace('  ', ' ')
    file_path = parent_path + '\\' + name
    if not os.path.exists(os.path.dirname(file_path)):
        os.makedirs(os.path.dirname(file_path))

    res = self.browser.execute_cdp_cmd('Page.captureSnapshot', {})
    try:
        with open(file_path, 'w', newline='') as sf:
            sf.write(res['data'])
    except Exception as e:
        print(e)
    print("save html to mhtml success! file: " + file_path)

    random_number = random.randint(0, 10)
    time.sleep(random_number)
