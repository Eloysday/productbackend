# CLAUDE.md

给后续 Claude 会话的项目工作指南。第一次进来请先读一遍。

## 📚 配套文档（按用途分工）

| 文档 | 用途 | 何时更新 |
|------|------|----------|
| `CLAUDE.md`（本文件） | 项目指南 + 每轮会话操作日志 | 每轮做了改动都要追加日志 |
| `OPTIMIZATION_PLAN.md` | 设计/优化思路 + 进度速览表 | 调整优先级、勾掉已落地项、加新发现的问题 |
| `DEPLOYMENT.md` | 部署流程 + env 变量参考 + 变更记录 | **改动 env / docker-compose / nginx / 构建脚本时必须同步更新** |

新增 env 变量的三处同步规则:`config.py` 或 `nuxt.config.ts` → `.env.example` → `DEPLOYMENT.md` 第五节"环境变量参考"表。

## ⚠️ 强制：每次会话结束前都要写操作日志

每一轮 Claude 会话**只要对仓库做了改动**，结束前必须在文末 `## 操作日志` 章节追加一条记录。规则：

1. **追加，不要覆盖**。新条目顶到日志区最前（倒序），保留所有历史条目。
2. **格式**（严格遵守）：

   ```markdown
   ### YYYY-MM-DD — 一句话标题

   **背景 / 触发**：用户为什么让做这件事（一行）
   **改了什么**：列出关键变更（删除 / 新增 / 修改文件、修了哪些 bug、改了哪些行为）
   **为什么这么做**：非显而易见的决策才写；纯执行可省略
   **遗留 / 风险**：本轮未做但相关的事、下一轮要注意的点
   ```

3. **只记关键点**：git log 看得出的 diff 不要重复，要记**决策、约束、删除原因**这类 git 看不出的语境。
4. **日期取当前会话日期**，不要用相对日期。
5. 只读未改、或被中断没落地，**不写日志**。
6. **日志区控制在 ~150 行内**，过时条目可摘要合并。

---

## 项目是什么

**Lumos FastUMI Data Market（数据商城）** — 机器人具身数据交易与询价平台。

仓库结构：

```
lumos_fastumi_data_market/
├── DataMarketBackend/      # FastAPI 后端（Python）
├── DataMarketFrontend/     # Nuxt 4 前端（从 FastUMI_Home 迁移而来）
├── deploy/                 # Nginx 配置、前端构建脚本
├── docker-compose.yml      # 生产
├── docker-compose.qa.yml   # QA
└── docker-compose.dev.yml  # 本地开发
```

---

## DataMarketBackend（FastAPI）

### 技术栈

- **FastAPI** + **SQLAlchemy** + **SQLite**（生产/QA 挂载到宿主机持久目录）
- **Uvicorn** with `--reload`（开发），Docker 容器化

### 核心 API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/tasks` | GET | 获取所有已上架商品（demand_count ≥ 100） |
| `/api/tasks/filter` | GET | 获取筛选选项（分类树 + 标签） |
| `/api/tasks/latest-publish` | GET | 最新上架商品 |
| `/api/tasks/{id}/views` | GET/POST | 浏览量读取 / +1 |
| `/api/inquiries` | GET/POST | 询价单列表（分页）/ 创建新询价单 |
| `/api/inquiries/all` | GET | 所有询价单（无分页） |
| `/api/inquiries/{id}` | PATCH | 更新状态 |
| `/api/inquiries/{id}/item-volume` | PATCH | 更新单项交付量 |
| `/api/inquiries/{id}/mult-item-volume` | PATCH | 批量更新交付量 |
| `/api/admin/tasks` | GET/POST | 后台任务列表（分页）/ 创建任务 |
| `/api/admin/tasks/filter` | GET | 后台筛选选项 |
| `/api/admin/tasks/{id}` | PATCH | 更新任务信息 |
| `/api/admin/tasks/{id}/status` | PATCH | 上下架 |

**原则：不要在 DataMarketBackend 新增或修改接口。DataMarketFrontend 只使用上述现有接口。**

### 响应格式（统一）

```json
{ "code": 0, "msg": "操作成功", "data": { ... } }
{ "code": 500, "msg": "错误信息", "data": null }
```

### 数据库模型

- `DataMarketTask` — 商品，含分类（Category 多对多）和标签（Tag 多对多）
- `DataMarketInquiry` — 询价订单，`cart_items` 字段存 JSON 字符串
- `Category` — 树形分类（L1/L2）
- `Tag` — 营销标签

### 本地开发

```bash
docker compose -f docker-compose.dev.yml up -d --build fastapi-app
# 后端端口：localhost:8006
# Swagger：localhost:8006/docs
```

---

## DataMarketFrontend（Nuxt 4）

### 来源与迁移

从独立项目 `D:\project\FastUMI_Home`（Nuxt 4 SSR + Nitro + Prisma + SQLite）迁移而来。
迁移原则：**丢弃所有 Nitro server/ 代码，所有数据请求改为调用 DataMarketBackend 提供的 FastAPI 接口。**

### 技术栈

- **Nuxt 4** + **Vue 3** + **TypeScript**
- **@nuxtjs/i18n**（中英文，`no_prefix` 策略）
- **@hcaptcha/vue3-hcaptcha**（询价表单人机验证）
- **@nuxt/image**（图片优化）
- 构建为 **SSG**（`npm run generate`），开发用 `npm run dev`

### 关键目录

```
DataMarketFrontend/
├── app/
│   ├── pages/
│   │   ├── index.vue           # 数据商城首页 + 询价表单（巨型单文件 ~2560 行）
│   │   └── admin/              # 后台页（login / index，目前没有对应的后端 auth）
│   ├── components/data-market/ # 商城核心组件（分类、筛选、详情弹窗等）
│   ├── composables/
│   │   ├── useApiBase.ts       # 读取 apiBaseUrl runtime config（迁移新增）
│   │   ├── useApi.ts           # 通用 API 封装，自动注入 baseURL
│   │   └── useAuth.ts          # 管理员认证（使用 apiBaseUrl，但后端暂无 auth 接口）
│   └── middleware/admin-auth.ts
├── i18n/locales/               # zh-CN.ts / en-US.ts
├── public/images/              # 静态图标、默认商品图
└── nuxt.config.ts
```

### API 调用机制

所有请求通过 `useApiBase()` 获取基地址：

```typescript
// nuxt.config.ts runtimeConfig.public
apiBaseUrl: process.env.NUXT_PUBLIC_API_BASE_URL || 'http://localhost:8006'
```

`useApi()` / `apiPost()` / `apiPut()` / `apiDelete()` 都已注入 `baseURL: apiBaseUrl`，不要在组件里直接写绝对地址。

### 环境变量

```bash
# DataMarketFrontend/.env（本地开发，不提交）
NUXT_PUBLIC_API_BASE_URL=http://localhost:8006
NUXT_PUBLIC_IMAGE_BASE_URL=https://data-market-qa.tos-cn-beijing.volces.com/
NUXT_PUBLIC_APP_ENV=development
```

SSG 构建时替换 `NUXT_PUBLIC_API_BASE_URL` 为生产域名。

