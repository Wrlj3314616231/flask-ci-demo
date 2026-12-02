"""本地开发入口。

生产环境不走这个文件，而是由 gunicorn 直接加载 run:app，见 Dockerfile 的 CMD。
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    # 0.0.0.0 是为了让宿主机/容器外部也能访问；debug 仅限本地开发
    app.run(host="0.0.0.0", port=5000, debug=True)
