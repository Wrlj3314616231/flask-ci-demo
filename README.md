# flask-ci-demo

作业十一配套工程：Docker 化的极简 Flask 应用 + GitHub Actions CI/CD 流水线。

## 本地运行

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
pytest -q          # 跑单元测试
python run.py      # http://127.0.0.1:5000
```

## 容器运行

```powershell
# 本地网络访问 pypi.org 会超时，用国内镜像源构建（CI 在境外，用默认官方源即可）
docker build --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple -t flask-ci-demo:local .
docker run -d --name flask-ci-demo -p 5000:5000 -e APP_VERSION=local flask-ci-demo:local
```

## 流水线

`push` 到 `main` 后依次执行：单元测试 → 构建并推送镜像 → self-hosted runner 上部署 → 健康检查。

需要的 Secrets：`DOCKERHUB_USERNAME`、`DOCKERHUB_TOKEN`。
