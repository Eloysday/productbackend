# Python 3.10 基础镜像。docker.1ms.run 已失效，换 daocloud 国内镜像（与 dev/qa compose 前端镜像同源）
FROM m.daocloud.io/docker.io/library/python:3.10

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