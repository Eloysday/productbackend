# 部署指南

> **⚠️ 维护规则(不变动则不必读):**
>
> 1. 每次改动 env 变量 / docker-compose / nginx / 构建脚本 / 部署链路时,**必须同步更新本文档**对应小节,并在文末"变更记录"追加一条。
> 2. 新增 env 变量时,务必同时改三处:`app/core/config.py`(后端) 或 `nuxt.config.ts`(前端) → `.env.example` → 本文档"环境变量参考"表。
> 3. 本文档**只记部署相关**——代码改动写到 `CLAUDE.md` 操作日志,设计/优化思路写到 `OPTIMIZATION_PLAN.md`。

---

## 一、环境总览

| 环境 | 用途 | 商城前端域名 | 后端宿主机端口 | docker-compose 文件 | 数据目录(宿主机) | 前端产物目录(宿主机) |
|------|------|--------------|----------------|---------------------|------------------|----------------------|
| 本地 dev | 开发 | http://localhost:3000 | 8006 → 容器 8000 | `docker-compose.dev.yml` | `./DataMarketBackend/data` | (Nuxt dev server) |
| QA | 测试站 | https://data-market-qa.lumosbot.tech | 8007 → 容器 8000 | `docker-compose.qa.yml` | `/var/www/data-market-test/data` | `/var/www/data-market-qa-frontend` |
| 生产 | 正式站 | https://data-market.lumosbot.tech | 8008 → 容器 8000 | `docker-compose.yml` | `/var/www/data-market-prod/data` | `/var/www/data-market-prod-frontend` |

**后台管理前端**(`D:\project\lumos_fastumi_manager_web`):独立项目,独立仓库,通过 nginx `/data-market-api/` 反代到本项目的 `/api/` 调用本项目数据。本文档不覆盖其单独部署,只说和本项目的对接点。

---

## 二、部署架构(单服务器,单 nginx)

```
                       ┌────────────────────────────────┐
   浏览器  ─────►       │  nginx (443/SSL)               │
                       │  ─────────────────────────────  │
                       │  /            → 静态前端目录     │
                       │  /api/        → 127.0.0.1:8007  │  (QA)
                       │  /api/        → 127.0.0.1:8008  │  (生产)
                       │  /docs        → 后端 swagger    │
                       └──────┬─────────────────────────┘
                              │
                  ┌───────────┴─────────────┐
                  │                         │
        ┌─────────▼─────────┐    ┌─────────▼─────────┐
        │ Nuxt SSG 静态产物 │    │ FastAPI 容器       │
        │ (/var/www/...)    │    │ uvicorn :8000      │
        └───────────────────┘    │ ./data → SQLite    │
                                 └────────────────────┘
```

Nginx 配置在 `deploy/data-market-qa.lumosbot.tech.conf` 和 `deploy/data-market.lumosbot.tech.conf`,部署时复制到 `/etc/nginx/conf.d/`(或 `sites-enabled/`)。

---

## 三、首次部署 / 完整重建

适用于:首次上线新环境、迁移服务器、宿主机被重装。

### 3.1 准备宿主机

```bash
# 数据 / 产物 / 日志目录(QA 为例,生产把路径换成 prod 系列)
mkdir -p /var/www/data-market-test/data
mkdir -p /var/www/data-market-qa-frontend
mkdir -p /opt/data/lumos_fastumi_data_market_qa_logs

# nginx 配置
cp deploy/data-market-qa.lumosbot.tech.conf /etc/nginx/conf.d/
nginx -t && systemctl reload nginx
```

### 3.2 后端 `.env`(宿主机上的真实文件,不在仓库里)

文件路径:`DataMarketBackend/.env`(与 `docker-compose.qa.yml` 中 `env_file` 路径一致)

```env
# 必填
DATABASE_URL=sqlite:////code/data/database.sqlite

# 可选(不配则用代码默认值)
# CDN_BASE_URL=https://data-market-qa.tos-cn-beijing.volces.com/
```

> 想配几个就配几个,详细变量清单见第 **五** 节。

### 3.3 商城前端 `.env`

`DataMarketFrontend/.env.qa`(已在仓库,按需调整):

```env
NUXT_PUBLIC_API_BASE_URL=
NUXT_PUBLIC_DELIVERY_BASE_URL=https://delivery.lumosbot.tech/
NUXT_PUBLIC_TOS_BASE_URL=https://data-market-qa.tos-cn-beijing.volces.com/
NUXT_PUBLIC_APP_ENV=test
```

