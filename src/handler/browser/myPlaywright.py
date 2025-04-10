from typing import List

from playwright.sync_api import sync_playwright

from src.utils.LogUtil import recordLog


def _handle_dialog(dialog):
    # 打印警告框内容
    recordLog(f"Alert message: {dialog.message}")
    # 接受警告框
    dialog.accept()  # 或者使用 dialog.dismiss() 来取消


class SwitchTo:
    def __init__(self, page, brower):
        self.browser = brower
        self.page = page

    def window(self, window_handle):
        # 在 Playwright 中，窗口由页面表示
        for context in self.browser.contexts:
            for page in context.pages:
                # 假设 window_handle 是页面的 URL
                if page == window_handle:
                    self.page = page
                    return
        raise Exception("Window not found")

    def default_content(self):
        # 直接使用当前页面对象（Playwright 默认即为顶层内容）
        return self.page

    def switch_to_frame(self, frame_name_or_index):
        # 根据名称或索引切换到指定的 iframe
        if isinstance(frame_name_or_index, str):
            # 根据 frame 名称查找
            frame = self.page.frame(name=frame_name_or_index)
        elif isinstance(frame_name_or_index, int):
            # 根据索引查找
            frames = self.page.frames
            if 0 <= frame_name_or_index < len(frames):
                frame = frames[frame_name_or_index]
            else:
                raise ValueError("Index out of range")
        else:
            raise ValueError("frame_name_or_index must be a string or an integer")

        if frame:
            self.page = frame  # 切换到指定的 frame
            return self.page
        else:
            raise ValueError("Frame not found")

    def alert(self):
        # 等待并处理警告框
        self.page.on('dialog', lambda dialog: _handle_dialog(dialog))


