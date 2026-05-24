# Lumos 数据商城 优化方案

> 分析对象：
> - `DataMarketBackend/`（FastAPI 后端）
> - `DataMarketFrontend/`（Nuxt 4 商城前端，`app/pages/index.vue` ~2560 行）
> - `D:/project/lumos_fastumi_manager_web/`（后台管理前端，`src/views/product/index.vue` ~3604 行）
>
> 编写日期：2026-05-22。下面所有 file:line 引用以读取时的快照为准。
>
> **部署相关**：见 [`DEPLOYMENT.md`](./DEPLOYMENT.md)。
> **历史改动逐轮记录**：见 `CLAUDE.md` 操作日志。

---

## 进度速览（2026-05-24 更新）

| 区块 | 状态 | 备注 |
|------|------|------|
| Phase 1 — 前端硬编码清理 | ✅ 已落地 | `TAG_NAME_TO_ID` / `cdn.ts` / `usePricing` / `useMarketEnums` / hCaptcha sitekey 入 runtimeConfig |
| Phase 2 — `status_count` 聚合接口 + manager_web 列表重构 | ✅ 已落地 | 单页请求 4-5 → 1-2 |
| Phase 2 — 后端 N+1 / bulk IN / inquiry filter 去重 / CDN_BASE_URL 集中 | ✅ 已落地 | 不动接口形态，纯重构 |
| Phase 2 — 浏览量 +1 cooldown | ✅ 已落地 | sessionStorage 30 分钟 |
| §5.1 hCaptcha 后端二次校验 | 🟡 **用户决定不做** | 保留 frontend-only 验证；接受现状，列为安全债 |
| §5.2 CORS 白名单 | 🟡 **用户决定不做** | 保留 `allow_origins=["*"]`；接受现状 |
| Phase 2 — 商城 `/api/tasks` 加分页 | 🔵 未做 | 触及首页大量逻辑，单独一轮 |
| Phase 3 — `Tag` 表加 `type/system_key` 列 + Alembic | 🔵 未做 | 需先备份 sqlite，高风险 |
| `syncSystemTags` 迁外置 scheduler | 🔵 未做 | 当前 daemon thread 单 worker 工作正常 |
| manager_web `shelfCategoryData` 替换为接口返回值 | 🔵 未做 | 需调模板循环结构 |

---

## TL;DR

**当前最痛的三件事**：

1. **硬编码失控** — 同一份 19 项 `tagName→tagId` 映射在 manager_web `product/index.vue` 出现两次（L1408、L1612），同一份"营销标签名"数组散落 7+ 处（前端 4 处、后端 1 处、首页 1 处、后台 1 处）。一份后台分类树（11 类 75 项）`shelfCategoryData` 完全和后端 `/api/admin/tasks/filter` 返回值平行硬编码。
2. **后台列表页接口风暴** — manager_web 每次切筛选/搜索/换 tab 会触发：1 次主列表（默认 size=500） + 3 次并发 count（status=1 / status=0 / 待上架池）+ 详情页打开时 1 次 `getTaskPage(kw=sku)` 库存查询。简单切个 tab 会触发 4 个请求；带筛选时 5 个起步。商城前端 `/api/tasks` 一次性返回全部已上架（无分页），随商品数线性恶化。
3. **结构 / 数据模型设计欠规范** — `Tag` 表混存属性标签 / 任务标签 / 营销标签三类语义；ID 17 / 19 是 magic number，业务逻辑在前后端都对它有特判；`Category` 用 `parent_id` 自关联但传到前端被压扁成 `"L1/L2"` 字符串再 split 回来。

下面按 **硬编码 → 接口/请求 → 数据模型 → 前端工程化 → 安全/可观测性 → 改造路线图** 展开。

---

## 一、硬编码清单与治理

### 1.1 manager_web 后台 — 最严重重灾区

