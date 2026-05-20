# 新人快速启动指南

适用于第一次 clone 仓库的开发者，按本文从零跑起本地开发环境（前台 + 后台 + 数据库）。

## 1. 环境准备

| 工具    | 版本    | 说明                                    |
| ------- | ------- | --------------------------------------- |
| Node.js | **20+** | 推荐用 nvm/fnm 管理；`node -v` 检查     |
| pnpm    | **9+**  | 推荐用 corepack 启用：`corepack enable` |
| Git     | 任意    | clone 仓库                              |

SQLite **无需单独安装**，Prisma 直接读写文件即可。

## 2. 拉代码 & 装依赖

```bash
git clone <仓库地址> FastUMI_Home
cd FastUMI_Home
pnpm install
```

`pnpm install` 完成后会自动执行 `nuxt prepare`（来自 `postinstall` 钩子），生成 `.nuxt/` 目录。

## 3. 配置环境变量

仓库根目录提供了 [`.env.example`](../.env.example)，复制一份为 `.env` 即可开始：

```bash
cp .env.example .env
```

> Windows PowerShell：`Copy-Item .env.example .env`

`.env` 已被 [`.gitignore`](../.gitignore) 忽略，不会被提交。完整变量说明：

| 变量                         | 必填 | 默认值 / 示例                                       | 用途                                                                                                                                 |
| ---------------------------- | ---- | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `DATABASE_URL`               | ✅   | `file:../data/database.sqlite`                      | Prisma 数据库路径。SQLite 路径相对于 `prisma/` 目录解析，所以 `../data/...` 指向项目根的 `data/`。**禁止改成相对于项目根的相对路径** |
| `NUXT_PUBLIC_IMAGE_BASE_URL` | ✅   | `https://data-market-qa.tos-cn-beijing.volces.com/` | 商品图 CDN 前缀。DB 里只存 `xxx.png`，运行时拼接                                                                                     |
| `NUXT_PUBLIC_APP_ENV`        | ❌   | `development`                                       | 运行时环境标识，可选 `development / test / production`                                                                               |
| `JWT_SECRET`                 | ⚠️   | 本地有 fallback；**生产必须设置**                   | 后台登录 token 签名密钥，生成方式：`openssl rand -hex 32`                                                                            |
| `HOST` / `PORT`              | ❌   | `0.0.0.0` / `3000`                                  | 仅在直接用 node 启动 `.output/server/index.mjs` 时需要；`pnpm dev` 不读取                                                            |

## 4. 初始化数据库

### 4.1 生成 Prisma Client

```bash
npx prisma generate
```

> 这一步根据 `prisma/schema.prisma` 生成类型安全的客户端代码到 `node_modules/.prisma/client`。改 schema 后要重新执行。

### 4.2 创建表结构

`data/` 目录被 [`.gitignore`](../.gitignore) 完全忽略（`data/`、`*.sqlite`），所以新人 clone 下来是**没有数据库文件**的，需要本地生成：

```bash
mkdir -p data           # 如果目录不存在
npx prisma db push
```

`db push` 会根据 schema 直接创建/同步表结构，适合开发期使用。执行完会看到 `data/database.sqlite` 文件。

> ℹ️ 仓库目前没有 `prisma/migrations/` 目录，所以暂时不用 `prisma migrate`。后续如果引入 migration 流程，参考 [`docs/ALIYUN_DEPLOY.md`](./ALIYUN_DEPLOY.md) 第 7 节。

### 4.3 默认管理员账号

**不需要手动 seed**。首次启动服务时，[`server/plugins/database.ts`](../server/plugins/database.ts) 会检查 `admins` 表，发现为空就自动写入一条默认管理员：

| 字段     | 值                  |
| -------- | ------------------- |
| username | `admin`             |
| password | `admin123`          |
| email    | `admin@example.com` |

> ⚠️ 生产环境首次部署后请立刻登录后台修改密码。

### 4.4 (可选) 从同事处拿已有数据

如果团队里已经有完整的本地数据库文件，直接覆盖即可：

```bash
# 拿到对方的 database.sqlite 后放到：
data/database.sqlite
```

注意：SQLite 是单文件数据库，复制时**确保服务未运行**，否则可能损坏。

## 5. 启动开发服务器

```bash
pnpm dev
```

启动成功后访问：

