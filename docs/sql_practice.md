# SQL 数据校验练习

> 背景：登录/下单类接口测试中，"业务返回 200" 不等于"数据正确"。
> 本练习用 SQLite 模拟 demo_app 场景，练习用 SQL 验证数据落库正确性。
> 直接在命令行执行：`sqlite3 docs/practice.db`（Windows 无 sqlite3 命令可装，或用 Python：`.venv/Scripts/python.exe -c "import sqlite3; ..."`）

## 1. 建表 + 造数

```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL,
  login_count INTEGER DEFAULT 0
);

CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL,
  amount REAL NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT
);

INSERT INTO users (username, password, login_count) VALUES
  ('admin', '123456', 5),
  ('alice', 'abc123', 0);

INSERT INTO orders (user_id, amount, status, created_at) VALUES
  (1, 99.90, 'paid',   '2025-08-01 10:00:00'),
  (1, 19.50, 'paid',   '2025-08-01 11:30:00'),
  (2, 299.00,'pending','2025-08-02 09:00:00'),
  (1, 5.00,  'cancelled','2025-08-02 12:00:00');
```

## 2. 测试场景 → SQL 验证（照着敲一遍）

| 测试场景 | SQL | 验证点 |
|---|---|---|
| 登录后 login_count +1 | `UPDATE users SET login_count = login_count + 1 WHERE username='admin'; SELECT login_count FROM users WHERE username='admin';` | 5 → 6 |
| 下单后订单落库 | `SELECT * FROM orders WHERE user_id=1 ORDER BY created_at DESC;` | 记录存在、金额/状态正确 |
| 用户订单总额统计 | `SELECT u.username, COUNT(o.id) AS cnt, SUM(o.amount) AS total FROM users u LEFT JOIN orders o ON u.id=o.user_id GROUP BY u.id;` | admin: 3 单；alice: 1 单 |
| 只统计已支付订单 | `SELECT COUNT(*), SUM(amount) FROM orders WHERE status='paid';` | 2 单，119.40 |
| 找脏数据（有订单无用户） | `SELECT o.id, o.user_id FROM orders o LEFT JOIN users u ON o.user_id=u.id WHERE u.id IS NULL;` | 应为空（删一个用户后可看到结果） |
| 重复用户名防重 | `INSERT INTO users (username, password) VALUES ('admin', 'x');` | 应报 UNIQUE 约束错误 |

## 3. 复盘问题（面试常问）
1. 接口返回 200 就代表数据写对了吗？还需要验证什么？（→ 查库）
2. 为什么要用 `LEFT JOIN` 而不是 `JOIN` 找脏数据？
3. `GROUP BY` 时如何过滤聚合结果？（→ `HAVING`）