| 位置 | 内容 | 问题 |
|------|------|------|
| `src/views/product/index.vue:1408-1428` | 19 项 `tagNameToIdMap`（双臂:1, 平动夹爪:2 ... 最多播放:19） | 出现在 `getTagIds()` |
| `src/views/product/index.vue:1612-1632` | 同一份 19 项映射 | **完全重复**在 `submitEdit()` |
| `src/views/product/index.vue:1676-1749` | `shelfCategoryData` — 11 类 75 项 L2 | 与后端 `/api/admin/tasks/filter` 返回的 `l1l2` 平行维护，后端改了前端必坏 |
| `src/views/product/index.vue:74-90` | `tagList` `gripperList` `marketingTagList` 三组筛选选项 | 写死，应来自 `/api/admin/tasks/filter` 的 `tags.acquisition_unit` / `tags.gripper_type` |
| `src/views/product/index.vue:1277,1411,1561,2168,2181,2196,2208` | `['热销推荐','为您推荐','最新上架','最多播放']` | 同一个数组**重复 7 次**（区分营销 vs 任务标签时用） |
| `src/views/product/index.vue:788,827-841,973,1236,1297,1472,2444,2679` | `https://delivery.lumosbot.tech/`、`https://data-market-qa.tos-cn-beijing.volces.com/` | 两个 CDN 域名散落在 8+ 处 |
| `src/views/product/index.vue:1335` | `validOperationTypes = ["two_hand","one_hand"]` | 应该来自后端 schema |
| `src/views/product/index.vue:1843-1856` | `device_type → tagId` 映射 + 中文注释 | 业务规则硬编码，未来加新设备类型必改前端 |

**改造方案**：

1. **建后端唯一标签字典接口** `/api/admin/tags`：返回完整 `[{id, name, type, sort}]`，`type` 区分 `attribute|task|marketing`（参见 §3.1 数据模型重构）。
2. **前端 store / pinia** `useTagDict()` 启动拉一次，全局复用，按 `type` 派生 `gripperList`、`marketingList` 等。
3. **`tagNameToIdMap` 删掉** — 走 `id ↔ name` 双向 Map 由 store 派生；提交直接走 id，不再 name→id 转换。
4. **`shelfCategoryData` 删掉**，复用 `/api/admin/tasks/filter` 返回的 `l1l2`。两份维护是这套系统最大风险源。
5. **CDN 域名集中** — `src/api/utils.ts` 已有 `baseUrlDataMarket`，再加一个 `getCdnUrl(path, kind='image'|'video')`，所有页面统一调用。

### 1.2 DataMarketFrontend 商城前端

| 位置 | 内容 | 问题 |
|------|------|------|
| `app/pages/index.vue:513-524` | `categoryWeightMap` — 10 个 L1 权重 | 决定首页分类树排序；新增分类必改前端代码 |
| `app/pages/index.vue:484-489` | `SORT_TAG_NAMES`（topConsole6→热销推荐） | 后端 tag 中文名硬编码，CLAUDE.md 操作日志已标记此为"过渡方案" |
| `app/pages/index.vue:599-607` 和 `components/data-market/TaskDetailModal.vue:406-411` | `BASE_PRICE_MATRIX` 价格矩阵 | **两份**（首页一份完整 general+custom，详情弹窗一份只 general+no），改价必同步两处 |
| `app/pages/index.vue:255-263 / 897-905 / 933-942` | `['工业','物流','医疗','教育','科研','农业','餐饮','家政']` | 重复 3 次：select option、validateIndustry、isFormValid |
| `app/pages/index.vue:355` | hCaptcha `sitekey="f510fd54-..."` | 应进 `runtimeConfig.public.hcaptchaSiteKey` |
| `app/pages/index.vue:1042-1061` | `platformStats` 假数据 — `baseVisitors + daysPassed*125 + hoursToday*5 + jitter` | 用公式编造访客数；建议要么真接埋点，要么删 |
| `app/pages/index.vue:304,876` | `> 20` TB、`> 2` TB 阈值；下游 `transfer_method === '百度云'` | 业务魔法值散落 |
| `app/pages/index.vue:673` | `demand_count: 100` 默认值 | "默认100先" 的注释写得很坦白 |
| `components/data-market/FilterSearchConsole.vue:114-125` | `categoryIconMap` — 10 个 L1 → 图标名 | 同 `categoryWeightMap`，新增分类必改前端 |
| `components/data-market/TaskDetailModal.vue:121-141` | 技术规格"FastUMI Pro、60 Hz、1280×1280..." | 全部产品共享一份硬编码规格，应放到任务/产品配置 |
| `components/data-market/TaskDetailModal.vue:384-391` | `getHandType` / `getGripperType` 字符串匹配 | 标签名字符串硬编码 |

