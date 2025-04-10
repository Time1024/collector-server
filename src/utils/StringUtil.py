
import re

from src.const.const import KAFKA


def new_line(outputParameters, maxViewLength, record, outputFormat):
    line = []
    i = 0
    # 用的kafka传输数据，这里先写死用kv类型
    if outputFormat == KAFKA:
        json_data = {}
        for key, value in outputParameters.items():
            json_data[key] = value
            # res_dict = {key: value}
            # if record[i]:
            print("key:", key, ", value:", value[:100])
            print()
            i += 1
        return json_data
    else:
        for value in outputParameters.values():
            line.append(value)
            if record[i]:
                print(value[:maxViewLength], " ", end="")
            i += 1
    return line

def replace_field_values(orginal_text, outputParameters, browser=None):
    pattern = r'Field\["([^"]+)"\]'
    try:
        replaced_text = re.sub(
            pattern, lambda match: outputParameters.get(match.group(1), ''), orginal_text)
        if re.search(r'eval\(', replaced_text, re.IGNORECASE): # 如果返回值中包含EVAL
            replaced_text = replaced_text.replace("self.", "browser.")
            pattern = re.compile(r'(?i)eval\("(.+?)"\)')
            # 循环替换所有匹配到的eval语句
            while True:
                match = pattern.search(replaced_text)
                if not match:
                    break
                # 执行eval并将其结果转换为字符串形式
                eval_replaced_text = str(eval(match.group(1)))
                # 替换eval语句
                replaced_text = replaced_text.replace(match.group(0), eval_replaced_text)
        if re.search(r'JS\(', replaced_text, re.IGNORECASE): # 如果返回值中包含JS
            replaced_text = replaced_text.replace("self.", "browser.")
            pattern = re.compile(r'(?i)JS\("(.+?)"\)')
            # 循环替换所有匹配到的JS语句
            while True:
                match = pattern.search(replaced_text)
                if not match:
                    break
                # 执行JS并将其结果转换为字符串形式
                JS_replaced_text = str(browser.browser.execute_script(match.group(1)))
                # 替换JS语句
                replaced_text = replaced_text.replace(match.group(0), JS_replaced_text)
    except Exception as e:
        print("eval替换失败，请检查eval语句是否正确。| Failed to replace eval, please check if the eval statement is correct.")
        print(e)
        replaced_text = orginal_text
    return replaced_text

# 将文本按照行分割并去除额外空白
def split_text_by_lines(text):
    lines = text.splitlines()
    lines = [line.strip() for line in lines if line.strip()]  # 去除空行和首尾空格
    return "\n".join(lines)
