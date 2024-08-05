
import re
from bs4 import BeautifulSoup

def lowercase_tags_in_xpath(xpath):
    return re.sub(r"([A-Z]+)(?=[\[\]//]|$)", lambda x: x.group(0).lower(), xpath)

# 提取HTML中的文本内容
def extract_text_from_html(html_content):
    soup = BeautifulSoup(html_content, 'lxml') # 使用lxml作为解析器
    for script in soup(["script", "style"]): # 去除脚本和样式内容
        script.extract()
    for p_tag in soup.find_all("p"):
        p_tag.append(soup.new_tag("br")) # 在每个p标签后添加br标签
        p_tag.append("\n") # 在每个p标签后添加换行符
    text = soup.get_text()
    return text


