# Lumos Data Market（数据商城）

Lumos 数据商城是一个面向机器人具身数据交易与询价场景的全栈 Web 应用。前台向客户展示数据任务商品（SKU、行业场景、操作类型、库存等），提供分类筛选、搜索、购物车与询价下单流程；后台供运营人员管理任务商品、订单与站内公告。

项目使用 Nuxt 4 SSR 单体架构，前后端同仓部署，数据库基于 SQLite（通过 Prisma 操作），生产环境通过 PM2 + Nginx 部署在阿里云 ECS。

## 技术栈

| 类别     | 选型                                                   |
| -------- | ------------------------------------------------------ |
| 框架     | [Nuxt 4](https://nuxt.com/) (SSR) + Vue 3 + TypeScript |
| 服务端   | Nitro（Nuxt 内置）                                     |
| ORM      | [Prisma](https://www.prisma.io/) 5                     |
| 数据库   | SQLite（文件型）                                       |
| 国际化   | `@nuxtjs/i18n`（简体中文 / English）                   |
| 鉴权     | JWT + bcrypt                                           |
| 图片     | `@nuxt/image` + 火山引擎对象存储（TOS）                |
| 人机验证 | hCaptcha (`@hcaptcha/vue3-hcaptcha`)                   |
| 邮件     | EmailJS                                                |
| 进程管理 | PM2                                                    |
| 代码规范 | ESLint + Prettier + Husky + lint-staged                |
| 包管理   | pnpm                                                   |

## 功能概览

### 前台（数据商城）

- 商品任务列表：按行业场景（L1）/ 任务场景（L2）/ 标签 / 关键字筛选与排序
- 任务详情：展示操作步骤、时长、双臂 / 单臂操作、库存等
- 购物车与询价单：勾选任务、自动估算数据量与价格、提交询价订单
- 浮动联系入口、置顶按钮、语言切换
- Landing Page（Hero / Insight / Model / Demo Grid 等模块）

### 后台（管理控制台 `/admin`）

- 登录鉴权（JWT）、默认账号 `admin / admin123`
- 任务商品管理：分页列表、模糊搜索、上下架切换、新增 / 编辑（分类、标签、操作步骤等）
- 订单（询价单）管理：多维度筛选、状态流转、按 SKU 调整交付数量
- 站内公告管理：草稿 / 发布、生效与过期时间
- 分类（L1/L2）与标签的筛选数据接口

### 国际化

- 默认语言 `zh`，可切换 `en`；语言文件位于 `i18n/locales/{zh-CN,en-US}.ts`
- 使用规范见 [`docs/I18N_GUIDE.md`](./docs/I18N_GUIDE.md)

## 目录结构

```
FastUMI_Home/
├── app/                      # Nuxt 应用代码（前端）
│   ├── app.vue
│   ├── assets/               # 全局样式、字体、图片
│   ├── components/
│   │   ├── admin/            # 后台布局组件（Header/Sidebar/DataTable）
│   │   ├── announcement/     # 公告组件
│   │   ├── data-market/      # 商城核心组件（侧边栏/搜索栏/任务详情弹窗等）
│   │   ├── landing/          # 落地页区块
│   │   └── layout/           # 通用 Header/Footer
│   ├── composables/          # useApi / useAuth / useDataMarketTask / useDevice
│   ├── layouts/              # default / home / data-market / admin
│   ├── middleware/           # admin-auth 路由守卫
│   ├── pages/                # 路由页面（含 admin 子路由）
│   ├── types/                # 类型声明
│   └── utils/                # 前端工具方法
├── server/                   # Nitro 服务端代码
│   ├── api/
│   │   ├── auth/             # 登录 / 登出 / 校验
│   │   ├── tasks/            # 商城任务（前台）
│   │   ├── inquiries/        # 询价订单
│   │   └── admin/            # 后台 - 任务管理 / 脚本
│   ├── plugins/              # database.ts 数据库初始化与默认管理员
│   ├── services/             # 业务服务（task / inquiry / product / announcement）
│   └── utils/                # auth / prisma / response / task-utils
├── prisma/
│   └── schema.prisma         # 数据模型（Admin / Announcement / Product / DataMarketTask / Category / Tag / DataMarketInquiry）
├── i18n/
│   └── locales/              # 中英文语言包
├── data/                     # SQLite 数据库文件目录（运行时生成）
├── public/                   # 静态资源
├── docs/                     # API 与部署文档
├── ecosystem.config.cjs      # PM2 配置（test 5002 / prod 5001）
├── nuxt.config.ts
└── package.json
```

## 环境要求

- Node.js **20+**
- pnpm **9+**（推荐通过 `corepack enable` 启用）
- SQLite（无需单独安装，由 Prisma 直接读写文件）

## 快速开始

新人第一次拉代码请直接看 [`docs/GETTING_STARTED.md`](./docs/GETTING_STARTED.md)，包含完整的环境变量、数据库初始化、默认账号、常见问题排查步骤。

最短启动路径（已熟悉项目）：

```bash
pnpm install
cp .env.example .env
mkdir -p data
npx prisma generate
npx prisma db push
pnpm dev
```

启动后：

- 前台：<http://localhost:3000/>
- 后台：<http://localhost:3000/admin/login>（默认 `admin / admin123`）

构建与本地预览：

```bash
pnpm build      # 产物输出到 .output/
pnpm preview    # 本地预览生产构建
```

## 常用脚本

| 命令             | 说明                                  |
| ---------------- | ------------------------------------- |
| `pnpm dev`       | 启动开发服务器（默认 `0.0.0.0:3000`） |
| `pnpm build`     | 生产构建                              |
| `pnpm preview`   | 预览生产构建                          |
| `pnpm generate`  | 静态站点生成                          |
| `pnpm lint`      | ESLint 检查                           |
| `pnpm lint:fix`  | ESLint 自动修复                       |
| `pnpm format`    | Prettier 格式化                       |
| `pnpm typecheck` | TypeScript + vue-tsc 类型检查         |

## 数据模型概览

详见 [`prisma/schema.prisma`](./prisma/schema.prisma)：

- `Admin`：后台管理员（用户名 / 加密密码 / 邮箱）
- `Announcement`：站内公告（状态、优先级、生效期）
- `Product`：通用商品（保留模型）
- `DataMarketTask`：**核心** 数据任务商品（SKU、时长、操作类型、库存、操作步骤、上下架状态、浏览数；多对多关联分类与标签）
- `Category`：分类树（L1 行业场景 / L2 任务场景，自关联实现层级）
- `Tag`：标签（双臂、平动夹爪等）
- `DataMarketInquiry`：询价订单（订单号、状态机 `0~4`、客户信息、价格估算、购物车快照）

订单状态枚举：`0 待确认 / 1 待交付 / 2 交付中 / 3 已完成 / 4 已关闭`。

## API 文档

完整接口说明见 [`docs/API-DOCS.md`](./docs/API-DOCS.md)，主要端点：

| 模块     | 路径                                                   | 用途                             |
| -------- | ------------------------------------------------------ | -------------------------------- |
| Auth     | `POST /api/auth/login` / `logout` / `GET /verify`      | 登录、登出、校验 token           |
| 询价单   | `GET /api/inquiries`、`POST /api/inquiries`            | 列表（多维筛选）、提交订单       |
|          | `PATCH /api/inquiries/:id`                             | 修改订单状态                     |
|          | `PATCH /api/inquiries/:id/item-volume`                 | 调整单个 SKU 交付数量            |
|          | `PATCH /api/inquiries/:id/mult-item-volume`            | 批量调整交付数量（同步更新金额） |
| 商品任务 | `GET /api/tasks` / `GET /api/tasks/filter`             | 前台任务列表与筛选项             |
|          | `GET /api/tasks/latest-publish`                        | 最新上架                         |
|          | `GET /api/tasks/:id/views` `POST /api/tasks/:id/views` | 浏览量                           |
| 后台任务 | `GET /api/admin/tasks` `POST /api/admin/tasks`         | 商品分页查询、新增               |
|          | `PATCH /api/admin/tasks/:id`                           | 编辑商品                         |
|          | `PATCH /api/admin/tasks/:id/status`                    | 上下架切换                       |
|          | `GET /api/admin/tasks/filter`                          | 获取 L1/L2 与标签字典            |

调用示例：

```bash
# 登录
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# 携带 token 访问后台接口
curl http://localhost:3000/api/admin/tasks \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 部署

生产部署使用 `PM2 + Nginx` 部署在阿里云 ECS，PM2 配置见 [`ecosystem.config.cjs`](./ecosystem.config.cjs)：

- `data-market-test`：测试环境，端口 `5002`
- `data-market-prod`：生产环境，端口 `5001`

启动生产实例：

```bash
pnpm build
pm2 start ecosystem.config.cjs --only data-market-prod
pm2 save
```

完整步骤（环境准备、Nginx 反代、HTTPS、数据库迁移、发版流程、备份）请参考：

- [`docs/ALIYUN_DEPLOY.md`](./docs/ALIYUN_DEPLOY.md) — 阿里云部署指南
- [`docs/NOTES.md`](./docs/NOTES.md) — 内部部署备忘

### 发版流程（简版）

```bash
git pull
pnpm install
npx prisma generate
pnpm build
pm2 restart data-market-prod
```

如果 `prisma/schema.prisma` 发生变更，先备份数据库再执行 `npx prisma db push`（仓库尚未引入 migrations）。

## 开发规范

- Git 钩子：`husky` + `lint-staged`，提交前自动执行 ESLint / Prettier
- 提交代码前建议运行：

  ```bash
  pnpm lint
  pnpm typecheck
  ```

- 国际化：所有面向用户的文案应使用 `t('xxx')`，并在中英文语言包同步增加键；详见 [`docs/I18N_GUIDE.md`](./docs/I18N_GUIDE.md)。

## 相关文档

- [`docs/GETTING_STARTED.md`](./docs/GETTING_STARTED.md) — 新人快速启动指南
- [`docs/API-DOCS.md`](./docs/API-DOCS.md) — REST API 详细说明
- [`docs/ALIYUN_DEPLOY.md`](./docs/ALIYUN_DEPLOY.md) — 阿里云部署
- [`docs/NOTES.md`](./docs/NOTES.md) — 部署备忘
- [`docs/I18N_GUIDE.md`](./docs/I18N_GUIDE.md) — i18n 使用指南

## License

私有项目，版权归 Lumos Robotics 所有。