`NUXT_PUBLIC_API_BASE_URL` 留空 → 前端走相对路径 `/api`,由 nginx 同源反代,**不会出跨域**。

### 3.4 启动

```bash
# 后端容器(后台常驻)
docker compose -f docker-compose.qa.yml up -d --build lumos_fastumi_data_market-app

# 商城前端(SSG 构建容器,跑完即退出)
docker compose -f docker-compose.qa.yml up frontend-build
```

### 3.5 校验

```bash
curl -s https://data-market-qa.lumosbot.tech/api/tasks | head -c 200
curl -s https://data-market-qa.lumosbot.tech/ | head -c 200
```

后端容器内执行健康检查:`docker compose -f docker-compose.qa.yml exec lumos_fastumi_data_market-app curl localhost:8000/`

---

## 四、日常变更场景

### 场景 A:仅改了后端代码(无新依赖、无新 env)

```bash
# QA
docker compose -f docker-compose.qa.yml up -d --build lumos_fastumi_data_market-app

# 生产
docker compose -f docker-compose.yml up -d --build lumos_fastumi_data_market-app
```

注:Docker 会复用层缓存,只有改动的 Python 源码会触发重建。SQLite 数据库挂载在宿主机,重建容器**不会丢数据**。

### 场景 B:加了后端 Python 新依赖(改了 `requirements.txt`)

同场景 A,`--build` 时 pip 会重装。耗时多一点但流程一样。

### 场景 C:改了后端 env 变量定义

1. 在 `app/core/config.py` 加字段
2. 改 `DataMarketBackend/.env.example`(给团队示例值)
3. 在宿主机的 `DataMarketBackend/.env` 实际写入
4. **更新本文档第五节"环境变量参考"表**
5. 重启容器(env_file 改动需要重建):
   ```bash
   docker compose -f docker-compose.qa.yml up -d --build lumos_fastumi_data_market-app
   ```

### 场景 D:仅改了商城前端代码(无新 env)

```bash
docker compose -f docker-compose.qa.yml up frontend-build
```

构建容器跑完会把产物 rsync 到 `/var/www/data-market-qa-frontend/`,nginx 直接挂载,**不需要 reload nginx**。

### 场景 E:加了商城前端新 env 变量

1. 在 `nuxt.config.ts` 的 `runtimeConfig.public` 加字段
2. 改 `DataMarketFrontend/.env.example`
3. 改对应环境的 `.env.qa` / `.env.production`
4. **更新本文档第五节**
5. 重新构建(SSG 时 env 被写死到产物里):
   ```bash
   docker compose -f docker-compose.qa.yml up frontend-build
   ```

### 场景 F:加了 nginx 路由/规则

1. 改 `deploy/*.conf`
2. 部署到宿主机 `/etc/nginx/conf.d/`(或对应位置)
3. `nginx -t && systemctl reload nginx`
4. **更新本文档第二节"部署架构"图示和第七节"变更记录"**

### 场景 G:后台管理前端(manager_web)有改动

manager_web 在另一个仓库:`D:\project\lumos_fastumi_manager_web`。本仓库变化**仅在它调用 `/api/admin/tasks` 等接口**时才相关。

如果本项目改了 admin API 的入参/响应,需要:
1. 在本文档第八节"对接点"小节记下接口变化
2. 同步 manager_web 仓库的对应调用代码
3. manager_web 单独构建发布(其部署流程见 manager_web 的 README)

---

## 五、环境变量参考

### 5.1 后端 `DataMarketBackend/.env`

| 变量 | 必填 | 默认值 | 说明 | 加入时间 |
|------|------|--------|------|----------|
| `DATABASE_URL` | ✅ | `sqlite:///./fastapi.db` | SQLite 文件路径,容器内绝对路径,需保证目录已挂载 | 初始 |
| `CDN_BASE_URL` | ❌ | `https://data-market-qa.tos-cn-beijing.volces.com/` | 商品图字段只存文件名,后端序列化时拼此前缀 | 2026-05-24 |

### 5.2 商城前端 `DataMarketFrontend/.env.*`

| 变量 | 必填 | 默认值(代码内) | 说明 | 加入时间 |
|------|------|----------------|------|----------|
| `NUXT_PUBLIC_API_BASE_URL` | ❌ | `''`(走相对路径) | 后端 API 域名;留空让 nginx 同源反代 | 初始 |
| `NUXT_PUBLIC_DELIVERY_BASE_URL` | ❌ | `https://delivery.lumosbot.tech/` | 新上传图片/视频的 CDN | 初始 |
| `NUXT_PUBLIC_TOS_BASE_URL` | ❌ | `https://data-market-qa.tos-cn-beijing.volces.com/` | 旧版商品图 TOS CDN | 初始 |
| `NUXT_PUBLIC_APP_ENV` | ❌ | `development` | 仅用于前端展示/日志判断,不影响构建 | 初始 |
| `NUXT_PUBLIC_HCAPTCHA_SITE_KEY` | ❌ | `f510fd54-c3ac-49d4-b380-484605f24a8e` | hCaptcha 公开 sitekey,生产换自己的 | 2026-05-24 |

