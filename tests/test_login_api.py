"""软件测试实践：登录接口自动化测试用例（真实 HTTP 服务 + requests）。

对应用例设计文档：docs/login-test-cases.md（编号 LC-01 ~ LC-30）
运行方式（仓库根目录）：
    .venv/Scripts/python.exe -m pytest tests/test_login_api.py -v
    .venv/Scripts/python.exe -m pytest tests/test_login_api.py -v --html=reports/login-report.html

设计方法：等价类划分 / 边界值分析 / 判定表 / 场景法 / 错误推测。
"""
from __future__ import annotations

import requests
import pytest


def _login(base: str, payload: dict | None = None, **kw) -> requests.Response:
    """发送 /api/login 请求（默认 JSON 请求体）。"""
    return requests.post(f"{base}/api/login", json=payload, **kw)


# ============ 正常场景（等价类 - 有效输入）============
# LC-01 正确用户名 + 密码 -> 登录成功
def test_login_ok_admin(demo_server_url):
    r = _login(demo_server_url, {"username": "admin", "password": "123456"})
    assert r.status_code == 200
    body = r.json()
    assert body["token"] == "demo-token-123"
    assert body["user"] == "admin"


# LC-02 发现点：实现不做用户存在性校验，任意用户名 + 正确密码均可登录
def test_login_ok_any_username(demo_server_url):
    r = _login(demo_server_url, {"username": "nobody_here", "password": "123456"})
    assert r.status_code == 200
    assert r.json()["user"] == "nobody_here"


# LC-03 用户名前后空格会被 trim
def test_login_username_trimmed(demo_server_url):
    r = _login(demo_server_url, {"username": "  admin  ", "password": "123456"})
    assert r.status_code == 200
    assert r.json()["user"] == "admin"


# LC-04 中文用户名 + 正确密码
def test_login_unicode_username(demo_server_url):
    r = _login(demo_server_url, {"username": "测试用户", "password": "123456"})
    assert r.status_code == 200
    assert r.json()["user"] == "测试用户"


# LC-05 发现点：契约仅定义 application/json，实现额外兼容表单提交（宽松行为）
def test_login_form_ok(demo_server_url):
    r = requests.post(f"{demo_server_url}/api/login",
                      data={"username": "admin", "password": "123456"})
    assert r.status_code == 200


# ============ 无效输入（等价类 - 无效，契约要求 400）============
@pytest.mark.parametrize("payload,case", [
    ({},                                            "LC-06 缺全部字段"),
    ({"password": "123456"},                        "LC-07 缺 username"),
    ({"username": "admin"},                         "LC-08 缺 password"),
    ({"username": "", "password": "123456"},        "LC-09 用户名为空字符串"),
    ({"username": "   ", "password": "123456"},     "LC-10 用户名全空白"),
    ({"username": "admin", "password": ""},         "LC-11 密码为空字符串"),
    ({"username": "admin", "password": None},       "LC-12 密码为 null"),
    ({"username": "admin", "password": 0},          "LC-13 密码为数字 0（falsy 被当成空）"),
])
def test_login_required_fields_400(demo_server_url, payload, case):
    r = _login(demo_server_url, payload)
    assert r.status_code == 400, f"{case} 应返回 400，实际 {r.status_code}：{r.text}"
    assert "error" in r.json()


# ============ 密码错误（等价类 - 无效，契约要求 401）============
@pytest.mark.parametrize("password,case", [
    ("wrong",       "LC-14 完全错误的密码"),
    ("1234567",     "LC-15 密码多一位"),
    ("12345",       "LC-16 密码少一位"),
    ("123456 ",     "LC-17 发现点：密码不 trim，末尾空格视为不同密码（与 username 不对称）"),
])
def test_login_wrong_password_401(demo_server_url, password, case):
    r = _login(demo_server_url, {"username": "admin", "password": password})
    assert r.status_code == 401, f"{case} 应返回 401，实际 {r.status_code}：{r.text}"


# ============ 边界值 ============
# LC-18 发现点：无长度限制，超长用户名也能登录（建议增加长度校验）
def test_login_long_username(demo_server_url):
    r = _login(demo_server_url, {"username": "a" * 1000, "password": "123456"})
    assert r.status_code == 200


# LC-19 超长密码 -> 密码错误 401
def test_login_long_password(demo_server_url):
    r = _login(demo_server_url, {"username": "admin", "password": "a" * 1000})
    assert r.status_code == 401


# LC-20 发现点：用户名原样回显，前端渲染未转义时存在 XSS 隐患
def test_login_special_chars_username(demo_server_url):
    evil = "<script>alert('xss')</script>"
    r = _login(demo_server_url, {"username": evil, "password": "123456"})
    assert r.status_code == 200
    assert r.json()["user"] == evil


# LC-21 发现点：注入串未触发 SQL 注入（无数据库查询），但再次暴露"无用户校验"
def test_login_sql_injection_probe(demo_server_url):
    r = _login(demo_server_url, {"username": "admin' OR '1'='1", "password": "123456"})
    assert r.status_code == 200


# ============ 判定表（条件组合）============
# LC-22~LC-25 四组组合：用户名/密码 有无 × 密码对错
def test_decision_table_combinations(demo_server_url):
    cases = [
        # (payload, 期望状态码, 说明)
        ({"username": "admin", "password": "123456"}, 200, "有用户名+有密码+密码正确"),
        ({"username": "admin", "password": "bad"},    401, "有用户名+有密码+密码错误"),
        ({"password": "123456"},                       400, "无用户名+有密码"),
        ({"username": "admin"},                        400, "有用户名+无密码"),
    ]
    for payload, expected, desc in cases:
        r = _login(demo_server_url, payload)
        assert r.status_code == expected, f"{desc} 应返回 {expected}，实际 {r.status_code}"


# ============ 场景法 / 协议层 ============
# LC-26 token 为非空字符串
def test_login_token_is_string(demo_server_url):
    r = _login(demo_server_url, {"username": "admin", "password": "123456"})
    token = r.json()["token"]
    assert isinstance(token, str) and len(token) > 0


# LC-27 发现点：token 是固定值 demo-token-123，无时效与差异（演示用，生产需改进）
def test_login_token_stable_across_calls(demo_server_url):
    t1 = _login(demo_server_url, {"username": "admin", "password": "123456"}).json()["token"]
    t2 = _login(demo_server_url, {"username": "admin", "password": "123456"}).json()["token"]
    assert t1 == t2 == "demo-token-123"


# LC-28 错误方法 -> 405
def test_login_get_method_405(demo_server_url):
    r = requests.get(f"{demo_server_url}/api/login")
    assert r.status_code == 405


# LC-29 非 JSON 请求体 -> 400
def test_login_non_json_body_400(demo_server_url):
    r = requests.post(f"{demo_server_url}/api/login", data="not-json",
                      headers={"Content-Type": "text/plain"})
    assert r.status_code == 400


# ============ 错误推测 ============
# LC-30 多余字段不影响登录（宽松处理）
def test_login_extra_fields_ignored(demo_server_url):
    r = _login(demo_server_url, {"username": "admin", "password": "123456", "role": "admin"})
    assert r.status_code == 200
