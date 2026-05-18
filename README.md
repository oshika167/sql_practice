# Lab System（实验室检验系统）

练手项目，**第一阶段不追求完整业务**，而是围绕 **数据库设计 + ORM + SQL** 建立后端工程能力。

技术栈（约定）：

| 层级 | 选型 |
|------|------|
| API | FastAPI |
| ORM | SQLAlchemy 2.x |
| 数据库 | PostgreSQL（支持 `EXPLAIN ANALYZE`） |
| 迁移 | Alembic |
| 校验 | Pydantic v2 |

---

## 项目目录

```
sql_practice/
├── README.md                 # 本文件：目标、计划、完成标准
├── requirements.txt
├── .env.example              # 复制为 .env 后填写 DATABASE_URL
├── app/
│   ├── main.py               # FastAPI 入口
│   ├── config.py             # 配置
│   ├── database.py           # Engine / Session / get_db
│   ├── models/               # ORM 模型（按步骤逐步实现）
│   │   ├── patient.py        # ①
│   │   ├── encounter.py      # ②
│   │   ├── lab_order.py      # ③
│   │   ├── lab_item.py       # ④
│   │   └── lab_result.py     # ⑤
│   ├── schemas/              # 请求/响应 DTO
│   ├── api/v1/               # 路由（与步骤对应）
│   │   ├── patients.py
│   │   ├── encounters.py
│   │   ├── lab_orders.py
│   │   ├── lab_items.py
│   │   ├── lab_results.py
│   │   └── queries.py        # ⑦ 复杂 JOIN 查询
│   └── services/             # 事务、批量、分页等业务逻辑
├── alembic/versions/         # 数据库迁移
├── scripts/
│   ├── init_lab_items.py     # ④ 字典初始化
│   ├── seed_data.py          # ⑧ 海量测试数据
│   └── sql/
│       ├── indexes.sql       # ⑨ 索引实验
│       └── explain_queries.sql
└── tests/
```

### 数据模型关系（总览）

```
patient (1) ──< encounter (N) ──< lab_order (N) ──< lab_result (N)
                                                      │
                                              lab_item (字典)
```

---

## 第一阶段：实施计划（顺序不可打乱）

> 每一步都在练特定数据库能力；跳步会导致后面 JOIN / 索引 / 分页实验没有意义。

### 第 1 步：患者管理

| 项 | 内容 |
|----|------|
| 接口 | `POST /patients` |
| 字段 | `patient_code`（唯一）、`name`、`gender`、`birth_date` |
| 训练点 | `UNIQUE` 约束；`patient_code` 索引；第一个 ORM 模型 `class Patient(Base)` |
| 交付 | 模型 + 迁移 + 创建接口；能解释为何业务编号要 UNIQUE + 索引 |

**检查清单**

- [ ] `patient_code` 有 UNIQUE 约束
- [ ] `patient_code` 有索引（或 UNIQUE 自带索引，能说清区别）
- [ ] Alembic 迁移可重复执行

---

### 第 2 步：就诊记录

| 项 | 内容 |
|----|------|
| 接口 | `POST /encounters` |
| 字段 | `encounter_code`、`patient_id`、`encounter_time` |
| 训练点 | 外键 `FOREIGN KEY (patient_id) REFERENCES patient(id)`；一对多；`relationship()` |
| ORM | `Patient.encounters` / `Encounter.patient` |

**检查清单**

- [ ] 外键在数据库层存在（不只 ORM 声明）
- [ ] 删除/更新策略明确（如 `ON DELETE RESTRICT`）
- [ ] 能画出 Patient → Encounter 一对多关系图

---

### 第 3 步：检验申请单

| 项 | 内容 |
|----|------|
| 接口 | `POST /lab-orders` |
| 关系 | 一个 `encounter` → 多个 `lab_order` |
| 训练点 | 第二层外键；为后续多层 JOIN 铺路 |

**检查清单**

- [ ] `lab_order.encounter_id` → `encounter.id`
- [ ] 链路：patient → encounter → lab_order 可串联

---

### 第 4 步：检验项目字典

| 项 | 内容 |
|----|------|
| 初始化 | WBC、RBC、Hb、Cr、ALT、AST |
| 字段 | `loinc_code`（LOINC）、`item_name` |
| 训练点 | `loinc_code` UNIQUE；字典表 / concept 表思想 |

