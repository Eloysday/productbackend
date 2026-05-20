# FastUMI Data Market

本仓库包含前后端两个独立工程，并在仓库根目录统一放置部署编排文件。

```text
.
├── DataMarketBackend      # FastAPI 后端
├── DataMarketFrontend     # 前端工程
├── deploy                 # 前端构建脚本、Nginx 配置
├── docker-compose.yml     # 生产环境
├── docker-compose.qa.yml  # QA 环境
└── docker-compose.dev.yml # 本地开发环境
```

## 生产环境

生产环境域名：

```text
https://data-market.lumosbot.tech
```

生产环境使用根目录 `docker-compose.yml`：

- 后端容器端口：`8008:8000`
- 前端构建产物目录：`/var/www/data-market-prod-frontend`
- 数据目录：`/var/www/data-market-prod/data`
- Nginx 配置：`deploy/data-market.lumosbot.tech.conf`
- 生产环境不开放 `/docs` 和 `/openapi.json`

首次部署：

```bash
cd /root/workspace/lumos_fastumi_data_market
mkdir -p /var/www/data-market-prod/data /var/www/data-market-prod-frontend

cat > DataMarketBackend/.env <<'EOF'
DATABASE_URL=sqlite:////var/www/data-market-prod/data/database.sqlite
EOF

docker compose up -d --build

cp deploy/data-market.lumosbot.tech.conf /etc/nginx/sites-available/data-market.lumosbot.tech.conf
ln -s /etc/nginx/sites-available/data-market.lumosbot.tech.conf /etc/nginx/sites-enabled/data-market.lumosbot.tech.conf
nginx -t
systemctl reload nginx
```

后续升级：

```bash
cd /root/workspace/lumos_fastumi_data_market
git pull
docker compose up -d --build
```

只重新发布前端：

```bash
docker compose run --rm frontend-build
```

## QA 环境

QA 环境域名：

```text
https://data-market-qa.lumosbot.tech
```

QA 环境使用根目录 `docker-compose.qa.yml`：

- 后端容器端口：`8007:8000`
- 前端构建产物目录：`/var/www/data-market-qa-frontend`
- 数据目录：`/var/www/data-market-test/data`
- Nginx 配置：`deploy/data-market-qa.lumosbot.tech.conf`
- QA 环境保留 `/docs` 和 `/openapi.json`，方便联调

首次部署：

```bash
cd /root/workspace/lumos_fastumi_data_market_qa
mkdir -p /var/www/data-market-test/data /var/www/data-market-qa-frontend

cat > DataMarketBackend/.env <<'EOF'
DATABASE_URL=sqlite:////var/www/data-market-test/data/database.sqlite
EOF

docker compose -f docker-compose.qa.yml up -d --build

cp deploy/data-market-qa.lumosbot.tech.conf /etc/nginx/sites-available/data-market-qa.lumosbot.tech.conf
ln -s /etc/nginx/sites-available/data-market-qa.lumosbot.tech.conf /etc/nginx/sites-enabled/data-market-qa.lumosbot.tech.conf
nginx -t
systemctl reload nginx
```

后续升级：

```bash
cd /root/workspace/lumos_fastumi_data_market_qa
git pull
docker compose -f docker-compose.qa.yml up -d --build
```

只重新发布前端：

```bash
docker compose -f docker-compose.qa.yml run --rm frontend-build
```

## 本地开发环境

本地开发使用根目录 `docker-compose.dev.yml`，一条命令同时启动前后端：

- 前端（Nuxt dev）：`http://localhost:3000`
- 后端（FastAPI）：`http://localhost:8006`，Swagger：`http://localhost:8006/docs`
- 后端开启 `uvicorn --reload`，修改代码自动热重载
- 前端用 pnpm 安装依赖并启动 `nuxt dev`

首次启动前准备后端环境变量：

```bash
cat > DataMarketBackend/.env <<'EOF'
DATABASE_URL=sqlite:////code/data/database.sqlite
EOF
```

dev 数据库持久化到宿主机：

```text
DataMarketBackend/data/database.sqlite
```

启动（后台）：

```bash
docker compose -f docker-compose.dev.yml up -d
```

查看日志：

```bash
docker compose -f docker-compose.dev.yml logs -f
```

仅查看某个服务的日志：

```bash
docker compose -f docker-compose.dev.yml logs -f frontend-dev
docker compose -f docker-compose.dev.yml logs -f fastapi-app
```

停止：

```bash
docker compose -f docker-compose.dev.yml down
```

## 前端构建逻辑

生产和 QA 都使用 `frontend-build` 这个一次性容器：

```yaml
image: m.daocloud.io/docker.io/library/node:20-bookworm-slim
pull_policy: missing
command: sh /usr/local/bin/build-frontend
```

它启动后执行 `deploy/build-frontend.sh`：

- 如果 `DataMarketFrontend/package.json` 存在：
  - 有 `package-lock.json` 时执行 `npm ci`
  - 否则执行 `npm install`
  - 然后执行 `npm run build`
  - 最后把 `dist` 发布到宿主机前端目录
- 如果没有 `package.json`：
  - 直接把当前静态文件发布到宿主机前端目录

脚本执行完成后，`frontend-build` 容器会正常退出。前端访问由宿主机 Nginx 提供。
