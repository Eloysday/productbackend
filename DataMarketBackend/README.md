# Data Market Backend

### 一、后端配置修改

#### 1. **数据库配置**（`.env` 文件）

```bash
# 开发环境（SQLite）
DATABASE_URL=sqlite:///./fastapi.db

# 生产环境（MySQL/PostgreSQL）
DATABASE_URL=mysql+pymysql://username:password@hostname:3306/database_name
# 或
DATABASE_URL=postgresql://username:password@hostname:5432/database_name
```

#### 2. **CORS 配置**（`app/main.py`）

```python
# 开发环境
allow_origins=["*"]

# 生产环境（改为具体域名）
allow_origins=["https://your-domain.com", "https://www.your-domain.com"]
```

#### 3. **端口与服务配置**

- **Docker 端口映射**：确保容器端口 `8000` 映射到宿主机端口（如 `80` 或 `443`）
- **Nginx 反向代理**（推荐）：

```nginx
server {
    listen 80;
    server_name your-domain.com;
  
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### 4. **HTTPS 配置**

- 使用 **Let's Encrypt** 配置 SSL 证书
- 在 Nginx 中配置 HTTPS 重定向

#### 5. **日志与监控**

- 配置日志持久化（输出到文件而非控制台）
- 添加健康检查端点
- 配置 Prometheus/Grafana 监控（可选）

---

### 二、前端配置修改

#### 1. **API 地址配置**（`.env.production`）

```bash
# 开发环境
VITE_DATA_MARKET_API_URL = "http://localhost:8001"

# 生产环境（改为服务器域名）
VITE_DATA_MARKET_API_URL = "https://api.your-domain.com"
```

#### 2. **构建命令**

```bash
# 开发构建
npm run dev

# 生产构建
npm run build
```

---

### 三、部署架构建议

```
用户请求 → Nginx（HTTPS、反向代理）→ FastAPI 容器 → 数据库
```

### 四、关键检查清单


| 检查项      | 开发环境 | 生产环境         |
| ----------- | -------- | ---------------- |
| 数据库类型  | SQLite   | MySQL/PostgreSQL |
| CORS 允许域 | `*`      | 具体域名         |
| 协议        | HTTP     | HTTPS            |
| 端口        | 8001     | 80/443           |
| 日志级别    | DEBUG    | INFO/WARN        |

### 五、安全建议

1. **环境变量加密**：敏感配置（如数据库密码）使用密钥管理服务
2. **防火墙配置**：只开放必要端口（80、443）
3. **定期备份**：数据库定期备份策略
4. **安全更新**：定期更新依赖包和系统补丁