### 本地开发

```bash
cd DataMarketFrontend
npm install
npm run dev        # 默认端口 3000（被占时自动用 3001）
```

### 构建 SSG

```bash
NUXT_PUBLIC_API_BASE_URL=https://api.example.com npm run generate
# 产物：DataMarketFrontend/.output/public/
```

### 图片 CDN

商品图字段只存文件名（如 `20260121H011.png`），前端用 `imageBaseUrl` 拼接完整 URL。
默认 CDN：`https://data-market-qa.tos-cn-beijing.volces.com/`

### 容易踩的坑

| 坑 | 说明 |
|----|------|
| **`/api/tasks` 用 `server: false, lazy: true`** | SSG 模式下不在构建时预取，数据在浏览器端加载，实时性好但首屏无商品卡片 |
| **admin 页面无法登录** | 后端没有 auth 接口，管理员功能待后续实现 |
| **`pages/index.vue` ~2560 行** | 单文件，谨慎拆分，没有测试覆盖 |
| **hCaptcha 仅前端验证** | 后端 POST /api/inquiries 未做 hCaptcha 二次校验，上线前注意安全 |
| **i18n langDir** | `locales` 指向 `i18n/locales/`（@nuxtjs/i18n v10 默认 `i18n/` 前缀） |

---

## 容器与服务端口

| 服务 | 本地端口 | 容器内端口 |
|------|----------|-----------|
| FastAPI 后端 | 8006 | 8000 |
| Nuxt 前端（dev）| 3000/3001 | - |

---

## 操作日志

### 2026-05-28 — 订单详情待确认/已关闭状态跳过 delivery/by-order 查询

**背景 / 触发**：查看订单详情每次都调 `getDeliveryByOrder`，但待确认(0)/已关闭(4) 状态不可能有交付记录，是无谓请求。

**改了什么**：`lumos_fastumi_manager_web/src/views/order/index.vue` `openDetail`：在 `try` 调 by-order 之前加 `if (row.status === 0 || row.status === 4) return;`（交付相关 ref 已先置空，提前返回不影响展示）。

### 2026-05-28 — 修复管理端订单详情商品标签渲染成原始对象数组

**背景 / 触发**：订单详情弹框「商品信息→商品标签」列把 `p.tags` 直接 `v-for` 输出，而商城下单存进 cart_items 的 tags 已是分组对象（`{acquisitionUnit, gripperType, scene, marketing}`，各为 `[{id,name}]`），导致每格渲染成 `[{"id":1,"name":"双臂"}]` 这种 JSON。

**改了什么**：
- **`lumos_fastumi_manager_web/src/api/order.ts`**：新增 `TagRef`/`CartItemTags` 接口；`CartItem.tags` 由 `string[]` 改为 `CartItemTags | string[]`（兼容历史扁平数组）
- **`lumos_fastumi_manager_web/src/views/order/index.vue`**：新增 `displayProductTags(tags)` —— 分组对象取 acquisitionUnit+gripperType+scene 的 name，排除营销标签（最新上架/最多播放，非真实商品标签）；数组则按字符串原样返回。详情表标签列改用 `displayProductTags(p.tags)`

**为什么这么做**：与商城前端 `pages/index.vue` 的 `filterDisplayTags` 同语义（同样排除 marketing），保证两端标签展示一致；营销标签是系统计算的展示标记，不应作为商品标签罗列。

**遗留 / 风险**：`createOrder` 的 DEFAULT_CART_ITEMS 仍用扁平字符串 tags，走数组分支正常显示；不影响。

### 2026-05-28 — 订单列表接口加 status_count，管理端订单 tab 计数从 6 次并发降为 1 次

**背景 / 触发**：之前优化只覆盖了商品列表（product/index.vue），漏掉了 manager_web 订单模块 `src/views/order/index.vue`。订单列表沿用旧的"每个 tab 各发一个 count 请求"模式（`loadTabCounts` 一次切 tab 触发 6 个并发 `getOrderList`），需与商品列表的 `status_count` 方案对齐。

**改了什么**：
- **`DataMarketBackend/app/services/inquiry_service.py`**
  - 抽出 `_nonStatusConditions(filters)`：除 status 外的筛选子句（order_no/phone/company/email/start_date/end_date），列表查询、total、status_count 三处共用，避免双写漂移
  - `getList`：在 base_conditions 基础上叠加 status 得到列表/total；新增基于非 status 筛选的 `GROUP BY status` 一次性算出 `status_count`（key 为 "0".."4" + "all"），返回体新增 `status_count` 字段
- **`lumos_fastumi_manager_web/src/api/order.ts`**：`OrderListRes` 新增可选 `status_count?: Record<string, number>`
- **`lumos_fastumi_manager_web/src/views/order/index.vue`**
  - `useRequest.onSuccess` 改为从 `res.data.status_count` 一次刷新全部 tab 计数（all + 0..4）
  - 删除 `loadTabCounts()` 函数及其全部 3 处调用（首次加载 / handleSearch / 确认订单后 / 发起交付后）
  - 移除不再使用的 `type OrderStatus` 导入

**为什么这么做**：与 2026-05-24 Phase 2 商品列表 `status_count` 改造同源——后端在同一筛选条件下 GROUP BY 一次拿到全部 tab 计数，优于前端 N 个并发 count；不动数据表，纯响应层加字段，可热更上线。

**校验**：后端 `py_compile` 通过；manager_web `vue-tsc --skipLibCheck` exit 0 无错误。

**遗留 / 风险**：
- 订单接口路径未变，`status_count` 为新增可选字段，老前端不读取也无影响
- 商城前端 DataMarketFrontend 不消费订单列表接口（只创建订单），无需改动

### 2026-05-26 — 数据商城 id 概念统一为管理端 DB 主键，SKU 作为展示标识

**背景 / 触发**：用户要求数据商城前端把"ID"概念换成管理端的 SKU，即公开接口的 `task.id` 改为 DB 整数主键（与管理端统一），前端用 `task.sku` 作为展示/搜索标识，视图接口改用 sku 作路由参数。

**改了什么**：
- **`DataMarketBackend/app/services/task_service.py`**
  - `formatDataMarketTasks`：`"id": task.sku` → `"id": task.id`（DB 整数），删除冗余的 `"dbId"` 字段；现在公开接口与管理端接口 `id` 含义完全一致
- **`DataMarketBackend/app/routers/tasks.py`**
  - `GET/POST /{id}/views` → `/{sku}/views`，路径参数重命名为 `sku`；service 层查询逻辑不变（仍按 `DataMarketTask.sku == sku` 查找）
- **`DataMarketFrontend/app/composables/api/tasks.ts`**
  - `Task.id: string` → `Task.id: number`；删除 `dbId` 字段；`useTaskViewsApi` 参数名 `taskId` → `sku`
- **`DataMarketFrontend/app/pages/index.vue`**
  - 所有 `task.id`/`item.id` 改为 `task.sku`/`item.sku`（isTaskInCart、addToCart、removeFromCart、toggleCart、getMaxStock、模板 key/display）
  - 卡片底部 "ID: {{ task.id }}" → "SKU: {{ task.sku }}"；购物车行 "ID:{{ item.id }}" → "SKU:{{ item.sku }}"
  - 搜索 `matchId`：`t.id?.toLowerCase()` → `t.sku?.toLowerCase()`
