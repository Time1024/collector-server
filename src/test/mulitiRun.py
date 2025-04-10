import time
import os
import threading
from src.view.collector import run

# 线程任务：每个线程都执行一次 run("gitea01")
def thread_task(i):
    os.chdir(r'D:\Codes\Spider\collection\collector-server')  # 修改工作目录
    run("gitea01")
    print("第{}次运行结束".format(i))

if __name__ == '__main__':
    threads = []  # 存储线程对象

    # 创建并启动 110 个线程
    for i in range(1, 211):  # 从 1 到 110
        thread = threading.Thread(target=thread_task, args=(i,))
        threads.append(thread)
        thread.start()
        # time.sleep(1)  # 每隔 0.1 秒启动一个线程
        print("第{}次启动".format(i))

    # 等待所有线程完成
    for thread in threads:
        thread.join()

    print("所有线程已完成")
