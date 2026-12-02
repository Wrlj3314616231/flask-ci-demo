"""应用工厂模块。

用工厂函数 create_app() 而不是模块级 app 变量，好处是：
1. 测试时可以反复创建互不干扰的实例；
2. 部署时通过环境变量 APP_VERSION 注入提交号，容器里能直接看到当前跑的是哪次构建。
"""
import os

from flask import Flask


def create_app(config: dict | None = None) -> Flask:
    """创建并返回一个 Flask 应用实例。

    :param config: 可选的覆盖配置，测试里用来写入 TESTING=True。
    """
    app = Flask(__name__)

    # 版本号来自环境变量，流水线部署时传 github.sha，本地默认 dev-local
    app.config["APP_VERSION"] = os.getenv("APP_VERSION", "dev-local")

    if config:
        app.config.update(config)

    # 延迟导入，避免循环引用（routes 里要用 current_app）
    from .routes import bp

    app.register_blueprint(bp)
    return app
