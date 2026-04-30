# 使用 docker.1ms.run 的 Python 3.10 镜像作为基础镜像
FROM docker.1ms.run/library/python:3.10

# 系统换源（保持不变）
RUN echo 'deb https://mirrors.aliyun.com/debian trixie main' > /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian trixie-updates main' >> /etc/apt/sources.list && \
    apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /code
COPY requirements.txt .

# 【超时1000秒 + 清华稳定源】，彻底解决超时
RUN pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple  --default-timeout=1000
RUN pip install -i https://pypi.tuna.tsinghua.edu.cn/simple  \
    --trusted-host pypi.tuna.tsinghua.edu.cn \
    --default-timeout=1000 \
    -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]