class MyPlaywright:

    def __init__(self, executable_path=None, headless=True, url=None, args=None):
        self.switch_to = None
        self.context = None
        self.browser = None
        self.page = None
        self.iframe_env = False
        self.browser_options = {
            "headless": headless,  # 是否以无头模式启动
            "args": args or [],  # 启动参数
            "timeout": 10000,
            "executable_path": executable_path  # 浏览器的可执行路径
        }
        self.url = url
        # self.browser = sync_playwright().start().chromium.launch_persistent_context(args['pluginPath'], headless=headless)
        # self.browser = sync_playwright().start().chromium.launch(**self.browser_options)

    def start_browser(self):
        """
        启动浏览器并创建新的页面。

        :param executable_path: 浏览器的可执行路径，默认为 None。
        :param headless: 是否以无头模式启动，默认为 True。
        :param args: 启动参数的列表，默认为 None。
        """
        # 创建一个新的页面
        try:
            self.browser = sync_playwright().start().chromium.launch(**self.browser_options)
            context = self.browser.new_context()
            self.page = context.new_page()
            self.page.set_default_timeout(10000)
            self.page.goto(self.url, timeout=10000)
            self.switch_to = SwitchTo(page=self.page, brower=self.browser)
        except Exception as e:
            recordLog(f"Exception while starting browser: {e}")

    def close_browser(self):
        """
        关闭浏览器。
        """
        if self.browser:
            self.browser.close()

    def find_element_recursive(self, page_or_frame, selector):
        """
        在页面或框架中递归查找单个元素。

        :param page_or_frame: Playwright 页面或框架。
        :param selector: CSS 选择器。
        :return: 找到的元素或 None。
        """
        try:
            # 查找元素
            element = page_or_frame.query_selector(selector)
            if element:
                return element

            # 如果未找到，递归检查子框架
            frames = page_or_frame.frames
            for frame in frames:
                element = self.find_element_recursive(frame, selector)
                if element:
                    return element
        except Exception as e:
            recordLog(f"Exception while finding element: {e}")
        return None

    def find_element(self, by=None, selector=None, iframe=False):
        """
        查找页面中的单个元素。

        :param selector: CSS 选择器。
        :param iframe: 是否在 iframe 中查找，默认为 False。
        :return: 找到的元素。
        """
        self.page = self.switch_to.default_content()
        self.iframe_env = False
        try:
            if iframe:
                element = self.find_element_recursive(self.page, selector)
            else:
                # 等待页面加载完成
                # self.page.wait_for_load_state("networkidle")
                element = self.page.locator(f"xpath={selector}").first
            if element.count() == 0:
                raise Exception(f"Element {selector} not found")
            return element
        except Exception as e:
            recordLog(f"Exception while finding element: {e}")
            raise e

    def find_elements_recursive(self, page_or_frame, selector):
        """
        在页面或框架中递归查找多个元素。

        :param page_or_frame: Playwright 页面或框架。
        :param selector: CSS 选择器。
        :return: 找到的元素列表。
        """
        try:
            # 查找元素
            # elements = page_or_frame.query_selector_all(selector)
            elements = page_or_frame.locator(f"xpath={selector}").all()
            if elements:
                return elements

            # 如果未找到，递归检查子框架
            frames = page_or_frame.frames
            for frame in frames:
                elements = self.find_elements_recursive(frame, selector)
                if elements:
                    return elements
        except Exception as e:
            recordLog(f"Exception while finding elements: {e}")
        return []

    def find_elements(self, by=None, selector=None, iframe=False):
        """
        查找页面中的多个元素。

        :param selector: CSS 选择器。
        :param iframe: 是否在 iframe 中查找，默认为 False。
        :return: 找到的元素列表。
        """
        try:
            if iframe:
                elements = self.find_elements_recursive(self.page, selector)
            else:
                elements = self.page.locator(f"xpath={selector}").all()
            return elements
        except Exception as e:
            recordLog(f"Exception while finding elements: {e}")
            raise e

    def quit(self):
        """
        关闭浏览器。
        """
        if self.browser:
            self.browser.close()

    @property
    def window_handles(self) -> List[str]:
        contexts = self.browser.contexts
        handles = []
        for context in contexts:
            # Get all pages in the current context
            pages = context.pages
            for page in pages:
                handles.append(page)
        return handles

    @property
    def current_window_handle(self) -> str:
        # 获取当前激活的页面
        # page = self.context.pages[-1] if self.context.pages else None

        # 返回当前页面的唯一字符串标识符，可以是页面对象的 ID 或 URL
        if self.page:
            # 使用页面对象的 ID 来生成一个唯一的字符串标识符
            return f"Page-{id(self.page)}"
        else:
            return "No active page"

    @property
    def current_url(self):
        # 获取当前活动页面（通常是pages列表中的最后一个页面）
        if self.context.pages:
            return self.context.pages[-1].url
        return None

    def execute_script(self, script):
        # 在页面上下文中执行 JavaScript 代码
        try:
            res = self.page.evaluate(script)
        except Exception as e:
            recordLog(f"Exception while executing script: {e}")
            return None
        return res

    def refresh(self):
        # 刷新当前页面
        self.page.reload()

    def set_script_timeout(self, timeout_ms):
        # 设置脚本超时时间
        self.page.set_default_timeout(timeout_ms)

    def set_page_load_timeout(self, timeout_ms):
        # 设置页面加载超时时间
        self.page.set_default_timeout(timeout_ms)

    @property
    def page_source(self) -> str:
        # 获取当前页面的 HTML 源代码
        return self.page.content()

    def set_window_size(self, width, height):
        """
        设置浏览器窗口大小。

        :param width: 窗口宽度（像素）。
        :param height: 窗口高度（像素）。
        """
        self.page.set_viewport_size({"width": width, "height": height})

    def click_element(self, element, new_tab=False):
        """
        点击页面中的元素。

        :param element: 要点击的元素。
        :param new_tab: 是否在新标签页中打开。
        """
        try:
            # 如果需要在新标签页打开，使用 Ctrl + Click
            with self.page.expect_popup(timeout=5000) as popup_info:

                if new_tab:
                    self.page.keyboard.down("Control")
                    element.click(timeout=30000)
                    self.page.keyboard.up("Control")
                else:
                    element.click(timeout=30000)

                popup_page = popup_info.value
                return popup_page

        except Exception as e:
            # 如果普通点击失败，尝试滚动到视图中
            self.page.evaluate("el => el.scrollIntoView()", element)
            try:
                element.click()
            except Exception:
                # 使用 JavaScript 直接点击
                recordLog(f"Playwright点击元素失败，将尝试使用JavaScript点击")
                self.page.evaluate("el => el.click()", element)