**改造方案**：

1. **价格矩阵** → 抽到 `composables/usePricing.ts`，详情弹窗和首页都引用同一份。理想是从后端 `/api/pricing` 拉，便于运营改价不发版。
2. **行业枚举** → 同上抽 `composables/useEnums.ts`，或直接来自后端字典。
3. **`SORT_TAG_NAMES`** → 等 §3.1 数据模型加 `Tag.type='marketing'` 后，直接走 id 而不是中文名。
4. **`categoryWeightMap` / `categoryIconMap`** → 加到 `Category` 表的 `weight` `icon_key` 列，`/api/tasks/filter` 一并返回。
5. **hCaptcha sitekey** → `nuxt.config.ts` `runtimeConfig.public.hcaptchaSiteKey`，从 env 读。
6. **`platformStats`** 假数据 → 要么接入 51.la（已挂载在 `nuxt.config.ts:26`）的真实统计，要么删除展示该数字的组件。生产环境上展示编造数据有合规风险。

### 1.3 DataMarketBackend

| 位置 | 内容 | 问题 |
|------|------|------|
| `app/services/task_service.py:170-178, 232, 274, 374-377, 405-406` | tag id 17（最新上架）、19（最多播放）、16（热销推荐）、18（为您推荐） | Magic ID。`SYSTEM_TAG_IDS = {17, 19}` 在 `updateAdminTaskInfo` 里写死 |
| `app/services/task_service.py:197-199` | `acquisition_unit: ['单臂','双臂','头箍相机','背包']`、`gripper_type: ['平动夹爪','非平动夹爪']` | 标签名硬编码作为分组归属判定 |
| `app/services/task_service.py:386-388` | `marketing_tags = ['热销推荐','最新上架','为您推荐','最多播放']` | initMarketingTags 硬编码 |
| `app/services/task_service.py:8` 和 `app/schemas/inquiry.py:6` | `CDN_BASE_URL = "https://data-market-qa.tos-cn-beijing.volces.com/"` | 两份重复，且与前端不共享；上线切换 CDN 三处改 |
| `app/services/task_service.py:17` | `if task.desc and task.desc != '暂无详细描述'` | 用字符串字面量做哨兵值 |

**改造方案**：

1. `Tag` 表加 `type` 和 `system_key` 列：`system_key in ('hot_sale','latest','recommended','most_played')` 用 key 而非 id 引用，迁移脚本一次性把 id 16-19 写入 system_key。
2. 标签分组（采集单元 / 夹爪）也走 `Tag.group_key` 列，`/api/tasks/filter` 直接 `group by group_key` 出选项。
3. `CDN_BASE_URL` 抽到 `app/core/config.py`，用 pydantic-settings 读环境变量。

---

## 二、接口与请求层优化

### 2.1 后台 manager_web 列表页请求风暴

**当前流程**（切个 tab / 改个筛选触发的所有请求）：

```
loadPage() → getProductList(size=500)        # 主列表（全量）
loadTabCounts() → 并发 3 个：
  ├─ getProductList(status=1, size=1)        # online 数
  ├─ getProductList(status=0, size=1)        # offline 数
  └─ getTaskPage(...)                        # standby 数（外部业务系统）
打开商品详情 →
  └─ getTaskInfo(sku) → getTaskPage(kw=sku)  # 拉视频URL/库存
上下架后 → loadPage() + loadStandbyProducts() # 再来一遍
```

