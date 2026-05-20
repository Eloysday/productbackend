# 阿里云服务器部署指南

本项目当前技术栈：

- Nuxt 4 SSR
- Node.js 20
- Prisma
- SQLite
- PM2

目标：

- 部署到阿里云 ECS
- 生产环境监听 `5001` 端口
- 使用 Nginx 做反向代理
- 数据库继续使用 SQLite

## 1. 你需要提前准备什么

### 服务器

- 一台阿里云 ECS
- 推荐系统：`Ubuntu 22.04 LTS`
- 建议配置：`2C2G` 起步
- 安全组放行：
  - `22`：SSH
  - `80`：HTTP
  - `443`：HTTPS
  - `5001`：只在你需要直连调试时放行，正常线上可不对公网开放

### 域名

- 一个已备案域名
- 域名 DNS 解析到 ECS 公网 IP

### 本地准备

- 你当前项目代码
- 如果要保留现有业务数据，需要准备现有 SQLite 文件
  - 当前仓库本地默认文件是 `data/database.sqlite`

## 2. 服务器基础环境安装

登录服务器：

```bash
ssh root@你的服务器公网IP
```

安装基础依赖：

```bash
apt update
apt install -y nginx git curl unzip
```

安装 Node.js 20：

```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt install -y nodejs
node -v
npm -v
```

安装 pnpm 和 pm2：

```bash
npm install -g pnpm pm2
pnpm -v
pm2 -v
```

## 3. 部署目录规划

建议使用下面的目录：

```bash
/var/www/fastumipro-nuxt
├── current
├── shared
│   └── data
│       └── database.sqlite
```

创建目录：

```bash
mkdir -p /var/www/fastumipro-nuxt/current
mkdir -p /var/www/fastumipro-nuxt/shared/data
```

如果你习惯更简单的结构，也可以直接使用：

```bash
/var/www/fastumipro-nuxt
├── .output
├── data
├── app
├── server
├── prisma
└── ecosystem.config.cjs
```

本文后续按这个简单结构说明。

## 4. 上传代码到服务器

方式一：服务器直接拉代码

```bash
cd /var/www
git clone 你的仓库地址 fastumipro-nuxt
cd /var/www/fastumipro-nuxt
```

方式二：本地打包后上传

```bash
scp -r ./FastUMI_Home root@你的服务器IP:/var/www/fastumipro-nuxt
```

## 5. 安装项目依赖

```bash
cd /var/www/fastumipro-nuxt
pnpm install --frozen-lockfile
```

如果服务器上没有 lock 文件对应环境，也可以先用：

```bash
pnpm install
```

## 6. 配置生产环境变量

本项目当前至少依赖以下环境变量：

- `DATABASE_URL`
- `NUXT_PUBLIC_IMAGE_BASE_URL`
- `NUXT_PUBLIC_APP_ENV`
- `PORT`
- `HOST`

建议新建生产环境文件 `.env.production`：

```env
HOST=0.0.0.0
PORT=5001
NUXT_PUBLIC_APP_ENV=production
DATABASE_URL="file:/var/www/fastumipro-nuxt/data/database.sqlite"
NUXT_PUBLIC_IMAGE_BASE_URL="https://data-market-qa.tos-cn-beijing.volces.com/"
```

说明：

- `DATABASE_URL` 对 SQLite 必须写成绝对路径
- 这个项目的 PM2 配置已经补上了 `PORT=5001`
- 如果你未来切到 OSS/CDN，只需要调整 `NUXT_PUBLIC_IMAGE_BASE_URL`

## 7. 数据库怎么迁移

本项目现在的数据库方案是：

- Prisma schema 在 [prisma/schema.prisma](/D:/project/FastUMI_Home/prisma/schema.prisma)
- 数据库类型是 `SQLite`
- 仓库里目前没有 `prisma/migrations` 目录

这意味着当前生产部署不能走标准的 `prisma migrate deploy` 流程，而是分成两种情况。

### 情况 A：把你本地已有数据迁移到服务器

如果你本地已经有正式数据，最稳妥的方式是直接复制 SQLite 文件。

本地数据库通常在：

```bash
data/database.sqlite
```

上传到服务器：

```bash
mkdir -p /var/www/fastumipro-nuxt/data
scp ./data/database.sqlite root@你的服务器IP:/var/www/fastumipro-nuxt/data/database.sqlite
```

上传后检查权限：

```bash
chown -R root:root /var/www/fastumipro-nuxt
chmod -R 755 /var/www/fastumipro-nuxt
chmod 644 /var/www/fastumipro-nuxt/data/database.sqlite
```

如果你后面打算用非 root 用户运行 PM2，需要把数据库文件所有权给运行用户。

### 情况 B：服务器全新初始化一份空库

如果服务器上没有旧数据，可以直接根据 Prisma schema 创建表结构：

```bash
cd /var/www/fastumipro-nuxt
mkdir -p data
export DATABASE_URL="file:/var/www/fastumipro-nuxt/data/database.sqlite"
npx prisma generate
npx prisma db push
```

执行完成后会创建表结构。