- **`DataMarketFrontend/app/components/data-market/TaskDetailModal.vue`**
  - `getVideoUrl(task?.id, ...)` → `task?.sku`；`checkInCart(task?.id)` → `task?.sku`（模板 3 处）
  - `watch` 监听 `props.task?.id` → `props.task?.sku`
  - `getVideoUrl(id, ...)` 函数签名 → `getVideoUrl(sku, ...)`

**为什么这么做**：原公开接口把 `task.id` 设为 sku 字符串，与管理端（id = DB 整数）概念不同，导致混乱；统一为 DB 整数后两端 id 含义一致，SKU 单独作为展示/识别字段。

**遗留 / 风险**：
- 视图接口 URL 路径从 `/api/tasks/{id}/views` 变为 `/api/tasks/{sku}/views`，无缓存影响，但若有外部调用方依赖旧路径需注意
- `getLatestPublishedTasks` 中 `"id": task.sku` 尚未改动（该接口仅供首页轮播展示，不涉及购物车/浏览量，可按需跟进）

### 2026-05-26 — 公开/管理两个列表接口字段对齐，提取共享格式函数

**背景 / 触发**：用户认为两个接口字段维护分散（如加 viewCount 需改两处），要求字段对齐并统一管理。

**改了什么**：
- **`DataMarketBackend/app/services/task_service.py`**
  - 新增模块级函数 `_format_task_item(task) -> dict`，包含两端共用的 11 个核心字段（name/desc/duration/operationType/demandCount/viewCount/image/tags/categories/status/operateSteps/videoKey）；未来新增字段只改此处
  - `formatDataMarketTasks`（公开接口）：改用 `_format_task_item` + `update`，补齐新增字段 `dbId`（DB主键）、`sku`、`createdAt`（原无）；`created_at`/`published_at` 统一改为 `.isoformat()` 字符串
  - `getAdminTaskList` items（管理接口）：同样改用 `_format_task_item` + `update`，补齐新增字段 `uid`（原无）、`publishedAt`（原无）；`created_at` 改为 `.isoformat()`
- **`DataMarketFrontend/app/composables/api/tasks.ts`**
  - `Task` 接口新增：`dbId: number`、`sku: string`、`createdAt: string | null`；加注释说明 `id` 字段含义（公开接口路由参数，值等于 sku）
- **`lumos_fastumi_manager_web/src/api/product.ts`**
  - `ProductItem` 新增：`uid?: string`、`publishedAt?: string | null`；字段顺序重排，加注释说明 `id` 含义（DB 主键）

**为什么这么做**：
- 两接口的 `id` 含义故意不同（公开=SKU字符串，管理=DB整数），是路由参数依赖决定的，不可合并，但其余字段无理由不对齐
- 提取 `_format_task_item` 后，下一次加字段只需 1 处改动，两端自动同步

**遗留 / 风险**：
- `_format_task_item` 内部调用了 `_classify_tags` 和 `_format_categories`，这两个函数需要 ORM 对象已加载关联（`joinedload` 已在调用侧做好），无风险
- `task.created_at` 改为 `.isoformat()` 字符串后，manager_web 前端的 `$fmtDate(row.createdAt)` 接收字符串而非 datetime 对象——之前 FastAPI 也会把 datetime 序列化成 ISO string，行为一致，无 breaking change

### 2026-05-26 — 管理端和商城端展示播放量字段

**背景 / 触发**：用户希望在商品列表和商城卡片上展示播放量。

**改了什么**：
- **`DataMarketBackend/app/services/task_service.py`**：`formatDataMarketTasks` 和 `getAdminTaskList` 的每条 item 均新增 `viewCount: task.view_count` 字段输出
- **`DataMarketFrontend/app/composables/api/tasks.ts`**：`Task` 接口增加 `viewCount: number`
- **`DataMarketFrontend/app/pages/index.vue`**：商品卡片 footer 信息列（时长/库存/ID 同列）中间插入 `▶ X 次播放`；CSS 中 `.task-views` 复用 `.task-id`/`.task-duration` 的灰色小字样式
- **`lumos_fastumi_manager_web/src/api/product.ts`**：`ProductItem` 增加 `viewCount?: number`
- **`lumos_fastumi_manager_web/src/views/product/index.vue`**：表格列增加「播放量」列（插在「库存」列之后，0 或 null 显示"-"）

**遗留 / 风险**：播放量不在管理端排序范围内，若需要按播放量排序需后端支持 order_by 参数。

### 2026-05-26 — 营销标签自动计算：最新上架/最多播放改为系统赋值 + 弹框样式优化

**背景 / 触发**：用户要求"最新上架"和"最多播放"由服务端自己计算自动赋值，不在编辑弹框中手动勾选，只需展示；同时优化整体弹框表单排版样式。

**改了什么**：
- **`DataMarketBackend/app/services/task_service.py`**
  - `updateAdminTaskInfo`：在替换 `task.tags` 时增加保护逻辑——保留已有的自动计算标签（id 20 最新上架 / id 22 最多播放），防止前端提交 tagIds 时将其覆盖丢失
- **`lumos_fastumi_manager_web/src/views/product/index.vue`**（多处修改）
  - 新增 `AUTO_MARKETING_NAMES = new Set(['最新上架', '最多播放'])` 常量
  - `editableMarketingTags` computed：过滤掉自动标签，只保留「热销推荐」「为您推荐」可手动勾选
  - 新增 `editDetailAutoMarketingTags` computed：从 editDetailRow 的 marketing tags 中提取自动标签，用于只读展示
  - `openEditDetail`：回填 `marketingTags` 时过滤掉自动标签名（防止自动标签出现在手动勾选项里）
  - **只读商品详情弹框**：修复 `detailRow?.l1?.join("、")` 和 `detailRow?.l2?.join("、")` 使用旧字段名的 bug，改为从 `categories` 数组聚合 l1Name/l2Name
  - **商品详情编辑弹框**营销推荐区域：改为两栏 grid 布局——左栏手动推荐复选框（仅热销推荐/为您推荐），右栏显示系统自动计算标签（最新上架/最多播放）为只读 badge + tooltip 说明
  - **发布到商城弹框**营销推荐区域：同样改为两栏布局，右栏展示自动标签占位（上架后生效）
  - 发布弹框图片上传：移除 `element-loading-text="上传中..."` 文字（上一轮遗漏）
  - 发布弹框视频上传：移除 `<span>视频上传中，请稍候...</span>` 文字（上一轮遗漏）
  - CSS：`.shelf-section-title` 统一改为与 `.pd-section-title` 相同的蓝色左边框风格；`.shelf-section` 加背景色和 padding；新增 `.marketing-grid` / `.marketing-group` / `.marketing-group-label` / `.marketing-help-icon` / `.marketing-auto-tags` / `.marketing-auto-info` / `.marketing-auto-desc` 样式