**问题**：
- `buildQueryParams()` 同时塞 `sku`、`name`、`kw` 三个参数（L319-332），但 `DataMarketBackend/app/routers/admin_tasks.py` 根本没注册 `kw`，是死参数；前端是按"另一个 API（getTaskPage）的规则"塞的 — 接口边界紊乱。
- 默认 `size = Math.min(Math.max(needed*3, pageSize*3, 100), 500)`（L298），第 1 页就拉 100 条，第 4 页拉 120 条上限 500；这相当于把分页搬到客户端，全凭"超额抓 3 倍"赌不翻多少页。
- `loadTabCounts` 用 3 个并行查询只为拿 `total`，是因为后端没有"按 status 分组计数"的能力。

**改造**：

1. **后端 `GET /api/admin/tasks` 增强**：返回 `{ total, items, status_count: {online, offline} }`，废掉 manager_web 端的并发 count 请求。一次请求覆盖列表 + 主 tab 计数。
2. **前端去掉客户端过度抓取**：`size` 严格等于 `pagination.pageSize`，分页/筛选完全由服务端处理。`applyClientFilter` 的客户端 status 过滤逻辑改成"切 tab → 重新带 `status` 参数请求"。
3. **删掉 `kw` 死参数**，后端如要支持模糊搜可加 `keyword` 参数（命中 sku OR name）；前端只发 `keyword`，不要再 `sku+name+kw` 三发。
4. **`getTaskInfo` 缓存上行**：把缓存提到 store / persist；当前缓存是 `taskCache = ref({})` 在组件 setup 顶层，离开页面就丢；缓存 key 同时含 sku + tab 切换不要清。

### 2.2 商城前端首页

**当前**：`useTasks()` → `/api/tasks` 一次性拉所有 `demand_count >= 100` 的上架商品。

**问题**：
- 后端 `task_service.getDataMarketTasks` 没分页（router 层 `[t for t in tasks if t["demand_count"] >= 100]`），随着商品数线性变慢，且每个 task 都触发 `task.categories` 和 `task.tags` 的 lazy load —— **N+1 查询**。
- 前端 `categories` 是 **client-side computed**（`pages/index.vue:527-564`），用每个任务的 `l1l2Ids` 字符串反推树形 + 排序；其实后端早有 `/api/tasks/filter`，但首页根本没调用。
- `server: false, lazy: true`（CLAUDE.md 已注明的坑）—— SSG 模式下首屏无任何商品卡，SEO 损失。

**改造**：

1. **后端 `/api/tasks` 加分页 + 排序参数**（与 admin 接口对齐），返回 `{total, items}`。
2. **首屏 SSR/SSG 数据预取**：把 `server: false` 改回 `true`，构建时拉一份 top-N（如前 24 条 + 4 个营销标签各前 N）写进静态 HTML；分页/筛选用增量加载。SSG 下"首屏空白"问题至少先把热销首屏渲染出来。
3. **后端列表查询用 `joinedload`** 一次性带出 `categories` 和 `tags`（已经在 admin 接口用了：`task_service.py:94`），`getDataMarketTasks` 同步加上。
4. **`/api/tasks/filter` 在首页用起来**：`categories` 列表 = filter 返回的 `l1l2`，而不是 client compute；权重/图标改用 §1.2 提到的 `Category.weight/icon_key` 列。
5. **`demand_count >= 100` 过滤迁到 SQL where**（`task_service.py:34`），减少传输和反序列化。

### 2.3 浏览量 +1 接口

**当前**：`TaskDetailModal.vue:313-322` 打开详情 → `fetchViews()` 拿值 → `setTimeout(() => incrementViews(), 500)` 立即 +1。

