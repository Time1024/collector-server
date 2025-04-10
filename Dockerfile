FROM myregistry.local:5000/library/python:3.10

COPY requirements.txt /requirements.txt

RUN python -m pip install --upgrade pip
RUN pip config set global.index-url https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple
RUN pip install --no-cache-dir -r /requirements.txt

# 确保基本工具存在
RUN apt-get update && \
    apt-get install -y \
    libx11-xcb1 \
    libxcomposite1 \
    libxcursor1 \
    libxdamage1 \
    libxrandr2 \
    libxss1 \
    libxkbcommon0 \
    libgtk-3-0 \
    libnss3 \
    libasound2 \
    libappindicator3-1 \
    libatk-bridge2.0-0 \
    libgbm1 \
    libnspr4

COPY src /opt/src
RUN rm -rf /opt/src/third_tools/windows_driver

COPY run.py /opt
WORKDIR /opt/src
CMD ["python", "../run.py"]
