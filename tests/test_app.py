"""单元测试：全部基于 Flask 官方推荐的 test_client，不启动真实端口。"""
import pytest

from app import create_app
from app import routes as routes_module


@pytest.fixture()
def client():
    """每个用例开始前清空内存数据，并给一个 TESTING 模式的应用。"""
    routes_module.reset_items()
    app = create_app({"TESTING": True, "APP_VERSION": "test-suite"})
    with app.test_client() as test_client:
        yield test_client


def test_healthz_returns_ok(client):
    """健康检查必须返回 200 且 status=ok，否则部署探活会失败。"""
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_version_reads_from_config(client):
    """版本号应来自配置注入，而不是写死在代码里。"""
    assert client.get("/version").get_json()["version"] == "test-suite"


def test_items_is_empty_at_start(client):
    """初始状态应当是空列表。"""
    body = client.get("/api/items").get_json()
    assert body["count"] == 0
    assert body["items"] == []


def test_add_item_success(client):
    """正常新增一条待办，返回 201 且内容一致。"""
    resp = client.post("/api/items", json={"title": "写实验报告"})
    assert resp.status_code == 201
    assert resp.get_json()["title"] == "写实验报告"

    # 新增后列表长度应为 1
    assert client.get("/api/items").get_json()["count"] == 1


@pytest.mark.parametrize(
    "payload",
    [
        {},                      # 完全没有 body
        {"title": "   "},        # 只有空白字符，strip 后为空
        {"title": None},         # 显式传 null
    ],
)
def test_add_item_rejects_invalid_title(client, payload):
    """参数校验用例：三种非法输入都必须返回 400，而不是 500 或 201。"""
    resp = client.post("/api/items", json=payload)
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "title 不能为空"
