# 🧪 Software Testing Practice — 接口自动化测试实践

> [!IMPORTANT]
> **本仓库的内容已并入 [auto-test-demo](https://github.com/lefan17/auto-test-demo)，此仓库已归档、不再更新。**
>
> 合并原因：这两个仓库在讲同一件事——"怎么设计接口测试用例"。分开维护的代价是
> 两边都要改、两边都会过期，而面试时反而要解释"为什么你有两个框架项目"。
> 现在登录接口的用例、契约文档、SQL 练习和报告模板都在 auto-test-demo 里，
> 和接口/UI/MES 用例共用同一套 fixture 与 CI，是一份能**真跑起来**的工程。

## 内容去哪了

| 本仓库的内容 | 现在的地址（auto-test-demo） |
|---|---|
| `demo_app/app.py`（Flask 被测服务，27 条用例的对象） | `login_app/app.py` —— **改写为 FastAPI**，行为契约逐条保持 |
| `tests/test_login_api.py`（27 条用例） | `testcases/login/test_login_contract.py`（29 条，用 5 种设计方法重新组织） |
| `tests/conftest.py`（会话级起服务） | `testcases/login/conftest.py` + `login_server_ctl.py`（独立控制模块，端口系统分配） |
| `docs/login-test-cases.md` | `docs/login-test-cases.md`（扩展为 30 条设计表 + 方法映射 + 6 个发现点） |
| `docs/sql_practice.md` | `docs/sql_practice.md`（补上"MES 用例里这套断言是怎么落的"） |
| `docs/test_report_template.md` | `docs/test_report_template.md`（补"好报告 vs 坏报告"对照） |
| `demo_app/openapi.json` | 契约改由 `docs/login-contract.md` 描述，并附**契约 vs 实现差异表** |

新版比这里多了什么：

- **契约与实现的分歧被显式记录** —— 原仓库的 openapi.json 描述的是"应该是什么样"，
  但没写清实现哪里不一样。新版用一张差异表把 FIND-01~06 逐条对上用例编号。
- **用例断言的是当前行为而非期望行为** —— 原仓库的用例期望缺陷被修复，会常年红着；
  新版钉住当前行为，改了才报警。理由见新仓库 README 的「缺陷清单与用例的分工」。
- **被测服务为什么不用 Flask 用 FastAPI** —— auto-test-demo 已为 MES 后端装了 FastAPI，
  再引入 Flask 会让依赖背两套 Web 框架。27 条用例测的是行为契约（trim 不对称、
  固定 token、无长度限制），不是框架 API，所以改写后逐条保持，21 个场景比对过。

## 为什么保留这个仓库

不删，是因为它记录了**改写前后的对照**：同一个被测服务的 Flask 版和 FastAPI 版、
27 条用例和重新设计后的 29 条，两边的差异本身就是一份材料——
比如「用 pydantic 接参会把契约要求的 400 变成 422」这个坑，
只有对照过两个版本才讲得清楚。

## 原项目说明（归档前内容，保留备查）

- 自带一个遵循 OpenAPI 契约的 Flask 被测系统（`demo_app/`），并**预置 3 个缺陷**
- 基于契约完成 **30 条用例设计**（等价类 / 边界值 / 判定表 / 场景法 / 错误推测），
  落地为 **27 条 pytest 自动化用例**
- 产出**测试报告模板**与 **SQL 数据校验实践**

| 实践方向 | 内容 |
|---|---|
| 接口自动化测试 | pytest + requests，登录接口用例（参数化 / 断言 / fixture / 会话级服务） |
| 用例设计 | 30 条用例：等价类 / 边界值 / 判定表 / 场景法 / 错误推测 |
| 契约测试 | 基于 OpenAPI 契约验证实现与契约的一致性 |
| 数据校验 | SQL 验证数据落库正确性（JOIN / 聚合统计 / 脏数据排查） |
| 测试报告 | 报告模板 + pytest-html 示例报告 |

技术栈：Python · Flask · pytest · requests · pytest-html · OpenAPI

> 代码仍可运行（`python -m pytest tests -v`），但依赖与内容不再维护。
> 新工作请到 [auto-test-demo](https://github.com/lefan17/auto-test-demo)。