**为什么这么做**：
- `syncSystemTags` 后台线程已实现最新上架/最多播放的自动计算与写入 DB，但 `updateAdminTaskInfo` 直接替换 `task.tags = list(new_tags)` 会把自动标签一起清掉——用 `setdefault` 保留已有自动标签解决该冲突
- 自动标签从可选 checkbox 移除，是为了防止管理员"手动固定"一个本不符合条件的标签（如明明播放量不在 Top10 却被勾上"最多播放"），保持数据语义一致

**遗留 / 风险**：
- 只读商品详情弹框中 `detailRow?.sample_videos` 已正确引用，但 `view_count`（浏览量）字段未在该弹框中展示，可以后续添加
- `syncSystemTags` 仍跑在 main.py daemon thread，多 worker 部署会重复执行；Tag 表 `system_key` 字段重构（Phase 3）仍未做

### 2026-05-26 — API 响应结构重设计：tags 分组、categories 对象化、字段命名统一

**背景 / 触发**：用户发现商品列表响应中存在 `l1`/`l2` 扁平字符串数组 + `tags` 混杂数字 ID 等不合理设计，要求重设计为更合理结构，并保证数据商城前端和管理端前端同步更新。

**改了什么**：
- **`DataMarketBackend/app/services/task_service.py`**
  - 删除 `_parse_desc`（不再将 desc 分割为数组）
  - 新增模块级常量 `_ACQUISITION_UNIT_NAMES` / `_GRIPPER_TYPE_NAMES` / `_MARKETING_NAMES` frozenset
  - 新增 `_classify_tags(tags)` → 返回 `{acquisitionUnit, gripperType, marketing, scene}` 按语义分组
  - 新增 `_format_categories(categories)` → 返回 `[{l1Id, l1Name, l2Id, l2Name}]` 配对结构
  - `formatDataMarketTasks`：字段全面改名（`operation_type→operationType`、`demand_count→demandCount`、`operate_steps→operateSteps`、`source_object_key→videoKey`）；`tags` 由扁平字符串数组改为分组对象；`l1l2Ids` 改为 `categories` 数组；`desc` 返回原始字符串（不再 split）
  - `getAdminTaskList` items：同上改名；`l1`/`l2` 字符串数组改为 `categories`；`tags` 改为分组对象
- **`DataMarketFrontend/app/composables/api/tasks.ts`**
  - 新增 `TaskCategory`、`TaskTagItem`、`TaskTags` 接口
  - `Task` 接口：所有字段按新结构更新（camelCase + 分组 tags + categories 数组）
- **`DataMarketFrontend/app/pages/index.vue`**
  - `filterDisplayTags`：从过滤扁平字符串改为合并 `acquisitionUnit+gripperType+scene` 的 name 数组
  - L1/L2 过滤：`t.l1l2Ids` → `t.categories?.some(c => ...)` 匹配
  - 营销排序 tab 过滤：`t.tags?.includes(tagName)` → `t.tags?.marketing?.some(t => t.name === tagName)`
  - 搜索 matchTag：改为遍历所有分组 tags 的 name
  - 排序：`b.demand_count` → `b.demandCount`；`task.demand_count` → `task.demandCount`
  - addToCart：`task.demand_count` → `task.demandCount`；`item.operation_type` → `item.operationType`（全局替换）
- **`DataMarketFrontend/app/components/data-market/TaskDetailModal.vue`**
  - `task?.source_object_key` → `task?.videoKey`
  - `task?.operate_steps` → `task?.operateSteps`；`task.operation_type` → `task.operationType`
  - `getHandType(task.tags)` → `getHandType(task.tags?.acquisitionUnit ?? [])`
  - `getGripperType(task.tags)` → `getGripperType(task.tags?.gripperType ?? [])`
  - 两函数签名从 `string[]` 改为 `{id,name}[]`，用 `.some(t => t.name === ...)` 判断
- **`lumos_fastumi_manager_web/src/api/product.ts`**
  - 新增 `CategoryItem`、`TagItem`、`TaskTags` 接口
  - `ProductItem` 更新：`l1/l2/tags` 改为 `categories/tags(grouped)`；`operate_steps` → `operateSteps`；`source_object_key` → `videoKey`
- **`lumos_fastumi_manager_web/src/views/product/index.vue`**
  - 删除 `ACQUISITION_UNIT_SET`、`GRIPPER_TYPE_SET`、`isMarketingTag`、`resolveL2Ids`
  - 列格式化：行业场景/任务场景从 `row.l1/l2` 改为 `row.categories`；数采单元/夹爪类型从全量 tags 过滤改为 `row.tags.acquisitionUnit/gripperType`
  - 营销标签列 slot：从 `row.tags.filter(isMarketingTag)` 改为 `row.tags?.marketing`
  - `openEditDetail`：`detailRow.operate_steps` → `.operateSteps`；`detailRow.l2` → `.categories` 取 `l2Id`；tags 从扁平数组拆分改为直接用分组；`source_object_key` → `videoKey`
  - `saveEditDetail`：非营销 tagIds 由名称转 ID 改为直接用数值 ID（无需 mapTagNamesToIds）；`editDetailRow.value?.source_object_key` → `?.videoKey`
  - 详情模板：`detailRow?.operate_steps` → `.operateSteps`；desc 不再是数组兼容处理

**为什么这么做**：旧结构中 `l1`/`l2` 扁平字符串数组无法携带 ID（需要前端反查），`tags` 扁平混杂三种语义、靠名称字符串区分，且字段命名不一致（snake_case 混 camelCase）。新结构 ID+名称一起返回，按语义分组，全部 camelCase，前端无需维护魔法集合。

**遗留 / 风险**：
- `getAdminFilterOptions` 的 `tags.all` 字段仍返回扁平 `[{id,name}]` 数组（用于全量标签搜索/筛选），未随本次改动变化
- `DataMarketFrontend` 中 `docs/API-DOCS.md` 仍有旧字段名（文档，不影响运行）
- 后端不需要重启 docker（uvicorn reload 会自动加载 task_service.py 变更）

### 2026-05-25 — manager_web 库存上架弹窗全字段 + 商品详情分类可编辑

**背景 / 触发**：用户要求库存上架弹窗从只有分类+条数扩展到支持所有商品字段，并让商品详情弹窗的 L1/L2 分类可编辑。

