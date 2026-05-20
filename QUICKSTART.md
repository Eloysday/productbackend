# 快速启动

## 前置条件

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) 或 [Rancher Desktop](https://rancherdesktop.io/)

## 第一次启动

**1. 准备后端环境变量**

```bash
echo "DATABASE_URL=sqlite:////code/data/database.sqlite" > DataMarketBackend/.env
```

**2. 准备数据库文件**

将 `database.sqlite` 放到：

```
DataMarketBackend/data/database.sqlite
```

**3. 启动服务**

```bash
docker compose -f docker-compose.dev.yml up -d
```

> 首次启动前端会执行 `pnpm install`，需要等待 1~2 分钟。

## 日常启动 / 停止

在 Git Bash 或 WSL 中运行：

```bash
sh dev.sh
```

服务就绪后会打印访问地址，**按 Ctrl+C 停止所有服务**。

---

或者手动操作：

```bash
# 启动（后台）
docker compose -f docker-compose.dev.yml up -d

# 停止
docker compose -f docker-compose.dev.yml down
```

## 访问地址

| 服务 | 地址 |
|------|------|
| 前端 | http://localhost:3000 |
| 后端 API | http://localhost:8006 |
| Swagger 文档 | http://localhost:8006/docs |

## 查看日志

```bash
# 所有服务
docker compose -f docker-compose.dev.yml logs -f

# 仅前端
docker compose -f docker-compose.dev.yml logs -f frontend-dev

# 仅后端
docker compose -f docker-compose.dev.yml logs -f fastapi-app
```

## 更新数据库

替换 `DataMarketBackend/data/database.sqlite` 后重启后端：

```bash
docker compose -f docker-compose.dev.yml restart fastapi-app
```
