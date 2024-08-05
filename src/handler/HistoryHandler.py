import time
from selenium.webdriver.common.by import By

def handleHistory2(self, node, xpath, thisHistoryURL, thisHistoryLength, index, element=None, elements=None):
    if self.history["index"] != thisHistoryLength and self.history[
        "handle"] == self.browser.current_window_handle:  # 如果执行完一次循环之后历史记录发生了变化，注意当前页面的判断
        print(thisHistoryLength)
        print(self.history["index"])
        difference = thisHistoryLength - self.history["index"]  # 计算历史记录变化差值
        self.browser.execute_script('history.go(' + str(difference) + ')')  # 回退历史记录
        # if node["parameters"]["historyWait"] > 2:  # 回退后要等待的时间
        time.sleep(node["parameters"]["historyWait"])
        # else:
        # time.sleep(2)
        try:
            self.browser.execute_script('window.stop()')
        except:
            pass
    ti = 0
    # print("CURRENT URL:", self.browser.current_url)
    # time.sleep(2)
    # if self.browser.current_url.startswith("data:") or self.browser.current_url.startswith("chrome:"):
    if self.browser.current_url != thisHistoryURL and self.history["index"] != thisHistoryLength and self.history[
        "handle"] == self.browser.current_window_handle:
        while self.browser.current_url != thisHistoryURL:  # 如果执行完一次循环之后网址发生了变化
            try:
                self.browser.execute_script("history.go(1)")  # 如果是data:开头的网址，就前进一步
            except:  # 超时的情况下
                pass
            ti += 1
            if self.browser.current_url == thisHistoryURL or ti > thisHistoryLength:  # 如果执行完一次循环之后网址发生了变化
                break
        time.sleep(2)
        if element == None:  # 不固定元素列表
            element = self.browser.find_elements(By.XPATH, xpath, iframe=node["parameters"]["iframe"])
        else:  # 固定元素列表
            element = self.browser.find_element(By.XPATH, xpath, iframe=node["parameters"]["iframe"])
        # if index > 0:
        # index -= 1  # 如果是data:开头的网址，就要重试一次
    else:
        if element == None:
            element = elements
    return index, element

def handleHistory(self, node, xpath, thisHandle, thisHistoryURL, thisHistoryLength, index, element=None, elements=None):
        try:
            changed_handle = self.browser.current_window_handle != thisHandle
        except:  # 如果网页被意外关闭了的情况下
            self.browser.switch_to.window(
                self.browser.window_handles[-1])
            changed_handle = self.browser.window_handles[-1] != thisHandle
        if changed_handle:  # 如果执行完一次循环之后标签页的位置发生了变化
            try:
                while True:  # 一直关闭窗口直到当前标签页
                    self.browser.close()  # 关闭使用完的标签页
                    self.browser.switch_to.window(
                        self.browser.window_handles[-1])
                    if self.browser.current_window_handle == thisHandle:
                        break
            except Exception as e:
                self.print_and_log("关闭标签页发生错误：", e)
                self.print_and_log(
                    "Error occurred while closing tab: ", e)
        if self.history["index"] != thisHistoryLength and self.history["handle"] == self.browser.current_window_handle:  # 如果执行完一次循环之后历史记录发生了变化，注意当前页面的判断
            difference = thisHistoryLength - self.history["index"]  # 计算历史记录变化差值
            self.browser.execute_script('history.go(' + str(difference) + ')')  # 回退历史记录
            # if node["parameters"]["historyWait"] > 2:  # 回退后要等待的时间
            time.sleep(node["parameters"]["historyWait"])
            # else:
            # time.sleep(2)
            try:
                self.browser.execute_script('window.stop()')
            except:
                pass
        ti = 0
        # print("CURRENT URL:", self.browser.current_url)
        # time.sleep(2)
        # if self.browser.current_url.startswith("data:") or self.browser.current_url.startswith("chrome:"):
        if self.browser.current_url != thisHistoryURL and self.history["index"] != thisHistoryLength and self.history["handle"] == self.browser.current_window_handle:
            while self.browser.current_url != thisHistoryURL:  # 如果执行完一次循环之后网址发生了变化
                try:
                    self.browser.execute_script("history.go(1)")  # 如果是data:开头的网址，就前进一步
                except:  # 超时的情况下
                    pass
                ti += 1
                if self.browser.current_url == thisHistoryURL or ti > thisHistoryLength:  # 如果执行完一次循环之后网址发生了变化
                    break
            time.sleep(2)
            if xpath != "":
                if element == None: # 不固定元素列表
                    element = self.browser.find_elements(By.XPATH, xpath, iframe=node["parameters"]["iframe"])
                else: # 固定元素列表
                    element = self.browser.find_element(By.XPATH, xpath, iframe=node["parameters"]["iframe"])
                # if index > 0:
                    # index -= 1  # 如果是data:开头的网址，就要重试一次
        else:
            if element == None:
                element = elements
        return index, element
