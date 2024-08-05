# 检测如果没有复杂的操作，优化提取数据流程
from src.utils.HtmlUtil import lowercase_tags_in_xpath
from src.utils.LogUtil import print_and_log
from src.utils.VerifyUtil import detect_optimizable


def preprocess(procedure, task_version):
    """
    预处理函数，遍历任务中的每个节点，根据节点类型和参数，进行相应的处理和参数补充。
    对于不同操作类型的节点（如打开网页、点击操作、提取数据等），会进行不同的处理。
    """
    for node in procedure:
        try:
            iframe = node["parameters"]["iframe"]
        except:
            node["parameters"]["iframe"] = False

        try:
            node["parameters"]["xpath"] = lowercase_tags_in_xpath(
                node["parameters"]["xpath"])
        except:
            pass
        try:
            node["parameters"]["waitElementIframeIndex"] = int(
                node["parameters"]["waitElementIframeIndex"])
        except:
            node["parameters"]["waitElement"] = ""
            node["parameters"]["waitElementTime"] = 10
            node["parameters"]["waitElementIframeIndex"] = 0
        if node["option"] == 1:  # 处理打开网页操作的节点
            try:
                cookies = node["parameters"]["cookies"]
            except:
                node["parameters"]["cookies"] = ""
        elif node["option"] == 2:  # 处理点击操作的节点
            try:
                alertHandleType = node["parameters"]["alertHandleType"]
            except:
                node["parameters"]["alertHandleType"] = 0
            if node["parameters"]["useLoop"]:
                if task_version <= "0.3.5":
                    # 适配旧版本的任务，取消相对XPath的循环点击支持
                    node["parameters"]["xpath"] = ""
                    print_and_log("您的任务版本号为" + task_version +
                                       "，循环点击不支持相对XPath写法，已自动切换为纯循环的XPath")
        elif node["option"] == 3:  # 处理提取数据操作的节点
            node["parameters"]["recordASField"] = 0
            try:
                params = node["parameters"]["params"]
            except:
                node["parameters"]["params"] = node["parameters"]["paras"]  # 兼容旧版本的参数名
                params = node["parameters"]["params"]
            try:
                clear = node["parameters"]["clear"]
            except:
                node["parameters"]["clear"] = 0
            try:
                newLine = node["parameters"]["newLine"]
            except:
                node["parameters"]["newLine"] = 1
            for param in params:
                try:
                    iframe = param["iframe"]
                except:
                    param["iframe"] = False
                try:
                    param["relativeXPath"] = lowercase_tags_in_xpath(param["relativeXPath"])
                except:
                    pass
                try:
                    node["parameters"]["recordASField"] = param["recordASField"]
                except:
                    node["parameters"]["recordASField"] = 1
                try:
                    splitLine = int(param["splitLine"])
                except:
                    param["splitLine"] = 0
                if param["contentType"] == 8:
                    # 提示关于ddddocr识别功能的使用信息
                    print_and_log(
                        "默认的ddddocr识别功能如果觉得不好用，可以自行修改源码get_content函数->contentType == 8的位置换成自己想要的OCR模型然后自己编译运行；或者可以先设置采集内容类型为“元素截图”把图片保存下来，然后用自定义操作调用自己写的程序，程序的功能是读取这个最新生成的图片，然后用好用的模型，如PaddleOCR把图片识别出来，然后把返回值返回给程序作为参数输出。")
                    print_and_log(
                        "If you think the default ddddocr function is not good enough, you can modify the source code get_content function -> contentType == 8 position to your own OCR model and then compile and run it; or you can first set the content type of the crawler to \"Element Screenshot\" to save the picture, and then call your own program with custom operations. The function of the program is to read the latest generated picture, then use a good model, such as PaddleOCR to recognize the picture, and then return the return value as a parameter output to the program.")
                param["optimizable"] = detect_optimizable(param)
        elif node["option"] == 4:  # 处理输入文字操作的节点
            try:
                index = node["parameters"]["index"]  # 索引值
            except:
                node["parameters"]["index"] = 0
        elif node["option"] == 5:  # 处理自定义操作的节点
            try:
                clear = node["parameters"]["clear"]
            except:
                node["parameters"]["clear"] = 0
            try:
                newLine = node["parameters"]["newLine"]
            except:
                node["parameters"]["newLine"] = 1
        elif node["option"] == 7:  # 处理移动到元素操作的节点
            if node["parameters"]["useLoop"]:
                if task_version <= "0.3.5":
                    # 适配旧版本的任务，取消相对XPath的循环点击支持
                    node["parameters"]["xpath"] = ""
                    print_and_log("您的任务版本号为" + task_version +
                                       "，循环点击不支持相对XPath写法，已自动切换为纯循环的XPath")
        elif node["option"] == 8:  # 处理循环操作的节点
            try:
                exitElement = node["parameters"]["exitElement"]
                if exitElement == "":
                    node["parameters"]["exitElement"] = "//body"
            except:
                node["parameters"]["exitElement"] = "//body"
            node["parameters"]["quickExtractable"] = False  # 是否可以快速提取
            try:
                skipCount = node["parameters"]["skipCount"]
            except:
                node["parameters"]["skipCount"] = 0
            # 判断是否可以快速提取循环中的数据
            if len(node["sequence"]) == 1 and procedure[node["sequence"][0]]["option"] == 3 and (
                    int(node["parameters"]["loopType"]) == 1 or int(node["parameters"]["loopType"]) == 2):
                try:
                    params = procedure[node["sequence"][0]]["parameters"]["params"]
                except:
                    params = procedure[node["sequence"][0]]["parameters"]["paras"]  # 兼容旧版本的参数名
                try:
                    waitElement = procedure[node["sequence"][0]]["parameters"]["waitElement"]
                except:
                    waitElement = ""
                if node["parameters"]["iframe"]:
                    node["parameters"]["quickExtractable"] = False  # 如果是iframe，不可以快速提取
                else:
                    # node["parameters"]["quickExtractable"] = True  # 先假设可以快速提取
                    node["parameters"]["quickExtractable"] = False
                if node["parameters"]["skipCount"] > 0:
                    node["parameters"]["quickExtractable"] = False  # 如果有跳过的元素，不可以快速提取
                for param in params:
                    optimizable = detect_optimizable(param, ignoreWaitElement=False, waitElement=waitElement)
                    try:
                        iframe = param["iframe"]
                    except:
                        param["iframe"] = False
                    if param["iframe"] and not param["relative"]:  # 如果是iframe，不可以快速提取
                        optimizable = False
                    if not optimizable:  # 如果有一个不满足优化条件，那么就不能快速提取
                        node["parameters"]["quickExtractable"] = False
                        break
                if node["parameters"]["quickExtractable"]:
                    print_and_log("循环操作<" + node["title"] + ">可以快速提取数据")
                    print_and_log("Loop operation <" + node["title"] + "> can extract data quickly")
                    try:
                        node["parameters"]["clear"] = procedure[node["sequence"][0]]["parameters"]["clear"]
                    except:
                        node["parameters"]["clear"] = 0
                    try:
                        node["parameters"]["newLine"] = procedure[node["sequence"][0]]["parameters"]["newLine"]
                    except:
                        node["parameters"]["newLine"] = 1
                    if int(node["parameters"]["loopType"]) == 1:  # 不固定元素列表
                        node["parameters"]["baseXPath"] = node["parameters"]["xpath"]
                    elif int(node["parameters"]["loopType"]) == 2:  # 固定元素列表
                        node["parameters"]["baseXPath"] = node["parameters"]["pathList"]
                    node["parameters"]["quickParams"] = []
                    for param in params:
                        content_type = ""
                        if param["relativeXPath"].find("/@href") >= 0 or param["relativeXPath"].find("/text()") >= 0 or \
                                param["relativeXPath"].find(
                                        "::text()") >= 0:
                            content_type = ""
                        elif param["nodeType"] == 2:
                            content_type = "//@href"
                        elif param["nodeType"] == 4:  # 图片链接
                            content_type = "//@src"
                        elif param["contentType"] == 1:
                            content_type = "/text()"
                        elif param["contentType"] == 0:
                            content_type = "//text()"
                        if param["relative"]:  # 如果是相对XPath
                            xpath = "." + param["relativeXPath"] + content_type
                        else:
                            xpath = param["relativeXPath"] + content_type
                        # 如果是id()或(//div)[1]这种形式，不需要包/html/body
                        # if xpath.find("/body") < 0 and xpath.startswith("/"):
                        #     xpath = "/html/body" + xpath
                        node["parameters"]["quickParams"].append({
                            "name": param["name"],
                            "relative": param["relative"],
                            "xpath": xpath,
                            "nodeType": param["nodeType"],
                            "default": param["default"],
                        })
    print_and_log("预处理完成|Preprocess completed")