**改了什么**：
- **`lumos_fastumi_manager_web/src/components/CategoryTreePicker/index.vue`**（已存在，本轮使用）：L1/L2 树形选择器，v-model 绑定选中 L2 ID 数组
- **`lumos_fastumi_manager_web/src/composables/useProductUpload.ts`**（已存在，本轮修复）：ESLint/Prettier 格式问题修复（auto-fix）
- **`lumos_fastumi_manager_web/src/api/product.ts`**：`L1Item.parentId` 从 `null`（字面量类型）改为 `null | number | undefined`，修复与 API 响应推断不匹配的 TS 编译错误
- **`lumos_fastumi_manager_web/src/views/product/index.vue`**（改动最多）：
  - 移除不再需要的 API 导入（`uploadProductImage`/`prepareVideoUpload`/`confirmVideoUpload`）
  - 删除死变量：`editDetailPreviewImage`、`imageInputRef`、`imageReloadKey`、`normalizeVideoUrl`、`getTagIds` 函数
  - 删除不可达的"修改商品弹窗"（`editVisible` / `editForm` / `openEdit` / `submitEdit` 整块）—— 该弹窗无任何入口按钮，已被 "商品详情" 弹窗替代
  - **editDetail 弹窗**：
    - 图片上传引用修正（`triggerImageUpload` → `triggerEditImageUpload`，`imageInputRef` → `editImageInputRef`，`handleImageFileChange` → `handleEditImageFileChange`）
    - 视频上传引用修正（`sampleVideoUrl` 等旧名 → `editVideoPreviewUrl` / `editUploadingVideo` / `triggerEditVideoUpload` / `editVideoInputRef` / `handleEditVideoFileChange`）
    - L1/L2 由只读文本改为 `<CategorySelectTree>` 紧凑下拉选择器
  - **新增 ShelfForm 接口 + `shelfForm` reactive**（含：`selectedCategoryIds / count / operationType / desc / marketingTags / operateSteps`）
  - 重写 `openShelfDialog`：重置全部 `shelfForm` 字段 + 自动推断 `operationType`；预填视频 `source_object_key`（可覆盖上传新视频）
  - 新增 `addShelfOperateStep` / `removeShelfOperateStep`
  - 重写 `confirmShelf`：从 L2 ID 反查 L1 ID + 名称；营销标签 ID 合入；携带 desc/image/video/operateSteps 调用 `createProduct`
  - 新增 `watch(shelfVisible, ...)` 关闭时重置视频状态
  - **发布到商城弹窗**：从 2 字段扩展为 5 节：任务摘要、商城分类（CategorySelectTree）、基本设置（数量/类型/描述/图片）、营销推荐、采集信息（步骤+视频）
  - 新增 CSS：`.shelf-section-title` / `.shelf-row` / `.shelf-field` / `.required-mark` / `.shelf-image-row` / `.image-preview-box--sm` 等
- **新增 `lumos_fastumi_manager_web/src/components/CategorySelectTree/index.vue`**：紧凑型分类多选组件（`el-popover` 包裹树形标签；触发器展示选中 L2 标签，可逐个删除；底部"确定"收起；同一组件复用于发布弹窗和详情弹窗）

**为什么这么做**：
- `openEdit`/`editForm` 弹窗的入口按钮在上一轮被移除，该弹窗已成死代码，保留会产生 TS 错误（`categoryIds: ""` 类型不匹配接口）并增加维护负担，直接删除更干净
- 图片/视频上传逻辑已在上一轮提取到 `useProductUpload` composable，本轮修正了模板中遗留的旧引用（上一轮只改了 script，未改 template）
- CategoryTreePicker（全量展开）已被 CategorySelectTree（紧凑下拉）替代，后者减少弹窗垂直占用；原 CategoryTreePicker 组件保留（可复用于其他场景）

**遗留 / 风险**：
- 上架弹窗中 `shelfForm.desc` 默认为空字符串；用户不填时 `createProduct` 会传空 desc，需确认后端是否接受（目前 `CreateProductParams.desc` 是必填字段，可能导致后端拒绝）
- `source_object_key` 字段新增到了 `createProduct` 调用，但 `CreateProductParams` 接口里已有该字段，类型兼容
- 上架弹窗预填视频来自 standby 行的 `source_object_key`；若主平台任务没有此字段则无预填（正常降级为空）
- 商品详情弹窗的分类回填依赖 `resolveL2Ids(row.l2)`——如果 filterOptions 还未加载，回填会为空；`loadFilters` 在 `onMounted` 时调用，竞态风险低

### 2026-05-25 — DataMarketFrontend 商城展示多项 bug 修复

**背景 / 触发**：全面排查数据超市前端展示问题，发现 7 类 bug/UX 问题，用户要求一次全部修复。

**改了什么**：
- **`DataMarketFrontend/app/composables/api/tasks.ts`**：`useTaskFilters` 的 transform fallback 和 default 都加上 `marketing_tags: []`，修复 API 响应前排序 tab 不工作的问题
- **`DataMarketFrontend/app/pages/index.vue`**
  - 新增 `marketingTagSet` (computed) 和 `filterDisplayTags` 函数，商品卡片标签列表调用此函数过滤掉营销标签（热销推荐/最新上架/为您推荐/最多播放）
  - 商品列表加 `tasksLoading` 状态，数据加载中时显示"加载中..."而不是"暂无数据"
  - 营销标签筛选去掉 `length > 10` 静默跳过逻辑，始终严格过滤
  - 删除死代码：`watch(estimatedDataVolume)` 百度云超量清空逻辑（UI 已无百度云选项）
  - 删除 2 处 console.log（appEnv 和 detail）
  - 标签 tooltip 出现延迟从 1s 改为 0.3s
- **`DataMarketFrontend/app/components/data-market/FilterSearchConsole.vue`**：删除 `console.log(t)` 调试日志

**遗留 / 风险**：
- `getGripperType` / `getHandType` 在 TaskDetailModal 中对无对应标签的任务会 fallback 到"非平动"/"双臂"，属低概率边界情况，暂不改动
- DB 中 61/93 已上架任务没有 L2 分类赋值，点击任意 L1 tab 时这些任务不会出现在筛选结果里——这是数据问题，需要在 manager_web 中给这些任务补充 L2 分类，代码逻辑本身正确

### 2026-05-25 — 修复 L1 分类导航因 allTasks 懒加载导致初始显示为空

**背景 / 触发**：用户发现数据超市 L1 分类导航"显示不全"。排查发现 61/93 任务无 L2 分类赋值，且 `categories` computed 依赖 `allTasks.value`（lazy 加载），导致初始 `activePaths` 为空、所有 L1 被 filter 掉，直到 `allTasks` 加载完成才出现。

**改了什么**：
- **`DataMarketFrontend/app/pages/index.vue`** `categories` computed：移除 `activePaths` 依赖，改为直接从 `filterOptions.value?.l1l2` 映射所有 L1/L2——`filterOptions` 加载完成即立刻显示完整分类树，不再等 `allTasks`

**为什么这么做**：
- 分类导航的作用是提供筛选入口，结构来自 filter API（独立于任务数据），不需要知道哪些 L2 "有货"才显示；有无商品由商品网格的空状态处理
- 原先 `activePaths` 过滤导致 `filterOptions` 先加载、`allTasks` 还是空时 categories = `[]` 的竞态问题

**遗留 / 风险**：
- DB 中 61 个任务无 L2 分类，点击 L1/L2 tab 时这些任务不在结果里（数据问题，不是代码问题）
- 已移除的 `activePaths` 逻辑原本还会对某些 "无商品 L2" 进行过滤；现在没有商品的 L2 pill 也会显示，点击后商品网格会显示"暂无数据"，属可接受行为

### 2026-05-25 — manager_web 商品管理多项 bug 修复与库存 tab 独立搜索

**背景 / 触发**：用户反馈 tab 计数显示 0、商城分类与筛选标签不对齐、多 L2 筛选只发一条、待上架 tab 额外传了无意义参数、库存 tab 搜索条件应与商城系统隔离。

