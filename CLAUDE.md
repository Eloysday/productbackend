# CLAUDE.md

给后续 Claude 会话的项目工作指南。第一次进来请先读一遍。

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

### 2026-05-22 — 修复首页排序 tab 点击无效（i18n key 与字面量比对错位）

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
