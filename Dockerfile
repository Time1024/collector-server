ARG PYTHON_VERSION=3.10

FROM python:${PYTHON_VERSION}-slim-bookworm AS builder

COPY requirements.txt /requirements.txt

RUN python -m pip install --upgrade pip
RUN pip config set global.index-url https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple
RUN pip install --no-cache-dir -r /requirements.txt

COPY src /opt/src
COPY run.py /opt
RUN python /opt/run.py