**问题**：
- 同一用户疯狂打开/关闭 → 无限累计。
- 后端 `incrementTaskViews`（`task_service.py:65-71`）每次 `commit + refresh`，写放大。

**改造**：
- 前端：基于 sessionStorage 做 cooldown（如同一 sku 30 分钟内只 +1 一次）。
- 后端：增量写 Redis / 内存计数，每分钟批量回写 SQLite。当前规模没用 Redis 可先维持，但加 cooldown 是低成本高收益。

### 2.4 询价单查询的代码重复

`app/services/inquiry_service.py:41-100` 把 7 个 filter 条件**写了两遍**（list query 一份 + count query 一份）。

**改造**：用一份 query 构造，然后 `count_query = query.with_entities(func.count(DataMarketInquiry.id))` 派生计数。减 40 行代码、降低维护成本。

### 2.5 后端 N 次查询模式

`task_service.updateAdminTaskInfo:236-260`、`createAdminTask:294-312`：对每个 tag_id / cat_id 单独 `db.query(...).first()`。

**改造**：
```python
tags = db.query(Tag).filter(Tag.id.in_(data.tag_ids)).all()
cats = db.query(Category).filter(Category.id.in_(category_ids)).all()
```
一次 SQL 替代 N 次。

### 2.6 标签筛选 SQL

`task_service.getAdminTaskList:117-138`：4 类 tag（`tags` / `acquisition_unit_tags` / `gripper_type_tags` / `marketing_tags`）走 4 个独立的 `IN` 子查询，要求 task **同时** 命中四类筛选 —— 语义上是各分类 OR，分类间 AND。但实现是 4 次子查询 4 次 IN exec。

**改造**：合并为按 group_key 分组的查询，例如对每个非空的 group 生成一个 `EXISTS` 子查询，可读性和性能都更好。详情见 §3.1 数据模型重构后会自然解决。

---

## 三、数据模型与后端架构

### 3.1 `Tag` 表语义分裂（最重要）

**当前**：所有标签放一张 `data_market_task_tag`，只有 `id + name`。业务上有三种语义：

| 语义 | 例子 | 当前依据 |
|------|------|---------|
| 属性 - 采集单元 | 单臂、双臂、头箍相机、背包 | 后端硬编码字符串列表 |
| 属性 - 夹爪 | 平动夹爪、非平动夹爪 | 后端硬编码字符串列表 |
| 业务标签 | 柔性物体操作、双臂协作搬运、... | 自由文本 |
| 系统营销 | 热销推荐(16)、最新上架(17)、为您推荐(18)、最多播放(19) | Magic id 写死 |

**改造**：
```sql
ALTER TABLE data_market_task_tag ADD COLUMN type VARCHAR(16);  -- 'attribute' | 'task' | 'marketing'
ALTER TABLE data_market_task_tag ADD COLUMN group_key VARCHAR(32);  -- 'acquisition_unit' | 'gripper_type' | null
ALTER TABLE data_market_task_tag ADD COLUMN system_key VARCHAR(32);  -- 'hot_sale' | 'latest' | 'recommended' | 'most_played' | null
ALTER TABLE data_market_task_tag ADD COLUMN sort INT DEFAULT 0;
```

一次性脚本回填：id 16-19 写 `type='marketing', system_key=<对应 key>`；"单臂/双臂/..."写 `type='attribute', group_key='acquisition_unit'`；其余 `type='task'`。

**收益**：
- 后端 `syncSystemTags` 不再用 `Tag.id == 17` 而是 `Tag.system_key == 'latest'`，迁移环境/重建数据库不再依赖 id 17。
- `/api/tasks/filter` 直接 `SELECT name, group_key FROM tag WHERE type='attribute'` 自然分组。
- 前端 `SORT_TAG_NAMES` 中文映射删掉，按 system_key 走。
- 前端 `marketingTagValues` 那 4 个名字硬编码删掉，from store。

### 3.2 Category 树形 vs 字符串拼接