**检查清单**

- [ ] 同一 LOINC 不能对应两条记录
- [ ] 脚本能幂等初始化（`scripts/init_lab_items.py`）
- [ ] 能说明：为何真实系统要有 dictionary / mapping 表

---

### 第 5 步：检验结果（核心大表）

| 项 | 内容 |
|----|------|
| 接口 | `POST /lab-results` |
| 字段 | `order_id`、`item_id`、`result_value`、`unit` |
| 训练点 | 双外键；全项目性能优化的中心表 |

**检查清单**

- [ ] `order_id` → `lab_order`，`item_id` → `lab_item`
- [ ] 理解为何 `lab_result` 会是数据量最大的表

---

### 第 6 步：批量导入（事务）

| 项 | 内容 |
|----|------|
| 接口 | `POST /lab-results/batch`，body 为 JSON 数组 |
| 训练点 | **事务**：100 条中第 50 条失败 → 全部回滚，不能只插一半 |

**检查清单**

- [ ] `try: commit()` / `except: rollback()` 正确
- [ ] 故意制造失败用例，验证无脏数据
- [ ] 能解释 ACID 中 Atomicity 在此处的含义

---

### 第 7 步：第一次复杂查询（JOIN 核心）

**需求**：查询某患者全部检验结果。

```sql
SELECT
    p.name,
    li.item_name,
    lr.result_value
FROM patient p
JOIN encounter e
    ON p.id = e.patient_id
JOIN lab_order lo
    ON e.id = lo.encounter_id
JOIN lab_result lr
    ON lo.id = lr.order_id
JOIN lab_item li
    ON lr.item_id = li.id
WHERE p.patient_code = 'P001';
```

| 训练点 | JOIN、ORM 关联查询、`EXPLAIN ANALYZE`、ORM 本质是 SQL 生成器 |
| 交付 | 原生 SQL 版 + ORM 版；对比 ORM 生成的 SQL；记录执行计划 |

**检查清单**

- [ ] 手写 SQL 与 ORM 结果一致
- [ ] 打印/记录 ORM 实际发出的 SQL
- [ ] 对关键查询跑过 `EXPLAIN ANALYZE`

---

### 第 8 步：数据量模拟

| 表 | 目标行数 |
|----|----------|
| patient | 5,000 |
| encounter | 20,000 |
| lab_order | 100,000 |
| lab_result | 500,000 |

**原因**：小数据看不出 Seq Scan、OFFSET 慢、索引收益。

**检查清单**

- [ ] `scripts/seed_data.py` 可批量灌数（建议批量 insert / COPY）
- [ ] 各表行数达标
- [ ] 灌数前后做过简单 count 校验

---

### 第 9 步：索引优化

**实验 1**（无索引）：

```sql
EXPLAIN ANALYZE
SELECT *
FROM lab_result
WHERE order_id = 100;
```

观察：`Seq Scan`。

**实验 2**（加索引后）：

```sql
CREATE INDEX idx_lab_result_order_id ON lab_result(order_id);
```

再 `EXPLAIN ANALYZE`，观察：`Index Scan`。

**检查清单**

- [ ] 保存两次 EXPLAIN 输出对比（可写在 `scripts/sql/` 或笔记）
- [ ] 能解释：何时该给 `order_id` 建索引

---

### 第 10 步：分页优化

| 方式 | SQL 思路 | 问题 |
|------|----------|------|
| 错误示范 | `LIMIT 20 OFFSET 100000` | 大 OFFSET 慢 |
| 游标分页 | `WHERE id > :last_id LIMIT 20` | 稳定、可走索引 |

**检查清单**

- [ ] 两种分页都实现并 `EXPLAIN ANALYZE` 对比
- [ ] 能解释 OFFSET 为何在大表上慢

---

## 第一阶段完成标准（不是「接口能跑」）

完成第一阶段时，应能**口头或书面**回答：

1. 为什么这里需要索引？
2. 为什么 JOIN 会慢？如何减少无效 JOIN？
3. 为什么 `OFFSET` 在大表上慢？
4. 为什么批量导入必须用事务？
5. ORM 背后生成了什么 SQL？如何查看？
6. 什么是 N+1 查询？在本项目中如何避免？

达到以上标准，即进入「真正后端工程能力」阶段。

---

## 没有真实数据怎么办？（推荐方案）