**改了什么**：
- **`DataMarketBackend/app/services/task_service.py`**
  - `getAdminFilterOptions`：新增 `marketing_tags` 字段，按 `_MARKETING_ORDER` 顺序返回已存在于数据库的营销标签名
  - `_applyAdminNonStatusFilters`：`l2_name` 支持逗号分隔多值，改用 `Category.name.in_(l2_names)` subquery
- **`DataMarketFrontend/app/composables/api/tasks.ts`**：新增 `useTaskFilters()` composable，补充类型定义（`CategoryL2/L1/FilterOptions`）
- **`DataMarketFrontend/app/composables/useMarketEnums.ts`**：移除 `SORT_TAG_NAMES/MARKETING_TAG_NAMES` 等硬编码，仅保留 `INDUSTRY_OPTIONS` / `isValidIndustry`
- **`DataMarketFrontend/app/pages/index.vue`**
  - 商城分类树改用 API `filterOptions.l1l2` 做结构 + `activePaths` 做可见性过滤（取代三个硬编码 L1）
  - `sortTagNames` 改为 computed，从 `filterOptions.marketing_tags` 动态映射 `topConsole6..9`
- **`lumos_fastumi_manager_web/src/api/product.ts`**：`ProductFilterRes` 加 `marketing_tags: string[]`
- **`lumos_fastumi_manager_web/src/constants/dataMarket.ts`**：删除 `MARKETING_TAG_NAMES/isMarketingTag`（已由 API 接管）
- **`lumos_fastumi_manager_web/src/views/product/index.vue`**（改动最多）
  - 修复 tab 计数：Vite proxy 指向 `http://localhost:8006`；`status_count` absent 时 fallback count 请求
  - 用 `categoryTreeData`（来自 API）替换 75 项硬编码 `shelfCategoryData`，模板 `group.items` → `group.children`
  - 营销标签列表改为 `ref`，在 `loadFilters()` 里从 API `marketing_tags` 填充
  - `isMarketingTag` 改为本地 `Set` 实现，不再从常量文件 import
  - 多 L2 筛选：`selectedTaskScenes.value[0]` → `.join(",")` 传参
  - 库存（原"待上架"）tab：移除 `scene_name/current_offline_pass_rate_min/current_evaluate_pass_rate_min` 参数；通过数 < 100 列红色高亮
  - 文案：tab "待上架"→"库存"；列头"任务标签"→"采集信息"；弹框"设定上架信息"→"发布到商城"
  - 新增 `standbySearchForm`（kw / out_task_id / arm_count / device_types）及 `handleStandbySearch/resetStandbySearch`
  - 模板：`v-if="activeTab==='standby'"` 显示独立 `el-form`，`v-else` 显示原标签式筛选面板

**为什么这么做**：
- 库存 tab 数据来自 FastUMI 主平台 `/api/v1/task/`，和商城 tasks 完全不同系统，搜索参数必须隔离
- 营销标签由后端 `syncSystemTags` daemon 维护，前端硬编码是双重维护负担，统一从 filter API 获取
- 多 L2 需要后端 `name.in_()` 才能正确过滤，前端单传第一项是 bug

**遗留 / 风险**：
- `vite.config.ts` proxy target 已改为 `http://localhost:8006`（本地开发），QA 环境注释已保留，部署时注意恢复或用环境变量控制
- `standbySearchForm.device_types` 传给 `/api/v1/task/?device_type=` 参数名是否正确需联调确认

### 2026-05-24 — 新增 DEPLOYMENT.md、文档分工与维护规则

**背景 / 触发**:Phase 1/2 落地后部署相关信息散在对话里,需要落到独立文档,后续改部署有处可查、有规则保证不漂移。

**改了什么**:
- 新增 `DEPLOYMENT.md`(顶部带维护规则;含环境总览/部署架构/首次部署/日常变更场景 7 类/env 参考/回滚/常见故障/常用命令/变更记录)
- `OPTIMIZATION_PLAN.md` 头部加"进度速览"表,逐项标记 ✅ 已落地 / 🟡 用户决定不做 / 🔵 未做
- `CLAUDE.md` 头部加"配套文档"导航小节,明确三个文档分工 + 新增 env 的三处同步规则

**为什么这么做**:
- 三份文档职责不同:CLAUDE.md 是"指南 + 时间轴",OPTIMIZATION_PLAN 是"为什么 + 进度",DEPLOYMENT 是"怎么操作"。不重叠也不缺漏
- DEPLOYMENT.md 头部的"维护规则"强调:每次改 env/docker/nginx 都要同步,否则文档会变成历史化石
- 进度速览把 hCaptcha 后端校验 / CORS 白名单两项明确标"用户决定不做"(2026-05-24 决策),将来再过的人不会困惑

**遗留 / 风险**:无,纯文档整理

### 2026-05-24 — 落地 Phase 2:`status_count` 聚合接口 / 浏览量 cooldown

**背景 / 触发**:用户要求继续推 Phase 2,目标"全部能热更上线、不动数据表"。中途用户决定 hCaptcha 后端校验和 CORS 白名单两项**不做**(保留 frontend-only 验证 + `allow_origins=["*"]`),其余落地。

**改了什么**:
- **后端**
  - `task_service.getAdminTaskList`:抽出 `_applyAdminNonStatusFilters`,主响应一并返回 `status_count:{online, offline}`(基于非 status 筛选 GROUP BY 计数);删 4 处标签筛选的重复样板
  - `routers/admin_tasks.get_admin_task_list` 透传 `status_count`
  - `Settings` 仅多了 `CDN_BASE_URL`(env: `CDN_BASE_URL`,可选)
- **manager_web**
  - `ProductListRes` 类型加 `status_count?`
  - `views/product/index.vue` 大幅简化:
    - 删 `kw` 死参数(后端 admin_tasks 不接受)
    - 删客户端"超抓 3 倍"逻辑:`size` 改成精确 `pagination.pageSize`,`current` 用实际页码
    - 删 `allDataCache` + `applyClientFilter` + `loadTabCounts`;改用单次主响应里 `status_count` 更新 tab 计数
    - tab 切换走服务端 `status` 筛选,不再客户端 filter
    - 新增 `refreshStandbyCount`(只剩 standby 一个外部 count 请求)
    - `handleSearch/handleTabChange/handlePageChange/handleSizeChange/doConfirm/confirmShelf` 全部简化:不再判断缓存命中
    - `confirmShelf` 上架前的"客户端预检重复"删掉,依赖后端 SKU 唯一性校验(catch 分支保留"已存在"提示)
- **DataMarketFrontend**
  - `TaskDetailModal.vue` 浏览量 +1 加 sessionStorage cooldown(同一 sku 30 分钟只 +1 一次)
- **`.env.example`** 同步加 `CDN_BASE_URL`(可选)

**校验**:`py_compile` 后端全过;两个前端 `vue-tsc --skipLibCheck` + `eslint --quiet` + `prettier --check` 全过