**当前**：
- DB：`Category` 表用 `parent_id` 自关联。
- 后端给商城前端的 task：`l1l2Ids = ["L1名/L2名", ...]` 字符串（`task_service.py:42`）。
- 前端首页：`l1l2Ids` split 回 L1 / L2（`pages/index.vue:533`），再 reduce 成树。

往返一次序列化丢了 id，前端只能按 name 显示和筛选。

**改造**：`getDataMarketTasks` 直接返回 `categories: [{id, name, parent_id}]`，前端按 id 筛选；name 只用于展示。同时把 `/api/tasks/filter` 接到首页（参见 §2.2.4），首页和后台共用一棵树。

### 3.3 富文本字段格式

| 字段 | 当前 | 建议 |
|------|------|------|
| `DataMarketTask.desc` | `"步骤1→步骤2→步骤3"` 用 `→` 分隔 | 已有 `operate_steps`（JSON），废 `desc` 拆步，`desc` 改纯描述 |
| `DataMarketTask.operate_steps` | JSON string | 升 Postgres 后用 JSONB；维持 SQLite 期间封一层 `TypeDecorator` 替代手工 `json.loads` |
| `DataMarketInquiry.cart_items` | JSON string | 同上 |

### 3.4 数据库迁移工具

**当前**：`Base.metadata.create_all(bind=engine)` 启动时建表（`main.py:15`），ALTER 全靠手写脚本（已被删除的 `dbpy.py` 就是个例子）。

**改造**：引入 **Alembic**。三张表全量小，迁移成本低，但拒绝长期"create_all + 手动 ALTER" 的模式，否则 dev/qa/prod 表结构会漂移。

### 3.5 系统标签同步任务

**当前**：`main.py:34-59` 起一个 `daemon thread` 每 12h 跑 `syncSystemTags`，做法是 `tag_17.tasks.clear() + append`。

**问题**：
- Thread 跑在 uvicorn worker 内，多 worker 部署会**多次执行**；当前单 worker 运行没问题，扩容会踩。
- `clear()` 后 append 是全删全加，并发期间用户看到的"最新上架"会瞬时为空。
- 没有日志/可观测性，跑没跑、跑成功没成功只在内存。

**改造**：迁到独立的 worker（如 APScheduler + jobstores）或外置 cron 容器跑；改成"先计算 diff，仅 add/remove 差异"避免清空闪烁；落表记 `last_run_at, last_status` 以便排查。

### 3.6 响应格式与命名混乱

**问题**：后端返回字段一会儿 snake_case（`demand_count`、`created_at`），一会儿 camelCase（`demandCount`、`createdAt`），同一接口里两种风格混用（如 `task_service.formatDataMarketTasks` vs `getAdminTaskList`）。前端类型定义跟着扭曲：`CreateProductParams.tag_ids`（snake）+ `UpdateProductParams.tagIds`（camel）（`api/product.ts:163,187`）。

**改造**：统一一种风格（建议 snake_case 进出，前端用 pinia / type helper 转 camel 展示）；pydantic 用 `model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)` 一键全切。

---

## 四、前端工程化

### 4.1 巨型单文件

| 文件 | 行数 | 建议拆分 |
|------|------|----------|
| `DataMarketFrontend/app/pages/index.vue` | ~2560 | 拆成 `<MarketGrid>` `<CartDrawer>` `<CheckoutModal>` 三个组件；询价表单和价格计算各自 composable |
| `manager_web/src/views/product/index.vue` | ~3604 | 拆 `<FilterBar>` `<ProductTable>` `<StandbyTable>` `<EditDialog>` `<ShelfDialog>`；上传逻辑（图/视频）抽 `useUploadDirect` composable |

巨型组件的隐性成本：HMR 重编译慢、PR diff 难 review、状态/方法命名冲突、无单元测试可能。

### 4.2 重复的 CDN 域名解析

