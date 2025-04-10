import csv
import json
import os
import time

from lxml import etree
from openpyxl import Workbook, load_workbook
import html2text
import pdfkit
import random
from markdown import markdown
from selenium.webdriver.common.by import By
import base64

from src.utils.LogUtil import recordLog


def write_to_json(file_name, data, types, record, keys):
    keys = list(keys)
    # Prepare empty list for data
    data_to_write = []
    # Tranform data and append to list
    for line in data:
        to_write = {}
        for i in range(len(line)):
            if types[i] == "int" or types[i] == "bigInt":
                try:
                    line[i] = int(line[i])
                except:
                    line[i] = 0
            elif types[i] == "double":
                try:
                    line[i] = float(line[i])
                except:
                    line[i] = 0.0
            if record[i]:
                to_write.update({keys[i]: line[i]})
        data_to_write.append(to_write)

    try:
        # read data from JSON
        with open(file_name, 'r', encoding='utf-8') as f:
            json_data = json.load(f)
    except:
        json_data = []

    json_data.extend(data_to_write)

    # write data to JSON
    with open(file_name, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False)


def write_to_excel(file_name, data, types, record):
    # 首先，检查文件是否存在来决定是否处理第一行
    # first = not os.path.exists(file_name)

    # # 准备新数据
    # new_data = pd.DataFrame(data)

    # # 如果不是第一行（即文件已存在），对数据应用类型转换
    # if not first:
    #     for i, col_type in enumerate(types):
    #         if col_type == "int" or col_type == "bigInt":
    #             try:
    #                 new_data[i] = pd.to_numeric(new_data[i], errors='coerce').astype(int)
    #             except:
    #                 new_data[i] = pd.to_numeric("0", errors='coerce').astype(int)
    #         elif col_type == "double":
    #             try:
    #                 new_data[i] = pd.to_numeric(new_data[i], errors='coerce')(0.0)
    #             except:
    #                 new_data[i] = pd.to_numeric("0.0", errors='coerce').astype(float)
    # # 根据 record 筛选列
    # new_data = new_data.loc[:, record]

    # # 如果文件存在，则读取现有数据并追加新数据
    # if first:
    #     combined_data = new_data
    # else:
    #     # 使用 Pandas 读取现有数据
    #     existing_data = pd.read_excel(file_name)
    #     # 合并现有数据与新数据
    #     combined_data = pd.concat([existing_data, new_data], ignore_index=True)

    # # 将合并后的数据写入 Excel
    # combined_data.to_excel(file_name, index=False, engine='openpyxl')

    # existing_data = []
    # first = True
    # # 检查文件是否存在
    # if os.path.exists(file_name):
    #     # 使用 openpyxl 读取现有数据
    #     workbook = load_workbook(file_name, read_only=True)
    #     sheet = workbook.active
    #     # 读取已有行数
    #     num_rows = sheet.max_row
    #     if num_rows > 5000:
    #         print("Excel文件中的数据行数超过5000行，过多的行数将会导致追加模式写入数据速度变慢，建议更换为CSV文件或MySQL数据库存储数据。正在读取数据，请稍等...")
    #         print("The number of rows in the Excel file exceeds 5000, too many rows will cause the speed of writing data in append mode to slow down, it is recommended to replace it with CSV file or MySQL database to store data. Reading data, please wait...")
    #     # existing_data = [[sheet.cell(row=i, column=j).value for j in range(1, sheet.max_column + 1)] for i in range(1, sheet.max_row + 1)]
    #     for i in range(1, sheet.max_row + 1):
    #         row_data = []
    #         if num_rows > 5000 and i % 500 == 0:
    #             print(f"正在读取第{i}/{num_rows}行的数据...")
    #             print(f"Reading data of row {i}/{num_rows}...")
    #         for j in range(1, sheet.max_column + 1):
    #             cell = sheet.cell(row=i, column=j).value
    #             if cell is None:
    #                 cell = ""
    #             row_data.append(cell)
    #         existing_data.append(row_data)
    #     first = False  # 如果文件存在，首行不再是标题行

    # # 使用 xlsxwriter 创建新文件
    # workbook = xlsxwriter.Workbook(file_name)
    # worksheet = workbook.add_worksheet()

    # # 写入现有数据
    # for row_num, row_data in enumerate(existing_data):
    #     for col_num, cell in enumerate(row_data):
    #         worksheet.write(row_num, col_num, cell)

    # # 写入新数据
    # row = len(existing_data)
    # for line in data:
    #     to_write = []
    #     for i in range(len(line)):
    #         value = line[i]
    #         if not first:  # 如果不是第一行，需要转换数据类型
    #             if types[i] == "int" or types[i] == "bigInt":
    #                 try:
    #                     value = int(value)
    #                 except ValueError:
    #                     value = 0
    #             elif types[i] == "double":
    #                 try:
    #                     value = float(value)
    #                 except ValueError:
    #                     value = 0.0
    #         if scord[i]:
    #             to_write.append(value)
    #     first = False  # 更新 first 以跳过数据类型转换
    #     for col, item in enumerate(to_write):
    #         worksheet.write(row, col, item)
    #     row += 1

    # # 关闭工作簿
    # workbook.close()

    first = False
    if os.path.exists(file_name):
        # 加载现有的工作簿
        wb = load_workbook(file_name)
        # 行数读取
        num_rows = wb.active.max_row
        if num_rows > 1000:
            print(
                "Excel文件中的数据行数已超过1000行，过多的行数将会导致追加模式写入数据速度变慢，建议增大任务保存对话框中的“每采集多少条数据保存一次”选项的值以提升采集速度，或者更换为CSV文件或MySQL数据库存储数据。正在读取数据，请稍等...")
            print(
                "The number of rows in the Excel file already exceeds 1000, too many rows will cause the speed of writing data in append mode to slow down, it is recommended to increase the value of the 'Save every how many data' option in the Task save dialog to improve the collection speed, or replace it with CSV file or MySQL database to store data. Reading data, please wait...")
        ws = wb.active
        if num_rows > 1000:
            print("读取数据完成，正在追加数据...")
            print("Reading data completed, appending data...")
    else:
        # 创建新的工作簿和工作表
        wb = Workbook()
        ws = wb.active
        first = True
    # 追加数据到工作表
    for line in data:
        if not first:  # 如果不是第一行，需要转换数据类型
            for i in range(len(line)):
                if types[i] == "int" or types[i] == "bigInt":
                    try:
                        line[i] = int(line[i])
                    except:
                        line[i] = 0
                elif types[i] == "double":
                    try:
                        line[i] = float(line[i])
                    except:
                        line[i] = 0.0
        else:
            first = False
        to_write = []
        for i in range(len(line)):
            if record[i]:
                to_write.append(line[i])
        try:
            ws.append(to_write)
        except:
            print("写入Excel文件失败，请检查数据类型是否正确。")
            print("Failed to write to Excel file, please check if the data type is correct.")
    # 保存工作簿
    try:
        wb.save(file_name)
    except:
        print("保存Excel文件失败，请检查文件是否被其他程序打开。")
        print("Failed to save Excel file, please check if the file is opened by other programs.")


