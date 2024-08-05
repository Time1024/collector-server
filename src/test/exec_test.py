import time

if __name__ == '__main__':
    params = {
        'PageUrl': 'https://data.eastmoney.com/report/zw_industry.jshtml?infocode=AP202408021639126141'
    }

    # 压缩代码成一行
    # code = 'a=params[\'num\'];b=a+1; c=a+b+3'
    code = '''urls = params['PageUrl'].split("infocode=")
baseUrl = "https://pdf.dfcfw.com/pdf/H3_@1@_1.pdf?@2@.pdf"
baseUrl = baseUrl.replace("@1@", urls[1])
DownloadUrl= baseUrl.replace("@2@", str(time.time()))'''

    # 执行压缩后的代码
    exec(code, globals(), {'params': params, 'time': time})


    print(params)


def test2():
    code = """
a=1
b=4
print()
output = a + b + 3
c=6
    """

    output = exec(code)
    print(output)