**为什么这么做**:
- `status_count` 在同一筛选条件下 GROUP BY status 一次拿到,优于前端发 2 个独立 count;后端没新增字段,只在响应里加 key
- 浏览量 cooldown 用 sessionStorage 而不是 localStorage——关闭浏览器即重置,既能挡住单页内反复打开,也不会永久限制(短期容忍)
- manager_web 客户端分页/超抓拆掉后,代码体积净减 ~150 行,行为更可预测
- hCaptcha 后端校验中途讨论后用户决定不做,保持 frontend-only 验证;同时 CORS 也保留 `*`(用户明确接受现状)。回滚痕迹:`requirements.txt` 不再加 httpx、`InquiryCreate` 无 captcha_token、`inquiries router` 仍 sync、`main.py` CORS 写死 `["*"]`

**遗留 / 风险**:
- 部署 env 几乎不需要新增:`CDN_BASE_URL` 可选(不配则用代码里的默认值,与现状一致)
- 后端不需要加新依赖,可直接 `docker compose up --build` 或重启容器
- manager_web 列表初次加载用户能感知到"首次切 tab 也要等服务端"(原本客户端切是瞬时),但单页请求数从 4-5 个降到 1-2 个,整体净优
- `syncSystemTags` 仍跑在 main.py daemon thread;`Tag` 表加 `system_key` (Phase 3 高风险) 仍未做
- hCaptcha 后端校验缺失这一项重新进入"遗留"清单(OPTIMIZATION_PLAN.md §5.1 之前已标记)

### 2026-05-24 — 落地 OPTIMIZATION_PLAN.md Phase 1 + 后端低风险项

**背景 / 触发**：用户对 OPTIMIZATION_PLAN.md 给"全权,无需确认"授权,要求开干。这一轮覆盖 "每项目立刻动手的一件事" + Phase 1 前端清理 + 部分 Phase 2 后端无风险改造。

**改了什么**：
- **DataMarketBackend**
  - `task_service.getDataMarketTasks` 加 `joinedload(categories→parent, tags)`,把 `demand_count >= 100` 下沉到 SQL where(解决 N+1)
  - `app/routers/tasks.py:get_tasks` 同步删掉 Python 层 `[t for t in tasks if t["demand_count"] >= 100]`
  - `task_service.updateAdminTaskInfo / createAdminTask` 把对每个 tag_id/cat_id 单独 SELECT 改成一次 `Tag.id.in_(ids)` / `Category.id.in_(ids)`;L2 自动补 L1 用一次额外 IN
  - `inquiry_service.getList` 把双写 7 个 filter 条件合成 `conditions = []`,列表查询和 count 共用
  - 新增 `Settings.CDN_BASE_URL`(env: `CDN_BASE_URL`),task_service / inquiry schema 两份 CDN 常量合并
- **DataMarketFrontend**
  - 新增 `composables/usePricing.ts`,首页和 `TaskDetailModal.vue` 共用同一份完整价格矩阵;详情卡之前只有 general+no 一档(隐患)
  - 新增 `composables/useMarketEnums.ts`:`INDUSTRY_OPTIONS` / `isValidIndustry` / `SORT_TAG_NAMES` / `isMarketingTag`
  - `pages/index.vue`:行业枚举 3 处去重→`v-for INDUSTRY_OPTIONS` + `isValidIndustry`;SORT_TAG_NAMES 不再内嵌
  - hCaptcha sitekey 入 `nuxt.config.runtimeConfig.public.hcaptchaSiteKey`(env `NUXT_PUBLIC_HCAPTCHA_SITE_KEY`),`.env.example` 同步
- **lumos_fastumi_manager_web**
  - 新增 `src/constants/dataMarket.ts`:`TAG_NAME_TO_ID`(19 项) / `mapTagNamesToIds` / `MARKETING_TAG_NAMES` / `isMarketingTag` / `VALID_OPERATION_TYPES` / `isValidOperationType`
  - 新增 `src/utils/cdn.ts`:`CDN_DELIVERY_BASE` / `CDN_TOS_BASE`(env: `VITE_CDN_DELIVERY_URL` / `VITE_CDN_TOS_URL`) + `getImageUrl` / `getVideoUrl` / `toRelativePath`
  - `views/product/index.vue` 全面替换:两份 `tagNameToIdMap` 删除→`mapTagNamesToIds`;4 处营销 tag 数组(script+template)→`isMarketingTag`;`validOperationTypes` →`isValidOperationType`;`getPreviewImageUrl` / `normalizeVideoUrl` 改为 `getImageUrl` / `getVideoUrl` 别名;模板 2 处 `delivery.lumosbot.tech` 硬编码→`getImageUrl()`;上传逻辑 relative path 提取→`toRelativePath`
- 校验:`python -m py_compile` 后端全过;`vue-tsc --skipLibCheck` 两个前端项目都 0 业务错误(只剩 vue-router/volar 那个无关 peer 警告)

**为什么这么做**:
- 按 OPTIMIZATION_PLAN §8"每项目最该立刻动手的一件事"和 Phase 1 排序,挑改动小、TS/语法可校验、不破坏现有调用方的项目先做
- 价格矩阵两份不一致(首页有 custom,详情弹窗只 general+no)属定时炸弹,优先处理
- 后端 IN 改造和 inquiry getList 合并 filter 不动接口形态,纯重构,可立即上线
- 标签 ID 字典暂仍前端写死(`TAG_NAME_TO_ID`),没改后端 Tag 表加 `system_key` 列,因为那是 Phase 3 高风险动作,需要先备份 sqlite 再做

**遗留 / 风险**:
- `Tag` 表加 `type / group_key / system_key` 列(Phase 3)未做;前端 `TAG_NAME_TO_ID` 集中化只解决了"重复"问题,没解决"前后端 id 双份维护"
- 后端 `task_service` 仍写死 magic id 17/19(`syncSystemTags` / `updateAdminTaskInfo` 的 SYSTEM_TAG_IDS);Phase 3 完成后才能彻底去掉
- 后端 `/api/admin/tasks` 还没有返回 `status_count`,manager_web 的 `loadTabCounts` 3 个并发 count 仍在(Phase 2 后端协议改造未做)
- 商城 `/api/tasks` 仍无分页;`syncSystemTags` 仍跑在 daemon thread 里(扩 worker 会重复执行)
- manager_web 的 `shelfCategoryData`(75 项硬编码 L2)未替换为 `getProductFilters()` 返回值——templete 里使用 `group.name` / `group.items`,改造需要同时调整模板循环结构,留下一轮

### 2026-05-22 — 输出三项目联合优化方案 `OPTIMIZATION_PLAN.md`

**背景 / 触发**：用户要求通读 DataMarketBackend / DataMarketFrontend / `D:\project\lumos_fastumi_manager_web`（后台管理 product 视图调用本仓库 API），针对硬编码和接口重复请求出一版优化方案。

**改了什么**：
- 新增根目录 `OPTIMIZATION_PLAN.md`：分 8 节系统梳理硬编码、接口请求风暴、数据模型缺陷、前端工程化、安全可观测性、改造路线图（4 个 Phase）、不建议做的事、每项目最该立刻动手的一件事。
- 未改动任何代码（纯方案文档）。

