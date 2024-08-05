from datetime import datetime, timedelta


def set_current_date(self):
    current_date = datetime.now()
    self.str_today = current_date.strftime("%Y-%m-%d")
    self.num_today = current_date.strftime("%Y%m%d")

    yesterday = current_date - timedelta(days=1)
    self.str_yesterday = yesterday.strftime("%Y-%m-%d")
    self.num_yesterday = yesterday.strftime("%Y%m%d")

def break_by_date(self, code_str):

    expression = code_str[len("break:"):]
    arr = expression.split("@")
    if len(arr) <= 2:
        return 1

    # 定义可能的日期格式列表
    possible_formats = ["%Y/%m/%d %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y%m%d %H:%M:%S", "%Y-%m-%d", "%Y%m%d", "%Y/%m/%d"]
    # 尝试解析日期字符串
    input_date = 0
    for format in possible_formats:
        try:
            date_object = datetime.strptime(self.outputParameters[arr[0]], format)
            # 如果成功解析，则打印新格式的日期字符串并跳出循环
            input_date = int(date_object.strftime("%Y%m%d"))
            break
        except ValueError:
            # 如果解析失败，则继续尝试下一个可能的格式
            continue

    current_date = datetime.now()

    if arr[2] == "today":
        date = int(current_date.strftime("%Y%m%d"))
    elif arr[2] == "yesterday":
        yesterday = current_date - timedelta(days=1)
        date = int(yesterday.strftime("%Y%m%d"))
    else:
        target_date = datetime.strptime(self.outputParameters[arr[2]], "%Y-%m-%d")
        date = int(target_date.strftime("%Y%m%d"))

    print("input code: " + code_str + ", input date: " + str(input_date) + ", today: " + str(date))

    if arr[1] == '<':
        return 0 if input_date < date else 1

    if arr[1] == '<=':
        return 0 if input_date <= date else 1

    if arr[1] == '>':
        return 0 if input_date > date else 1

    if arr[1] == '>=':
        return 0 if input_date >= date else 1

    if arr[1] == '==':
        return 0 if input_date == date else 1

def date_comparison_with_today(self, code_str):

    expression = code_str[len("break:"):]
    arr = expression.split("@")
    if len(arr) <= 2:
        return 1

    # 定义可能的日期格式列表
    possible_formats = ["%Y/%m/%d %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y%m%d %H:%M:%S", "%Y-%m-%d", "%Y%m%d", "%Y/%m/%d"]