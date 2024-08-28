from playwright.sync_api import sync_playwright

class MyPlaywright:

    def __init__(self):
        self.browser = None
        self.page = None

    def start_browser(self, executable_path=None, headless=True, args=None):
        """
        启动浏览器并创建新的页面。

        :param executable_path: 浏览器的可执行路径，默认为 None。
        :param headless: 是否以无头模式启动，默认为 True。
        :param args: 启动参数的列表，默认为 None。
        """
        with sync_playwright() as pw:
            browser_options = {
                "headless": headless,  # 是否以无头模式启动
                "args": args or [],    # 启动参数
                "executable_path": executable_path  # 浏览器的可执行路径
            }

            # 启动浏览器
            self.browser = pw.chromium.launch(**browser_options)
            # 创建一个新的页面
            self.page = self.browser.new_page()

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
            print(f"Exception while finding element: {e}")
        return None

    def find_element(self, by=None, selector=None, iframe=False):
        """
        查找页面中的单个元素。

        :param selector: CSS 选择器。
        :param iframe: 是否在 iframe 中查找，默认为 False。
        :return: 找到的元素。
        """
        try:
            if iframe:
                element = self.find_element_recursive(self.page, selector)
            else:
                element = self.page.query_selector(selector)
            if not element:
                raise Exception(f"Element {selector} not found")
            return element
        except Exception as e:
            print(f"Exception while finding element: {e}")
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
            elements = page_or_frame.query_selector_all(selector)
            if elements:
                return elements

            # 如果未找到，递归检查子框架
            frames = page_or_frame.frames
            for frame in frames:
                elements = self.find_elements_recursive(frame, selector)
                if elements:
                    return elements
        except Exception as e:
            print(f"Exception while finding elements: {e}")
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
                elements = self.page.query_selector_all(selector)
            return elements
        except Exception as e:
            print(f"Exception while finding elements: {e}")
            raise e

# 示例用法
def main():
    my_pw = MyPlaywright()
    my_pw.start_browser(
        executable_path='/path/to/chrome',  # 如果需要指定浏览器路径
        headless=False,  # 是否以无头模式启动
        args=['--disable-gpu', '--no-sandbox']  # 启动参数
    )
    try:
        my_pw.page.goto('http://example.com')
        element = my_pw.find_element('selector')
        elements = my_pw.find_elements('selector')
    finally:
        my_pw.close_browser()

if __name__ == "__main__":
    main()