### 5.3 后台前端 manager_web

无本项目相关 env。它的 `baseUrlDataMarket` 是 `/data-market-api/...`,由 nginx 反代到本项目后端,manager_web 编译时只需要知道反代前缀(在它自己的项目里配)。

---

## 六、回滚

### 后端
```bash
# 拉旧镜像 / 旧 git 提交
git checkout <旧提交>
docker compose -f docker-compose.qa.yml up -d --build lumos_fastumi_data_market-app
```

SQLite 数据**不会变**(挂载点不动);如果改了 schema(目前 Phase 1/2 都没改),需要先备份 sqlite 文件。

### 前端
前端是静态产物,直接保留上次构建目录的副本即可秒级回滚:

```bash
# 构建前先备份(部署脚本可加)
cp -a /var/www/data-market-qa-frontend /var/www/data-market-qa-frontend.bak.$(date +%s)

# 回滚:把备份换回去
rm -rf /var/www/data-market-qa-frontend
mv /var/www/data-market-qa-frontend.bak.<时间戳> /var/www/data-market-qa-frontend
```

---

## 七、变更记录

> 改部署相关务必追加一条,**最新的写最上面**。

### 2026-05-24
- 后端新增可选 env:`CDN_BASE_URL`(原本硬编码在代码里,现在可配)。不配置完全等价于历史行为
- 前端新增可选 env:`NUXT_PUBLIC_HCAPTCHA_SITE_KEY`(原本硬编码在模板里)。不配置维持原 sitekey
- 后端 `/api/admin/tasks` 响应体新增 `status_count: {online, offline}` 字段(向后兼容,旧客户端忽略即可)
- manager_web `views/product/index.vue` 列表逻辑重构:`size` 参数不再"超抓 3 倍",每次精确请求 `pageSize` 条。后端无感知,但若有外部直接调用 admin 接口的程序,行为没变只是参数取值范围更紧
- **不影响部署**:hCaptcha 后端校验、CORS 白名单两项讨论后用户决定**不做**,部署流程零变化

### 2026-05-22
- 初次落定项目结构;`DataMarketFrontend` 从 `FastUMI_Home` 迁入,Nitro server 全部废弃,改 SSG + 反代

---

## 八、常见故障 / 对接点

### Q1:商城页面打开商品列表为空,但后端 `/api/tasks` 直接 curl 有数据
- `NUXT_PUBLIC_API_BASE_URL` 配错(应该留空让 nginx 反代)
- 浏览器控制台看是否报跨域 / 404

### Q2:后台管理(manager_web)切 tab 卡顿
- 检查 nginx `/data-market-api/` 反代规则;5xx 通常是 SQLite 锁
- 高并发上下架请把 SQLite 切 Postgres(规划在 OPTIMIZATION_PLAN §3 但尚未做)

### Q3:浏览器询价单提交失败
- hCaptcha sitekey 与生产域名不匹配 → 控制台报 "Invalid site key"
- 当前**后端没有 hCaptcha secret 校验**(用户决定保持现状),只要前端 hCaptcha widget 验证通过就放行

### Q4:本项目后端 API 改了入参/响应,要不要通知 manager_web
- 要。本项目和 manager_web 共用 `/api/admin/*` 接口
- 改了之后:在 OPTIMIZATION_PLAN.md 记录、在 manager_web 仓库提对应 PR、在本文档第七节追加变更记录

---

## 附:常用命令清单

```bash
# 看后端日志
docker compose -f docker-compose.qa.yml logs -f --tail=200 lumos_fastumi_data_market-app

# 进容器看 sqlite
docker compose -f docker-compose.qa.yml exec lumos_fastumi_data_market-app sqlite3 /code/data/database.sqlite

# 重启 nginx(配置无误前提下 reload 即可,不要 restart)
nginx -t && systemctl reload nginx

# 备份 sqlite(改 schema 前必做)
cp /var/www/data-market-test/data/database.sqlite /var/www/data-market-test/data/database.sqlite.bak.$(date +%Y%m%d-%H%M%S)
```
