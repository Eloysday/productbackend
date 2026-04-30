# 阿里云服务器部署指南

本项目当前技术栈：

- Python 3.10
- FastAPI
- SQLAlchemy
- SQLite
- Docker

目标：

- 部署到阿里云 ECS
- 生产环境监听 `8000` 端口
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
  - `8000`：只在你需要直连调试时放行，正常线上可不对公网开放

### 域名

- 一个已备案域名
- 域名 DNS 解析到 ECS 公网 IP

### 本地准备

- 你当前项目代码
- 如果要保留现有业务数据，需要准备现有 SQLite 文件
  - 当前仓库默认文件是 `fastapi.db`

## 2. 服务器基础环境安装

登录服务器：

```bash
ssh root@你的服务器公网IP
```

安装基础依赖：

```bash
apt update
apt install -y nginx git curl unzip docker docker-compose
```

安装 Python 3.10：

```bash
apt install -y python3.10 python3.10-venv python3-pip
python3.10 --version
pip3 --version
```

## 3. 部署目录规划

建议使用下面的目录：

```bash
/var/www/fastumi-api
├── rebuildapp
├── data
│   └── fastapi.db
```

创建目录：

```bash
mkdir -p /var/www/fastumi-api/rebuildapp
mkdir -p /var/www/fastumi-api/data
```

## 4. 上传代码到服务器

方式一：服务器直接拉代码

```bash
cd /var/www/fastumi-api
git clone 你的仓库地址 rebuildapp
```

方式二：本地打包后上传

```bash
scp -r ./rebuildapp root@你的服务器IP:/var/www/fastumi-api
```

## 5. 配置生产环境变量

本项目当前依赖以下环境变量：

- `DATABASE_URL`

建议新建生产环境文件 `.env`：

```env
DATABASE_URL=sqlite:///./data/fastapi.db
```

## 6. 数据库怎么迁移

本项目现在的数据库方案是：

- SQLAlchemy 模型在 `app/db/models.py`
- 数据库类型是 `SQLite`

### 情况 A：把你本地已有数据迁移到服务器

如果你本地已经有正式数据，最稳妥的方式是直接复制 SQLite 文件。

本地数据库通常在：

```bash
fastapi.db
```

上传到服务器：

```bash
mkdir -p /var/www/fastumi-api/data
scp ./fastapi.db root@你的服务器IP:/var/www/fastumi-api/data/fastapi.db
```

上传后检查权限：

```bash
chown -R root:root /var/www/fastumi-api
chmod -R 755 /var/www/fastumi-api
chmod 644 /var/www/fastumi-api/data/fastapi.db
```

### 情况 B：服务器全新初始化一份空库

如果服务器上没有旧数据，可以直接根据 SQLAlchemy 模型创建表结构：

```bash
cd /var/www/fastumi-api/rebuildapp
export DATABASE_URL="sqlite:///./data/fastapi.db"
python -c "from app.db.models import Base; from app.db.session import engine; Base.metadata.create_all(bind=engine)"
```

### 后续如果数据库 schema 有变更

每次调整 SQLAlchemy 模型后，建议谨慎执行：

```bash
python -c "from app.db.models import Base; from app.db.session import engine; Base.metadata.create_all(bind=engine)"
```

## 7. 使用 Docker 构建并启动

本项目已经提供了 Docker 配置文件：

- `Dockerfile`
- `docker-compose.yml`

启动命令：

```bash
cd /var/www/fastumi-api/rebuildapp
docker-compose up -d
```

查看状态：

```bash
docker-compose ps
docker-compose logs -f
```

验证服务是否监听在 `8000`：

```bash
ss -lntp | grep 8000
curl http://127.0.0.1:8000
```

## 8. 配置 Nginx 反向代理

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
        proxy_pass http://127.0.0.1:8000;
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

## 9. 配置 HTTPS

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

## 10. 上线后的检查项

检查服务：

```bash
docker-compose logs
curl -I http://127.0.0.1:8000
curl -I https://your-domain.com
```

重点检查：

- 首页是否能正常打开
- API 文档是否能访问
- 数据列表接口是否正常
- SQLite 文件是否可读写
- Nginx 反代后静态资源是否正常

## 11. 后续发布流程

每次发版建议按这个顺序：

```bash
cd /var/www/fastumi-api/rebuildapp
git pull
docker-compose down
docker-compose build
docker-compose up -d
```

如果数据库 schema 有变化：

- 先备份旧库
- 再执行数据库迁移命令

备份示例：

```bash
cp /var/www/fastumi-api/data/fastapi.db /var/www/fastumi-api/data/fastapi.db.bak-$(date +%F-%H%M%S)
```

## 12. 备份建议

至少备份以下内容：

- `data/fastapi.db`
- `.env`
- Nginx 配置
- 域名和证书信息

最关键的是数据库文件：

```bash
tar -czf /root/fastumi-db-backup-$(date +%F).tar.gz /var/www/fastumi-api/data/fastapi.db
```

## 13. 你这个项目当前需要注意的点

### 端口

项目目标端口是 `8000`，Docker 配置已经显式设置为 `8000`。

### 数据库

当前是 `SQLite`，适合轻量部署，但有几个限制：

- 不适合高并发写入
- 不适合多实例横向扩容
- 备份和迁移依赖单文件管理

如果后续业务量上来，建议迁移到 MySQL 或 PostgreSQL。

### Docker 容器

使用 Docker 部署有以下优势：

- 环境隔离
- 便于版本管理
- 便于横向扩容

## 14. 一套最短可执行命令

如果你是全新服务器、全新数据库，最短流程如下：

```bash
apt update
apt install -y nginx git curl unzip docker docker-compose
cd /var/www/fastumi-api
git clone 你的仓库地址 rebuildapp
cd rebuildapp
mkdir -p data
export DATABASE_URL="sqlite:///./data/fastapi.db"
docker-compose up -d
```
