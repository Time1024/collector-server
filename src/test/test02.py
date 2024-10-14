
if __name__ == '__main__':
    file_path = 'D:\\tmp\\file0806\\Python 核心技术与实战\\开篇词 |  从工程的角度深入理解1Python.mhtml'
    file_path = (file_path.replace('/', "").replace('\\', "")
            .replace('|', '')).replace('  ', ' ')
    with open(file_path, 'w', newline='') as sf:
        sf.write('hello world')