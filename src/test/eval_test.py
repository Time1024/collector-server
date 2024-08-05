class MyTest:
    def __init__(self):
        self.outputParameters = {}
        self.date = ""

    def test(self):
        self.outputParameters["date"] = "2024-06-06"
        self.date = "2024-06-05"
        output = eval('self.date < self.outputParameters["date"]')
        print(output)

    def test02(self):
        print("start execute")
        # 定义要执行的代码字符串
        code_str = 'c=params["a"]+1; result=c+params["b"]'
        # 构造 lambda 函数并立即执行
        code = f'result = (lambda: ({code_str}))()'

        # 定义上下文字典
        context = {
            'params': {
                'a': 1,
                'b': 4
            }
        }

        try:
            # 打印要执行的代码，方便调试
            print("Executing code:", code)

            # 执行代码字符串，并将结果存储在上下文中
            exec(code, context)


            # 打印上下文内容，检查 'result' 是否被正确设置
            print("Context after exec:", context)

            # 打印结果
            print(context.get('result', 'Result not found'))
        except Exception as e:
            print(f"执行代码时出错: {e}")

if __name__ == '__main__':
    my_test = MyTest()
    my_test.test02()