- 前台数据商城：<http://localhost:3000/>
- 管理后台登录：<http://localhost:3000/admin/login>
- 默认账号：`admin / admin123`

终端会看到：

```
Initializing database...
Default admin created: admin/admin123     # 仅首次启动出现
✅ Database ready
```

## 6. 验证一切正常

最低限度的冒烟测试：

```bash
# 1. 前台首页 200
curl -I http://localhost:3000/

# 2. 任务列表接口返回 JSON
curl http://localhost:3000/api/tasks

# 3. 登录拿 token
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

再到浏览器：

- [ ] 访问 `/`，能看到商城列表、能筛选 / 搜索
- [ ] 访问 `/admin/login`，用默认账号登录成功，进入 `/admin`
- [ ] 后台能看到任务管理、订单管理、公告管理三个模块

## 7. 常用命令速查

| 命令                          | 用途                                       |
| ----------------------------- | ------------------------------------------ |
| `pnpm dev`                    | 启动开发服务器（带热重载）                 |
| `pnpm build`                  | 构建生产产物到 `.output/`                  |
| `pnpm preview`                | 预览生产构建                               |
| `pnpm lint` / `pnpm lint:fix` | ESLint 检查 / 自动修复                     |
| `pnpm format`                 | Prettier 格式化整个仓库                    |
| `pnpm typecheck`              | TypeScript + vue-tsc 类型检查              |
| `npx prisma studio`           | 打开 Prisma Studio，可视化浏览/编辑数据库  |
| `npx prisma db push`          | 把 schema 变更同步到数据库（开发期用）     |
| `npx prisma generate`         | 重新生成 Prisma Client（改完 schema 必做） |

## 8. 想重置本地数据库

直接删文件，再 `db push` 重建即可：

```bash
rm data/database.sqlite
npx prisma db push
pnpm dev          # 启动后会自动重新生成默认管理员
```

## 9. 目录速览

| 目录                                 | 作用                                                            |
| ------------------------------------ | --------------------------------------------------------------- |
| `app/`                               | 前端代码（页面、组件、布局、composables）                       |
| `server/api/`                        | Nitro 路由处理器，按文件名约定生成 REST 接口                    |
| `server/services/`                   | 业务逻辑（task / inquiry / product / announcement）             |
| `server/plugins/database.ts`         | 启动时自动 seed 默认管理员                                      |
| `server/plugins/system-tags-cron.ts` | 生产环境每 12 小时同步营销标签（仅 `NODE_ENV=production` 生效） |
| `prisma/schema.prisma`               | 数据模型定义                                                    |
| `i18n/locales/`                      | 中英文语言包                                                    |
| `data/`                              | 本地 SQLite 文件（gitignored）                                  |

## 10. 常见问题

**Q：`pnpm install` 时 `bcrypt` 安装失败？**
A：`bcrypt` 依赖 node-gyp 编译原生模块，需要 Node 20 配套的构建工具。Windows 可能需要安装 Visual Studio Build Tools，macOS 需要 Xcode CLT。也可以临时改用 `bcryptjs`。

**Q：`prisma db push` 报 `Can't reach database server`？**
A：99% 是 `DATABASE_URL` 路径写错。注意 SQLite 路径相对于 `prisma/` 目录而非项目根，标准写法是 `file:../data/database.sqlite`。

**Q：后台登录提示密码错误？**
A：确认服务启动日志里有没有 `Default admin created`。如果数据库里之前已有管理员但密码忘了，最快的恢复办法是：删除 `data/database.sqlite` 后重启服务（注意会丢失全部数据）。

**Q：图片显示成裂图？**
A：检查 `NUXT_PUBLIC_IMAGE_BASE_URL` 是否配置；DB 里只存文件名，需要拼接此前缀才能访问 OSS 上的图片。

**Q：改了 `prisma/schema.prisma` 后怎么生效？**
A：依次执行 `npx prisma db push` 同步表结构、`npx prisma generate` 刷新 Client 类型，然后重启 `pnpm dev`。

## 11. 下一步

- 部署到服务器 → [`docs/ALIYUN_DEPLOY.md`](./ALIYUN_DEPLOY.md)
- 接口对接 → [`docs/API-DOCS.md`](./API-DOCS.md)
- 加新文案 → [`docs/I18N_GUIDE.md`](./I18N_GUIDE.md)
- 内部备忘 → [`docs/NOTES.md`](./NOTES.md)