def write_to_csv(file_name, data, record):
    try:
        with open(file_name, 'a', encoding='utf-8-sig', newline="") as f:
            f_csv = csv.writer(f)
            for line in data:
                to_write = []
                for i in range(len(line)):
                    if record[i]:
                        to_write.append(line[i])
                f_csv.writerow(to_write)
            f.close()
    except Exception as e:
        recordLog(e)

if __name__ == '__main__':
    write_to_csv(r"D:\Codes\Spider\collection\collector-server\Data\Task_shanbei02\2025_01_23_14_43_46\2025_01_23_14_43_46.csv", [["1", "2", "3"], ["4", "5", "6"]], [True, True, True])

def write_to_txt(file_name, data):
    try:
        with open(file_name, 'a', encoding='utf-8') as f:
            f.write(str(data) + "\n")
        f.close()
    except Exception as e:
        recordLog(e)



# 保存整个网页为markdown
def save_page_as_md(self, file_path):
    # 获取 HTML 内容
    page_html = self.browser.page_source
    pageHTML = etree.HTML(self.browser.page_source)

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
    # time.sleep(10)
    pdfkit.from_string(page_html, file_path, options={"enable-local-file-access": ""})
    recordLog("save html as pdf: " + file_path)
    # time.sleep(20)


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
        recordLog(e)
    recordLog("save html to mhtml success! file: " + file_path)

    random_number = random.randint(0, 10)
    time.sleep(random_number)


def save_page_as_markdown(self):
    # 读取文件路径，没有则创建
    if len(self.OUTPUT) > 0:
        result = self.OUTPUT[0]
    else:
        return
    try:
        parent_path = result['file_path']
    except Exception as e:
        parent_path = 'D:\\tmp\\file0806_null'
    if not os.path.exists(parent_path):
        os.makedirs(parent_path)

    # 读取文件名
    try:
        name = result['page_name']
    except Exception as e:
        name = str(time.time())
    name = name + '.md'
    name = (name.replace('/', "").replace('\\', "")
            .replace('|', '')).replace('  ', ' ')
    file_path = parent_path + '\\' + name
    if not os.path.exists(os.path.dirname(file_path)):
        os.makedirs(os.path.dirname(file_path))

    xpath = "/html/body/div[1]/div[1]/div[1]/div[1]/div[1]"
    body_element = self.browser.find_element(By.XPATH, xpath)
    html_content = body_element.get_attribute("outerHTML")
    try:
        # 转换为 Markdown 格式
        markdown_text = markdown(html_content)
        # 保存为 Markdown 文件
        with open(file_path, "w", encoding="utf-8") as md_file:
            md_file.write(markdown_text)

    except Exception as e:
        recordLog(e)
    recordLog("save html to mhtml success! file: " + file_path)

    random_number = random.randint(0, 10)
    time.sleep(random_number)

def save_page_as_pdf2(self):
    # 读取文件路径，没有则创建
    if len(self.OUTPUT) > 0:
        result = self.OUTPUT[0]
    else:
        return
    try:
        parent_path = result['file_path']
    except Exception as e:
        parent_path = 'D:\\tmp\\file0806_null'
    if not os.path.exists(parent_path):
        os.makedirs(parent_path)

    # 读取文件名
    try:
        name = result['page_name']
    except Exception as e:
        name = str(time.time())
    name = name + '.pdf'
    name = (name.replace('/', "").replace('\\', "")
            .replace('|', '')).replace('  ', ' ')
    file_path = parent_path + '\\' + name
    if not os.path.exists(os.path.dirname(file_path)):
        os.makedirs(os.path.dirname(file_path))

    pdf = self.browser.execute_cdp_cmd('Page.printToPDF', {})
    try:
        pdf_data = base64.b64decode(pdf['data'])
        with open(file_path, "wb") as file:
            file.write(pdf_data)
    except Exception as e:
        recordLog(e)
    recordLog("save html to mhtml success! file: " + file_path)

    random_number = random.randint(0, 10)
    time.sleep(random_number)

