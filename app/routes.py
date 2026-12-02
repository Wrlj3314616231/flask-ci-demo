"""路由模块：一个最小的待办清单 API。

刻意保持"无外部依赖"（不连数据库、不连 Redis），这样 CI 里的单元测试
在干净环境里必然可复现，也能让容器镜像保持很小。
"""
from flask import Blueprint, current_app, jsonify, request

bp = Blueprint("api", __name__)

# 内存存储：仅用于演示，容器重启即清空。真实项目请替换为数据库
ITEMS: list[dict] = []


def reset_items() -> None:
    """清空数据，供单元测试的 fixture 调用，保证用例之间互不影响。"""
    ITEMS.clear()


@bp.get("/")
def index():
    """首页：返回一段极简 HTML，浏览器访问时能直观看到当前版本。"""
    return (
        "<h1>Flask CI/CD Demo</h1>"
        f"<p>当前版本：{current_app.config['APP_VERSION']}</p>"
        "<p>可用接口：GET /healthz、GET /version、GET /api/items、POST /api/items</p>"
    )


@bp.get("/healthz")
def healthz():
    """健康检查端点：部署后的探活、Docker HEALTHCHECK 都打这个地址。"""
    return jsonify(status="ok", version=current_app.config["APP_VERSION"]), 200


@bp.get("/version")
def version():
    """返回版本号，用来确认线上跑的是不是刚推的那次提交。"""
    return jsonify(version=current_app.config["APP_VERSION"])


@bp.get("/api/items")
def list_items():
    """查询全部待办。"""
    return jsonify(count=len(ITEMS), items=ITEMS)


@bp.post("/api/items")
def add_item():
    """新增一条待办；title 为空或缺失时返回 400。"""
    payload = request.get_json(silent=True) or {}
    title = (payload.get("title") or "").strip()

    if not title:
        # 参数校验失败属于客户端错误，用 400 而不是 500
        return jsonify(error="title 不能为空"), 400

    item = {"id": len(ITEMS) + 1, "title": title, "done": False}
    ITEMS.append(item)
    return jsonify(item), 201