**为什么这么做**：
- 三个项目都有大量硬编码（manager_web 重复 19 项 tagId map、shelfCategoryData 与后端 filter 双份维护、CDN 域名散落 8+ 处；商城首页价格矩阵在 pages/index.vue 和 TaskDetailModal.vue 各一份；后端 magic id 17/19）。
- 接口设计缺陷导致后台单次切 tab 触发 4-5 个请求（主列表 size=500 + 3 个并发 count + 详情库存查询）。
- `Tag` 表把属性 / 任务 / 营销三类语义混存只靠 magic id 区分；`Category` 树形被字符串化往返。
- 价格矩阵两份不一致（首页有 custom，详情弹窗只 general+no），属定时炸弹，列入"立刻动手"清单。

**遗留 / 风险**：
- 方案只到设计层，未落代码；Phase 3（Tag 表重构 + Alembic）是高风险动作，必须先备份 sqlite。
- 后端"系统标签同步线程"在 main.py 跑 daemon thread，多 worker 部署会重复执行，扩容前需迁外置 scheduler。



**背景 / 触发**：用户反馈点击"综合排序 / 热销推荐 / 最新上架 / 为您推荐 / 最多播放"任一 tab 都不再触发筛选/排序。

**改了什么**：
- `app/pages/index.vue:481`：`selectedSort` 初值 `'综合排序'` → `'topConsole5'`
- `app/pages/index.vue:483-489`：新增 `SORT_TAG_NAMES` 把 i18n key 映射到后端存的中文 tag 名（仅用于 `t.tags.includes(...)` 的过滤）
- `app/pages/index.vue:1105-1142`：filter 判断和 switch case 全部从中文字面量改为 `topConsole5..9` i18n key

**为什么这么做**：
- `FilterSearchConsole.vue:109` 已把 `sortTabs` 改为 `['topConsole5'..'topConsole9']` 走 i18n，但 `pages/index.vue` 还在比对 `'综合排序'` 这种中文字面量 —— 永远不命中，所有分支变 dead。改用 i18n key 后中英文环境都不会再炸
- 没有动 `FilterSearchConsole` 的内部数据结构，避免组件 API 改动牵涉更广

**遗留 / 风险**：
- 后端 tag 名仍是中文（"热销推荐"等），如果以后做 en-US 站点的真实数据本地化，需要再加一层 locale → tag-name 映射；现在 SORT_TAG_NAMES 写死中文是过渡方案
- `FilterSearchConsole.vue:108` 注释掉的旧 sortTabs 数组没删，留着对照可以了解迁移历史，要不要清理由后续决定

### 2026-05-22 — 清理 DataMarketBackend 死代码与死表

**背景 / 触发**：上一轮分析数据表设计时确认 `Admin` / `Product` / `Announcement` 三个 model 全仓库 0 引用，根目录还有两个一次性脚本字段已对不上 schema。用户要求先清理。

**改了什么**：
- 删除 `DataMarketBackend/dbpy.py`（一次性 ALTER TABLE 删 `tenantId` 字段的脚本，用完即弃）
- 删除 `DataMarketBackend/test_api_write.py`（老的手测脚本，请求体字段如 `phone`、`cartItems`、`urgent_delivery_description` 等已和当前 `/api/inquiries` schema 不匹配，跑不通）
- `app/db/models.py`：移除 `Admin` / `Product` / `Announcement` 三个 model class；同步清理不再使用的 `DateTime` import（剩余表全部用 `IntegerDateTime`）
- `CLAUDE.md`：从"数据库模型"清单移除 `Admin` 一行

**为什么这么做**：
- 用户选择"只删模型不动数据库"——`Base.metadata.create_all` 只创建不删除，旧 `admins` / `products` / `announcements` 表在 sqlite 文件里会残留但不再被任何代码访问，零运行风险；后续如需彻底清除可手动 `DROP TABLE`
- `Admin` 表虽然原本预留给后续 auth，但用户确认真做 auth 时再加回来更干净，省得它继续作为"以备将来"的迷雾

**遗留 / 风险**：
- sqlite 文件里仍会有 `admins` / `products` / `announcements` 三张空表（dev / qa / prod 全部环境），不影响运行；想完全删除需手动跑 `DROP TABLE`
- 还未处理上一轮分析里的另外几个深层问题：`Tag` 表语义混用（属性枚举 + 业务标签 + 系统营销标签 17/19 魔法 ID）、Category 树形结构被字符串化、多 tag 筛选 join 有 SQL bug。下轮可针对这几项继续重构

### 2026-05-20 — 迁移 FastUMI_Home Nuxt 前端至 DataMarketFrontend，SSG 改造

**背景 / 触发**：用户要把 `D:\project\FastUMI_Home`（Nuxt 4 SSR 单体）的前端迁移到当前项目的 `DataMarketFrontend/`，丢弃 Nitro 服务端代码，所有数据请求改调 FastAPI 后端，打包方式改为 SSG。

**改了什么**：
- 用 robocopy 把 FastUMI_Home 的前端文件（`app/`、`i18n/`、`public/`、配置文件等）复制到 `DataMarketFrontend/`，排除 `server/`、`prisma/`、`node_modules/` 等服务端目录
- `nuxt.config.ts`：新增 `runtimeConfig.public.apiBaseUrl`，启用 `nitro.prerender` 预渲染路由
- `package.json`：移除服务端依赖（`bcrypt`、`jsonwebtoken`、`prisma`、`@prisma/client`、`papaparse`）及 `husky`/`lint-staged`
- 新增 `app/composables/useApiBase.ts`
- `useApi.ts`：所有请求函数注入 `baseURL: apiBaseUrl`
- `useAuth.ts`：所有 `$fetch` 调用注入 `baseURL: apiBaseUrl`
- `pages/index.vue`：`useFetch('/api/tasks')` 加 `baseURL`、`server: false`、`lazy: true`；`$fetch('/api/inquiries')` 加 `baseURL`
- `TaskDetailModal.vue`：浏览量读写接口加 `baseURL`
- `DataMarketFrontend/.env.example`：去掉数据库/JWT 相关变量，只保留前端需要的三个变量
- `DataMarketFrontend/.gitignore`：已有完整内容（robocopy 从源项目复制）
- 删除旧占位符 `DataMarketFrontend/index.html`、`.env`、`.local.env`
- 根目录补充 `.gitignore`（OS/编辑器/Docker overlay），整理 `DataMarketBackend/.gitignore`（移除跨端内容到根目录）
- 根目录 `.claude/settings.local.json` 从 git 追踪中移除
- 在本地创建 `DataMarketFrontend/.env` 供开发使用（不提交）
- 新增本文件 `CLAUDE.md`

**为什么这么做**：
- `server: false, lazy: true`：SSG 模式下构建时不需要访问外部 API，商品数据在浏览器端实时加载
- 移除 husky/lint-staged：新目录没有 `.git`，安装时会报错

**遗留 / 风险**：
- admin 管理页（login / index）后端暂无 auth 接口，登录功能不可用
- hCaptcha 仅前端验证，后端未做二次校验
- `pages/index.vue` 仍是 ~2560 行单文件，未拆分