两个项目各有一套：
- `DataMarketFrontend/app/composables/useImageUrl.ts`（清晰，已经按"有/无子目录"区分）
- `manager_web/src/views/product/index.vue:827-842` 的 `getPreviewImageUrl` + `normalizeVideoUrl`（散在组件内）

**改造**：manager_web 抽出 `src/utils/cdn.ts` `getImageUrl(path)` / `getVideoUrl(path)` 与商城前端逻辑对齐。

### 4.3 上传流程封装

manager_web 的图片/视频上传是 3 步：prepare → PUT 预签名 → confirm（仅视频）。当前在组件里写了 ~160 行（L845-1023 + L1062-1224），错误处理也复制了一遍。

**改造**：抽 `useDirectUpload({ kind: 'image' | 'video', tenantId, directoryPrefix })`，返回 `{ uploading, progress, abort, upload(file) }`。`product/index.vue` 减少 ~300 行。

### 4.4 admin 后台功能落地或下线

CLAUDE.md 明确：DataMarketFrontend 的 `app/pages/admin/` 后端无 auth 接口，不可用。`composables/useAuth.ts` 也在那里。

**建议**：要么从仓库移除（避免上线后被人点到挂掉的登录页损坏体验），要么明确标 WIP 并加 robots noindex。当前状态属于"半残留代码"。

### 4.5 商城首页 SSG 数据策略

`useTasks` 在 `pages/index.vue:590` 用了 `server: false, lazy: true`。SSG 模式下首屏空白，对 SEO（数据市场是公开浏览站点）影响明显。

**改造**：构建时执行一次 `nuxt prerender`，把"热销推荐 + 最新上架"两条 tab 的前 12 条预渲染到 HTML；分页和其它筛选 hydration 后再请求。

---

## 五、安全与可观测性

### 5.1 hCaptcha 后端校验缺失

`/api/inquiries` POST 没有 hCaptcha token 校验（CLAUDE.md 已标）。前端校验是装饰，真正反爬要后端做：

```python
# 大致：
async def verify_hcaptcha(token: str):
    r = await httpx.post("https://hcaptcha.com/siteverify", data={
        "secret": settings.HCAPTCHA_SECRET, "response": token
    })
    return r.json().get("success", False)
```

`InquiryCreate` schema 加 `captcha_token: str` 字段；router 提交前先 verify。

### 5.2 CORS 全开

`main.py:21` `allow_origins=["*"]`。生产应改 `[FRONTEND_ORIGIN, MANAGER_WEB_ORIGIN]` 白名单。

### 5.3 询价表单防刷

`/api/inquiries` POST 没有速率限制；用户/IP 维度刷询价单零成本。建议：
- 加 `slowapi` 中间件，按 IP 限速（如 5 次/分钟）。
- 或重 hCaptcha 校验后才放行。
- 数据库加 `INDEX (contact, created_at)` 便于运营排查刷单。

### 5.4 日志

后端 `try/except` 大量 `errorResponse(f"...: {str(e)}")` 直接把异常吞掉。生产环境无结构化日志、无追踪 id。建议接入 `loguru` 或 `structlog`，配合一个 `request_id` middleware。

### 5.5 浏览量防刷

§2.3 已展开。

---

## 六、改造路线图（建议节奏）

按"改动小、收益大、不破坏现有调用方"的顺序排：

### Phase 1（1-2 天，纯前端清理）

- [ ] manager_web `product/index.vue`：抽 `tagNameToIdMap`、`marketingTagValues`、`shelfCategoryData` 至 `src/constants/dataMarket.ts` 或拉接口（先抽常量后接接口）。
- [ ] manager_web 抽 `src/utils/cdn.ts`。
- [ ] DataMarketFrontend：把 `BASE_PRICE_MATRIX`、`SORT_TAG_NAMES`、行业枚举抽到 `composables/`。
- [ ] hCaptcha sitekey 进 runtimeConfig。
- [ ] 把 19 项 magic-id map 集中到一处后，确认仅一处声明，删除重复定义。

