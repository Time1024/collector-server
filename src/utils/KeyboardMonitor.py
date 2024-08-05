
import time
from pynput.keyboard import Listener

def on_press_creator(press_time, event):
    def on_press(key):
        try:
            if key.char == press_time["pause_key"]:
                if press_time["is_pressed"] == False:  # 没按下p键时，记录按下p键的时间
                    press_time["duration"] = time.time()
                    press_time["is_pressed"] = True
                else:  # 按下p键时，判断按下p键的时间是否超过2.5秒
                    duration = time.time() - press_time["duration"]
                    if duration > 2:
                        if event._flag == False:
                            print("任务执行中，长按" + press_time["pause_key"] + "键暂停执行。")
                            print("Task is running, long press '" + press_time["pause_key"] + "' to pause.")
                            # 设置Event的值为True，使得线程b可以继续执行
                            event.set()
                        else:
                            # 设置Event的值为False，使得线程b暂停执行
                            print("任务已暂停，长按" + press_time["pause_key"] + "键继续执行...")
                            print("Task paused, long press '" + press_time["pause_key"] + "' to continue...")
                            event.clear()
                        press_time["duration"] = time.time()
                        press_time["is_pressed"] = False
                    # print("按下p键时间：", press_time["duration"])
        except:
            pass
    return on_press

def on_release_creator(event, press_time):
    def on_release(key):
        try:
            # duration = time.time() - press_time["duration"]
            # # print("松开p键时间：", time.time(), "Duration: ", duration)
            # if duration > 2.5 and key.char == 'p':
            #     if event._flag == False:
            #         print("任务执行中，按p键暂停执行。")
            #         print("Task is running, press 'p' to pause.")
            #         # 设置Event的值为True，使得线程b可以继续执行
            #         event.set()
            #     else:
            #         # 设置Event的值为False，使得线程b暂停执行
            #         print("任务已暂停，按p键继续执行...")
            #         print("Task paused, press 'p' to continue...")
            #         event.clear()
            #     press_time["duration"] = time.time()
            press_time["is_pressed"] = False
        except:
            pass
    return on_release


def monitor_keyboard(c, service, event):
    # 判断是否使用预设的暂停键，若无则默认为"P"
    if c.pause_key == "p":
        try:
            pause_key = service["pauseKey"]
        except:
            pause_key = "p"
    else:
        pause_key = c.pause_key

    # 初始化按键按压信息
    press_time = {"duration": 0, "is_pressed": False, "pause_key": pause_key}

    # 打印提示信息，告知用户如何暂停和恢复任务
    print("\n\n----------------------------------")
    print(
        "正在运行任务，长按键盘" + pause_key + "键可暂停任务的执行以便手工操作浏览器如输入验证码；如果想恢复任务的执行，请再次长按" + pause_key + "键。")
    print(
        "Running Task, long press '" + pause_key + "' to pause the Task for manual operation of the browser such as entering the verification code; If you want to resume the execution of the Task, please long press '" + pause_key + "' again.")
    print("----------------------------------\n\n")

    # 使用pykeyboard监听器监听键盘输入，实现任务的暂停和继续
    # try:
    #     if c.keyboard:
    #         with Listener(on_press=on_press_creator(press_time, event),
    #                       on_release=on_release_creator(event, press_time)) as listener:
    #             listener.join()
    # except:
    #     pass  # 若监听器无法启用，则静默失败，不作任何输出
        # print("您的操作系统不支持暂停功能。")
        # print("Your operating system does not support the pause function.")
