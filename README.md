# 🧪 Software Testing Practice — 接口自动化测试实践

> 一个面向软件测试岗位的作品级实践项目：**契约驱动的接口自动化测试 + 用例设计体系 + 测试报告与 SQL 数据校验文档**。
>
> 配套项目：🤖 [agent-test-hub](https://github.com/lefan17/agent-test-hub)（LangGraph 编排的 Agent 自动测试系统，从 OpenAPI 契约自动生成用例、执行测试、归因缺陷并产出报告）

## 项目简介

- 自带一个遵循 OpenAPI 契约的 Flask 被测系统（`demo_app/`），并**预置 3 个缺陷**，用于练习缺陷发现与契约一致性验证
- 基于契约完成 **30 条用例设计**（等价类 / 边界值 / 判定表 / 场景法 / 错误推测），落地为 **27 条 pytest 自动化用例**
- 产出标准化**测试报告模板**与 **SQL 数据校验实践**，覆盖「功能 → 接口 → 数据」完整验证链路

## 覆盖的测试实践

| 实践方向 | 内容 | 位置 |
|---|---|---|
| 接口自动化测试 | pytest + requests，27 条登录接口用例（参数化 / 断言 / fixture / 会话级服务） | `tests/test_login_api.py` |
| 用例设计 | 30 条用例：等价类 / 边界值 / 判定表 / 场景法 / 错误推测 | `docs/login-test-cases.md` |
| 契约测试 | 基于 OpenAPI 契约验证实现与契约的一致性 | `demo_app/openapi.json` |
| 数据校验 | SQL 验证数据落库正确性（JOIN / 聚合统计 / 脏数据排查） | `docs/sql_practice.md` |
| 测试报告 | 报告模板 + pytest-html 示例报告 | `docs/test_report_template.md` / `reports/login-report.html` |

## 目录结构

```
software-testing-practice/
├── demo_app/                  # 被测系统（SUT）：Flask 服务 + OpenAPI 契约 + 预置缺陷
│   ├── app.py
│   └── openapi.json
├── tests/
│   ├── conftest.py            # 会话级 fixture：启动真实 HTTP 服务
│   └── test_login_api.py      # 27 条登录接口自动化用例（LC-01 ~ LC-30）
├── docs/
│   ├── login-test-cases.md    # 30 条用例设计（含测试发现点）
│   ├── test_report_template.md# 测试报告模板
│   └── sql_practice.md        # SQL 数据校验实践
├── reports/
│   └── login-report.html      # pytest-html 生成的示例报告
├── requirements.txt
└── pyproject.toml
```

## 快速开始

```bash
# 1. 创建虚拟环境并安装依赖
python -m venv .venv
# Windows cmd: .venv\Scripts\activate   /   Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt

# 2. 运行 27 条登录接口自动化用例
python -m pytest tests -v

# 3. 生成 HTML 测试报告
python -m pytest tests --html=reports/login-report.html --self-contained-html

# 4. 启动被测系统，用 curl / Postman 手工验证
python demo_app/app.py
# 另开终端：
curl -X POST http://127.0.0.1:5001/api/login -H "Content-Type: application/json" -d '{"username":"admin","password":"123456"}'
curl -X POST http://127.0.0.1:5001/api/login -H "Content-Type: application/json" -d '{"username":"admin","password":"wrong"}'
```

## 被测系统与预置缺陷

被测系统为待办清单服务（Flask），契约见 `demo_app/openapi.json`；实现与契约的偏差即缺陷，用于验证测试能否真正「发现」问题：

| 编号 | 接口 | 契约要求 | 实际实现 |
|---|---|---|---|
| BUG-API-001 | `GET /api/todos?status=invalid` | 400 | 500 |
| BUG-API-002 | `POST /api/todos`（空 title） | 400 | 200 并写入脏数据 |
| FLAKY-001 | `GET /api/flaky` | 稳定 200 | 约 10% 概率 503（验证重试机制） |

配套的 agent-test-hub 可从契约自动发现上述缺陷；本仓库以登录接口为切入点，沉淀用例设计、自动化与报告方法论。

## 测试发现示例（登录接口）

- 无用户存在性校验：任意用户名 + 正确密码均可登录
- username / password 处理不对称（用户名 trim、密码不 trim）
- 输入长度无限制；用户名原样回显（前端需转义，防 XSS）
- token 为固定值，无签发与过期机制（演示实现，生产需改进）

## 技术栈

Python · Flask · pytest · requests · pytest-html · OpenAPI