**本项目从头到尾都不需要真实患者/检验数据。**

第一阶段练的是表结构、JOIN、索引、事务、分页——数据全部在本地**程序生成（合成数据）**即可。

| 阶段 | 数据来源 | 说明 |
|------|----------|------|
| 第 1–7 步 | 手写 API / 少量 JSON | 自己 `POST` 几条 patient、encounter 就够验证 |
| 第 4 步字典 | `scripts/init_lab_items.py` | 固定 6 项：WBC、RBC、Hb、Cr、ALT、AST |
| 第 8 步灌数 | `scripts/seed_data.py` | 随机生成 5k / 2万 / 10万 / 50万 行（姓名、编号均为假数据） |
| 第 9–10 步 | 同上大表 | 没有大表就看不到 Seq Scan / OFFSET 问题 |

`.env` 里的 `DATABASE_URL` **不是**接医院库，而是接你本机（或 Docker）里**单独建的一个空库** `lab_system`，专门给练手用，可随时 `docker compose down -v` 清空重来。

### 方案 A：Docker 起 PostgreSQL（推荐）

需要已安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/)。

```powershell
# 项目根目录
docker compose up -d

# 确认健康（可选）
docker compose ps
```

连接串（已写在 `.env.example`，一般不用改）：

```text
postgresql://postgres:postgres@localhost:5432/lab_system
```

### 方案 B：本机已装 PostgreSQL

自己建库即可，例如用 `psql` 或 pgAdmin：

```sql
CREATE DATABASE lab_system;
```

`.env` 改成你的用户名/密码，例如：

```text
DATABASE_URL=postgresql://你的用户:你的密码@localhost:5432/lab_system
```

### 方案 C：仅第 1–6 步、暂不做 EXPLAIN（不推荐长期用）

可用 SQLite 快速跑通 ORM，但 **第 9–10 步的 `EXPLAIN ANALYZE`、索引行为与 PostgreSQL 不一致**，后期仍要切回 PostgreSQL。第一阶段建议直接用方案 A。

### 数据怎么“长出来”（路线图）

```text
空库 lab_system
  -> alembic upgrade head          # 建表
  -> init_lab_items.py             # 6 条字典
  -> POST /patients ...             # 手工几条（开发调试）
  -> seed_data.py                   # 第 8 步：一次性灌大量假数据
```

合成数据约定（实现 seed 时遵守即可）：

- `patient_code`：`P00001` … 自增格式，非真实身份证
- `name`：随机中文名或 `Patient_12345`
- 检验结果：`result_value` 在合理数值区间随机（如 Hb 80–180）
- **不要**导入任何真实医院导出文件

---

## 本地开发

```powershell
# 1. 虚拟环境
python -m venv .venv
.venv\Scripts\activate

# 2. 依赖（requirements.txt 请保持纯 ASCII 注释，避免 Windows pip GBK 解码报错）
pip install -r requirements.txt

# 3. 数据库 + 环境变量
docker compose up -d
copy .env.example .env
# DATABASE_URL 默认即可，无需真实业务库

# 4. 建表（实现 Alembic 后）
# alembic upgrade head

# 5. 启动 API（实现 main.py 后）
# uvicorn app.main:app --reload
```

---

## 进度追踪

| 步骤 | 名称 | 状态 |
|------|------|------|
| 1 | 患者管理 | ✅ 已完成 |
| 2 | 就诊记录 | ✅ 已完成 |
| 3 | 检验申请单 | ✅ 已完成 |
| 4 | 检验项目字典 | ⬜ 未开始 |
| 5 | 检验结果 | ⬜ 未开始 |
| 6 | 批量导入 | ⬜ 未开始 |
| 7 | 复杂 JOIN 查询 | ⬜ 未开始 |
| 8 | 数据量模拟 | ⬜ 未开始 |
| 9 | 索引优化 | ⬜ 未开始 |
| 10 | 分页优化 | ⬜ 未开始 |

实现某步后，将对应行的 `⬜ 未开始` 改为 `✅ 已完成`，并在 PR / 笔记中附上 EXPLAIN 或 SQL 对比（第 7–10 步）。

---

## 后续阶段（占位，本期不做）

- 第二阶段：业务规则、状态机、审核流等
- 第三阶段：权限、多租户、报表等

当前仓库 **仅搭建目录与计划**；从 **第 1 步患者管理** 开始编码即可。