风险：低。所有变更都是同义重构，TypeScript 编译保证完整性。

### Phase 2（2-3 天，后端 + 前后端协议）

- [ ] 后端：`/api/admin/tasks` 返回 `status_count`；删掉 manager_web 三发 count 请求。
- [ ] 后端：`/api/tasks` 加分页 + `?status_count`；`getDataMarketTasks` 用 `joinedload`、`demand_count >= 100` 进 SQL where。
- [ ] 后端：`updateAdminTaskInfo` / `createAdminTask` 用 `IN(...)` 一次查 tags/categories。
- [ ] 后端：`inquiry_service.getList` 用 `query.with_entities(func.count())` 合并 filter。
- [ ] 后端：CDN_BASE_URL 进 `app/core/config.py`。
- [ ] hCaptcha 后端校验。
- [ ] CORS 收紧白名单。
- [ ] manager_web 删 `kw` 死参数 + 客户端"超抓 3 倍"逻辑，默认 size = pageSize。

风险：中。需要分别在 dev → qa 验证。前后端一起改。

### Phase 3（3-5 天，数据模型重构）

- [ ] 引入 Alembic。
- [ ] `Tag` 表加 `type / group_key / system_key / sort`；写迁移脚本回填 id 16-19 和属性标签。
- [ ] `Category` 表加 `weight / icon_key`，迁移前端两份 map 到 DB。
- [ ] `task_service.syncSystemTags` 改走 `system_key` 不依赖 id。
- [ ] `/api/admin/tags` 接口返回完整字典；前端建 `useTagDict` store。
- [ ] 前端 `SORT_TAG_NAMES`、`marketingTagValues`、`tagNameToIdMap` 彻底删除。

风险：高。数据迁移是不可逆动作，必须先在 qa 跑一遍，备份生产 sqlite 文件。

### Phase 4（按需）

- [ ] `pages/index.vue` 拆分。
- [ ] `product/index.vue` 拆分 + 抽 `useDirectUpload`。
- [ ] 浏览量 cooldown + 批量回写。
- [ ] `syncSystemTags` 迁到外部 scheduler。
- [ ] 询价单 rate limit。
- [ ] 结构化日志 + `request_id`。
- [ ] SSG 首屏预渲染热销 / 最新上架。

---

## 七、不建议做的"看起来很美但成本高"的事

- **后端切 Postgres** — 当前数据规模 SQLite 完全够用；切换收益主要是 JSONB / 索引能力，但目前还没成为瓶颈。先把 Alembic、joinedload、schema 重构做完再评估。
- **微服务化** — 三个项目合计代码量不大，单体 FastAPI 反而清晰。
- **引入 Redux/Pinia 大重构** — manager_web 用 pinia 已够；DataMarketFrontend 状态简单（`useState` 足够），不要为了状态管理而引入新框架。
- **加 GraphQL** — REST + 1-2 个聚合接口已能解决"接口风暴"，不必引入新协议。

---

## 八、附：每个项目当前最该立刻动手的一件事

| 项目 | 最该动手的一件事 |
|------|-----------------|
| **DataMarketBackend** | `task_service.getDataMarketTasks` 加 `joinedload(DataMarketTask.categories, DataMarketTask.tags)` 并把 `demand_count >= 100` 下沉到 SQL where。一行代码、解决 N+1 + 减少传输。 |
| **DataMarketFrontend** | 把 `BASE_PRICE_MATRIX` 抽到 `composables/usePricing.ts`，详情弹窗和首页共用。当前两份矩阵不一致（首页有 custom，弹窗没有），是定时炸弹。 |
| **lumos_fastumi_manager_web** | 删除 `product/index.vue` 中两处 `tagNameToIdMap` 中一处，并把 `shelfCategoryData` 替换成 `getProductFilters()` 返回值。这一步同时解决"标签 id 写两遍可能漂移"和"分类树漂移"两个最高风险硬编码。 |
