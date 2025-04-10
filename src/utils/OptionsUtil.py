import json
import time
import requests
import os
import copy
import shutil
import string
import random
from fake_useragent import UserAgent
from minio import Minio
from minio.error import S3Error

from src.const.const import MINIO, LOCAL, LINUX
from src.utils.LogUtil import recordLog


def set_options_value(options, deploy_os):
    # 添加实验性选项，禁用自动化标志
    options.add_experimental_option(
        'excludeSwitches', ['enable-automation'])

    # 添加浏览器启动参数，用于反扒
    options.add_argument(
        "--disable-blink-features=AutomationControlled")  # TMALL 反扒

    # 忽略证书错误
    options.add_argument('-ignore-certificate-errors')
    options.add_argument('-ignore -ssl-errors')

    ua = UserAgent()
    pc_ua = ua.random
    while 'Mobile' in pc_ua:  # 如果是移动端的 User-Agent，则重新获取
        pc_ua = ua.random
    options.add_argument(f"user-agent={pc_ua}")

    if deploy_os == LINUX:
        options.add_argument('--no-sandbox')

    # 设置浏览器打印输出路径
    # options.add_experimental_option("prefs", {'download.default.directory': "D:\\tmp\\file0806"})


# 总结：
# 0. 带Cookie需要用userdatadir
# 1. chrome_options才是配置用户文件和chrome文件地址的正确选项
# 2. User Profile文件夹的路径是：C:\Users\用户名\AppData\Local\Google\Chrome\User Data不要加Default
# 3. 就算User Profile相同，chrome版本不同所存储的cookie信息也不同，也不能爬
# 4. TMALL如果一直弹出验证码，而且无法通过验证，那么需要在其他浏览器上用
# 尝试加载配置文件
def load_config_from_json(configFile):
    try:
        # 打开配置文件，读取配置
        with open(configFile, "r", encoding='utf-8') as f:
            config = json.load(f)
            # print("Config file path: " + configFile)
    except:
        # 如果有异常则直接跳过
        pass

    return config


def copy_user_data(c, options, tmp_options, absolute_user_data_folder):
    for id in c.ids:
        tmp_options.append({"options": copy.deepcopy(options), "tmp_user_data_folder": ""})

    # 如果指定了用户数据目录
    if c.user_data:
        # 创建临时用户数据目录的父目录
        tmp_user_folder_parent = os.path.join(os.getcwd(), "TempUserDataFolder")
        if not os.path.exists(tmp_user_folder_parent):
            os.mkdir(tmp_user_folder_parent)
        characters = string.ascii_letters + string.digits
        for i in range(len(c.ids)):
            id = c.ids[i]
            # 生成随机字符串作为临时目录名的一部分
            random_string = ''.join(random.choice(characters) for i in range(10))
            tmp_user_data_folder = os.path.join(tmp_user_folder_parent,
                                                "user_data_" + str(id) + "_" + str(time.time()).replace(".",
                                                                                                        "") + "_" + random_string)
            tmp_options[i]["tmp_user_data_folder"] = tmp_user_data_folder
            # 如果临时目录已存在，则删除
            if os.path.exists(tmp_user_data_folder):
                try:
                    shutil.rmtree(tmp_user_data_folder)
                except:
                    pass
            # 复制用户数据到临时目录
            print(f"Copying user data folder to: {tmp_user_data_folder}, please wait...")
            print(f"正在复制用户信息目录到: {tmp_user_data_folder}，请稍等...")
            if os.path.exists(absolute_user_data_folder):
                try:
                    shutil.copytree(absolute_user_data_folder, tmp_user_data_folder)
                    print(
                        "User data folder copied successfully, if you exit the program before it finishes, please delete the temporary user data folder manually.")
                    print("用户信息目录复制成功，如果程序在运行过程中被手动退出，请手动删除临时用户信息目录。")
                except:
                    tmp_user_data_folder = absolute_user_data_folder
                    print("Copy user data folder failed, use the original folder.")
                    print("复制用户信息目录失败，使用原始目录。")
            else:
                tmp_user_data_folder = absolute_user_data_folder
                print("Cannot find user data folder, create a new folder.")
                print("未找到用户信息目录，创建新目录。")
            # 更新选项，使用临时目录
            options = tmp_options[i]["options"]
            options.add_argument(
                f'--user-data-dir={tmp_user_data_folder}')  # TMALL 反扒
            options.add_argument("--profile-directory=Default")


def get_job_service(c, id):
    render_type = c['collector']['render_type']
    if render_type == MINIO:
        client = Minio(
            endpoint=c['task']['minio']['endpoint'],
            access_key=c['task']['minio']['access_key'],
            secret_key=c['task']['minio']['secret_key'],
            secure=c['task']['minio']['use_ssl']
        )

        try:
            response = client.get_object(c['task']['minio']['bucket_name'], str(id)+".json")

            file_data = response.read().decode('utf-8')
            service = json.loads(file_data)

            response.close()
            response.release_conn()
        except S3Error as e:
            recordLog(f"Error occurred: {e}")
        recordLog("from minio read task, task id: " + str(id))
    elif render_type == LOCAL:
        # local_folder = os.path.join(os.getcwd(), "Task")
        local_folder = "D:\\Codes\\Spider\\EasySpider\\EasySpider-master\\ElectronJS\out\\tasks\\"
        file_path = os.path.join(local_folder, str(id) + ".json")
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            service = json.loads(content)  # 加载本地服务信息
        recordLog("from local file read task, task id: " + str(id))
    else:
        # content = requests.get(c['task']['remote_address'] + "/queryExecutionInstance?id=" + str(id))
        content = requests.get(c['task']['remote_address'] + "/queryTask?id=" + str(id))
        service = json.loads(content.text)  # 加载远程服务信息
        recordLog("from remote api read task, task id: " + str(id))

    return service


def add_argument_for_options(options, id, service):
    options.add_argument('log-level=3')
    path = os.path.join(os.path.abspath("../"), "Data", "Task_" + str(id), "files")
    # print("文件下载路径|File Download path:", path)
    options.add_experimental_option("prefs", {
        "download.default_directory": path,
        "download.prompt_for_download": False,
        "plugins.plugins_list": [{"enabled": False, "name": "Chrome PDF Viewer"}],
        "download.directory_upgrade": True,
        "download.extensions_to_open": "applications/pdf",
        "plugins.always_open_pdf_externally": True,
        "safebrowsing_for_trusted_sources_enabled": False,
        "safebrowsing.enabled": False,
        'safebrowsing.disable_download_protection': True,
        'profile.default_content_settings.popups': 0,
    })

    # url = service["links"]
    # options.add_argument("--url=" + url)
    # 模拟移动设备
    # try:
    #     if service["environment"] == 1:
    #         options.add_experimental_option(
    #             'mobileEmulation', {'deviceName': 'iPhone X'})
    # except:
    #     pass