本项目启动时会自动检查 `admins` 表，如果没有管理员，会创建默认账号：

- 用户名：`admin`
- 密码：`admin123`

相关逻辑在 [server/plugins/database.ts](/D:/project/FastUMI_Home/server/plugins/database.ts)。

### 后续如果数据库 schema 有变更

因为你当前仓库还没有正式 migration 文件，建议从现在开始改成标准流程：

本地开发机执行：

```bash
npx prisma migrate dev --name init
```

以后每次改 schema：

```bash
npx prisma migrate dev --name 变更名称
```

提交代码时把 `prisma/migrations` 一起提交到仓库。

以后在生产服务器执行：

```bash
npx prisma migrate deploy
```

如果你暂时不想切换到 migration 模式，那么每次 schema 调整后只能谨慎执行：

```bash
npx prisma db push
```

但要注意：`db push` 更适合开发或简单场景，不如 migration 可审计。

## 8. 构建生产版本

```bash
cd /var/www/fastumipro-nuxt
pnpm build
```

构建产物会在：

```bash
.output/
```

## 9. 使用 PM2 以 5001 端口启动

本项目已经提供了 PM2 配置文件：

- [ecosystem.config.cjs](/D:/project/FastUMI_Home/ecosystem.config.cjs)

其中生产实例名为：

```bash
data-market-prod
```

启动命令：

```bash
cd /var/www/fastumipro-nuxt
pm2 start ecosystem.config.cjs --only data-market-prod
```

查看状态：

```bash
pm2 status
pm2 logs data-market-prod
```

保存 PM2 进程：

```bash
pm2 save
pm2 startup
```

验证服务是否监听在 `5001`：

```bash
ss -lntp | grep 5001
curl http://127.0.0.1:5001
```

## 10. 配置 Nginx 反向代理

新建配置文件：

```bash
vim /etc/nginx/sites-available/fastumi.conf
```

写入：

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    client_max_body_size 50m;

    location / {
        proxy_pass http://127.0.0.1:5001;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 60s;
    }
}
```

启用配置：

```bash
ln -s /etc/nginx/sites-available/fastumi.conf /etc/nginx/sites-enabled/fastumi.conf
nginx -t
systemctl restart nginx
```

## 11. 配置 HTTPS

安装 Certbot：

```bash
apt install -y certbot python3-certbot-nginx
```

申请证书：

```bash
certbot --nginx -d your-domain.com -d www.your-domain.com
```

自动续期检查：

```bash
systemctl status certbot.timer
```

## 12. 上线后的检查项

检查服务：

```bash
pm2 logs data-market-prod --lines 100
curl -I http://127.0.0.1:5001
curl -I https://your-domain.com
```

重点检查：

- 首页是否能正常打开
- 管理后台是否能登录
- 数据列表接口是否正常
- SQLite 文件是否可读写
- Nginx 反代后静态资源是否正常

## 13. 后续发布流程

每次发版建议按这个顺序：

```bash
cd /var/www/fastumipro-nuxt
git pull
pnpm install
npx prisma generate
pnpm build
pm2 restart data-market-prod
```

如果 schema 有变化：

标准 migration 流程：

```bash
npx prisma migrate deploy
```

当前仓库沿用 SQLite 文件迁移流程时：

- 先备份旧库
- 再执行 `npx prisma db push`

备份示例：

```bash
cp /var/www/fastumipro-nuxt/data/database.sqlite /var/www/fastumipro-nuxt/data/database.sqlite.bak-$(date +%F-%H%M%S)
```

## 14. 备份建议

至少备份以下内容：

- `data/database.sqlite`
- `.env.production`
- Nginx 配置
- 域名和证书信息

最关键的是数据库文件：

```bash
tar -czf /root/fastumi-db-backup-$(date +%F).tar.gz /var/www/fastumipro-nuxt/data/database.sqlite
```

## 15. 你这个项目当前需要注意的点

### 端口

项目目标端口是 `5001`，现在 PM2 配置已经显式补上 `PORT=5001`，这样比只写 `port: 5001` 更可靠。

### 数据库

当前是 `SQLite`，适合轻量部署，但有几个限制：

- 不适合高并发写入
- 不适合多实例横向扩容
- 备份和迁移依赖单文件管理

如果后续业务量上来，建议迁移到 MySQL 或 PostgreSQL。

### 迁移机制

当前仓库没有 Prisma migrations，生产库变更审计能力偏弱。建议你尽快补齐 migration 流程。

## 16. 一套最短可执行命令

如果你是全新服务器、全新数据库，最短流程如下：

```bash
apt update
apt install -y nginx git curl unzip
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt install -y nodejs
npm install -g pnpm pm2
cd /var/www
git clone 你的仓库地址 fastumipro-nuxt
cd /var/www/fastumipro-nuxt
pnpm install
mkdir -p data
export DATABASE_URL="file:/var/www/fastumipro-nuxt/data/database.sqlite"
npx prisma generate
npx prisma db push
pnpm build
pm2 start ecosystem.config.cjs --only data-market-prod
```
