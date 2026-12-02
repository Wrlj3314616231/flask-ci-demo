# 基础镜像固定到 minor 版本，避免 python:3-latest 某天漂移导致构建突然失败
FROM python:3.12-slim

# PYTHONDONTWRITEBYTECODE：不生成 .pyc，容器更干净
# PYTHONUNBUFFERED：日志不缓冲，docker logs 能实时看到，健康检查失败时便于排查
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 构建参数：默认官方源（GitHub 托管构建机在境外，访问 pypi.org 最快）；
# 本地网络访问 pypi.org 超时时，用 --build-arg PIP_INDEX_URL 换成国内镜像，不必改文件
ARG PIP_INDEX_URL=https://pypi.org/simple

WORKDIR /app

# 先拷依赖清单再装依赖：只要 requirements.txt 不变，这一层就命中 BuildKit 缓存，
# 改代码时不用每次重装 Flask/gunicorn
COPY requirements.txt .
# --retries/--timeout：默认超时只有 15 秒，弱网下单个包就会 Read timed out
RUN pip install --no-cache-dir --retries 5 --timeout 60 \
        --index-url "$PIP_INDEX_URL" -r requirements.txt

# 再拷业务代码
COPY app ./app
COPY run.py .

# 用非 root 用户运行，降低容器被攻破后的影响面
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 5000

# HEALTHCHECK 让 docker ps 能显示 healthy/unhealthy，部署脚本可据此判断
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:5000/healthz')"

# 生产用 gunicorn，不用 flask run（flask 内置服务器是单线程开发服务器）
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "run:app"]
