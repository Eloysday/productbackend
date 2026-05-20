# FastUMI_Home SSR 到 SSG 改造方案

## 结论

当前项目是 Nuxt 4 全栈 SSR 单体：`app/` 负责页面，`server/api/` 负责接口，接口通过 Prisma 直接读写 SQLite。要改成 SSG，推荐拆成两个部署单元：

- 静态前端：使用 `pnpm generate` 生成 `.output/public`，部署到 CDN、Nginx 静态目录、对象存储或静态站点平台。
- 外部 API：保留当前 `server/api`、`server/services`、`prisma` 作为独立后端服务，部署到 `https://api.xxx.com` 或 Nginx 的 `/api` 反向代理。

注意：SSG 不是把 `ssr` 改成 `false`。`ssr: true` 仍然需要保留，用于构建阶段预渲染 HTML；最终通过 `nuxt generate` 输出静态文件。

## 当前项目现状

### 技术与构建

- `package.json` 已有 `generate` 脚本：`nuxt generate`。
- `nuxt.config.ts` 当前为 `ssr: true`，但 `nitro.prerender` 被注释。
- 页面路由只有三个：
  - `/`：数据商城首页，布局为 `data-market`。
  - `/admin/login`：后台登录页。
  - `/admin`：后台首页，使用 `admin-auth` 客户端中间件。
- 服务端接口集中在 `server/api`，使用 Prisma + SQLite。
- PM2 当前运行的是 `.output/server/index.mjs`，属于 SSR 服务端部署方式。

### 前端对同源 API 的依赖

需要改造的同源请求点：

| 文件 | 当前调用 | 用途 | SSG 后处理 |
| --- | --- | --- | --- |
| `app/pages/index.vue` | `useFetch('/api/tasks')` | 首页商品列表 | 改为外部 API；可选择构建时预取或浏览器运行时取数 |
| `app/pages/index.vue` | `$fetch('/api/inquiries', { method: 'POST' })` | 提交询价 | 必须走外部 API |
| `app/components/data-market/TaskDetailModal.vue` | `$fetch('/api/tasks/:id/views')` | 浏览量读取/递增 | 必须走外部 API，或改为前端展示估算值 |
| `app/composables/useAuth.ts` | `/api/auth/login/logout/verify` | 后台登录鉴权 | 必须走外部 API |
| `app/composables/useApi.ts` | `useFetch(url)` / `$fetch(url)` | 通用 API 封装 | 统一加 `baseURL` |

### 服务端接口分类

| 接口 | 是否需要外部化 | 说明 |
| --- | --- | --- |
| `GET /api/tasks` | 需要 | 首页商品数据来源；SSG 构建时也可能调用 |
| `GET /api/tasks/filter` | 需要 | 当前首页分类实际由商品列表计算，但接口可保留 |
| `GET /api/tasks/latest-publish` | 可选 | 当前首页代码里是注释状态 |
| `GET/POST /api/tasks/:id/views` | 需要 | 静态站点不能直接写数据库 |
| `POST /api/inquiries` | 需要 | 询价表单入库 |
| `POST/GET /api/auth/*` | 需要 | 后台登录鉴权 |
| `GET/POST/PATCH /api/admin/*` | 需要 | 后台管理能力 |
| `GET/PATCH /api/inquiries/*` | 需要 | 后台订单管理能力 |

## 目标架构

```text
Browser
  |
  | 访问静态 HTML/CSS/JS
  v
Static Hosting / CDN
  - .output/public
  - /, /admin/login, /admin

Browser
  |
  | XHR/fetch: https://api.example.com/api/*
  v
API Server
  - 当前 Nuxt/Nitro server/api
  - Prisma
  - SQLite 或后续数据库
```

推荐先保持后端代码不大拆，只把它作为外部 API 服务部署。这样迁移成本最低，数据库模型、鉴权、订单逻辑、后台接口都能继续复用。

## 数据刷新策略

SSG 下首页商品列表有两种方案，需要按业务取舍。

### 方案 A：构建时预取商品数据

保留首页顶层 `await useFetch('/api/tasks')`，但加外部 `baseURL`。执行 `pnpm generate` 时，Nuxt 会在构建阶段请求外部 API，并把商品数据写入静态 payload。

优点：

- 首屏 HTML 有真实商品内容，SEO 和首屏速度最好。
- 静态站点运行时对 `GET /api/tasks` 依赖更小。

缺点：

- 商品上下架、库存、标签变更后，前端不会自动更新，需要重新执行 `pnpm generate` 并重新发布静态产物。
- 构建环境必须能访问外部 API。

适合：商品更新频率低，重视 SEO 和首屏展示。

### 方案 B：浏览器运行时取商品数据

把首页商品列表改成客户端请求，例如 `useFetch('/api/tasks', { server: false, lazy: true })` 或 `onMounted` 里请求外部 API。

优点：

- 商品数据实时性更好，后台改完即可生效。
- 静态前端不用因为商品变化重新发布。

缺点：

- 首屏 HTML 中没有商品卡片，SEO 弱一些。
- 首屏依赖接口响应。

适合：商品更新频率高，SEO 要求不强。

### 本项目建议

首页数据商城更像商品展示页，建议先用方案 A：构建时预取。上线后如果运营需要高频上下架，再把 `GET /api/tasks` 改为客户端运行时请求。

## 代码改造步骤

### 1. 增加外部 API 基地址

在 `nuxt.config.ts` 的 `runtimeConfig.public` 增加：

```ts
runtimeConfig: {
  public: {
    appEnv: process.env.NUXT_PUBLIC_APP_ENV || 'development',
    imageBaseUrl:
      process.env.NUXT_PUBLIC_IMAGE_BASE_URL ||
      'https://data-market-qa.tos-cn-beijing.volces.com/',
    apiBaseUrl: process.env.NUXT_PUBLIC_API_BASE_URL || '',
  },
},
```

约定：

- 本地全栈开发：`NUXT_PUBLIC_API_BASE_URL=''`，继续走同源 `/api`。
- SSG 构建/生产：`NUXT_PUBLIC_API_BASE_URL='https://api.example.com'`。

`.env.example` 增加：

```bash
NUXT_PUBLIC_API_BASE_URL="http://localhost:3000"
```

生产构建时替换为真实 API 域名。

### 2. 统一封装 API baseURL

建议新增 `app/composables/useApiBase.ts`：

```ts
export function useApiBase() {
  const config = useRuntimeConfig()
  return config.public.apiBaseUrl || ''
}
```

然后改造 `app/composables/useApi.ts`：

```ts
export function useApi<T = any>(url: string, options?: UseFetchOptions<ApiResponse<T>>) {
  const { token } = useAuth()
  const apiBaseUrl = useApiBase()

  const defaultOptions: UseFetchOptions<ApiResponse<T>> = {
    baseURL: apiBaseUrl,
    headers: {
      ...(token.value ? { Authorization: `Bearer ${token.value}` } : {}),
    },
    onResponse({ response }) {
      if (response._data?.code !== 0) {
        console.error('API Error:', response._data?.msg)
      }
    },
  }

  return useFetch(url, { ...defaultOptions, ...options })
}
```

`apiPost`、`apiPut`、`apiDelete` 同样给 `$fetch` 增加 `baseURL: apiBaseUrl`。

### 3. 改造首页商品列表请求

`app/pages/index.vue` 当前：

```ts
const { data: allTasks } = await useFetch('/api/tasks', {
  transform: (res: any) => {
    if (res && res.code === 0 && Array.isArray(res.data)) {
      return res.data
    }
    return []
  },
})
```

改成：

```ts
const apiBaseUrl = useApiBase()

const { data: allTasks } = await useFetch('/api/tasks', {
  baseURL: apiBaseUrl,
  transform: (res: any) => {
    if (res && res.code === 0 && Array.isArray(res.data)) {
      return res.data
    }
    return []
  },
  default: () => [],
})
```

如果选择“浏览器运行时取数”，再加：

```ts
server: false,
lazy: true,
```

### 4. 改造询价提交

`app/pages/index.vue` 的 `$fetch('/api/inquiries')` 改为：

```ts
const apiBaseUrl = useApiBase()

await $fetch('/api/inquiries', {
  baseURL: apiBaseUrl,
  method: 'POST',
  body: inquires_ayload,
})
```

同时建议后端 `POST /api/inquiries` 校验 hCaptcha token。当前前端只校验 token 是否存在，静态化后更应该在外部 API 服务端做二次校验，否则可以被绕过。

### 5. 改造浏览量接口

`app/components/data-market/TaskDetailModal.vue` 中两处 `$fetch` 增加 `baseURL`：

```ts
const apiBaseUrl = useApiBase()
const data = await $fetch(`/api/tasks/${taskId}/views`, { baseURL: apiBaseUrl })

await $fetch(`/api/tasks/${taskId}/views`, {
  baseURL: apiBaseUrl,
  method: 'POST',
})
```

如果不希望静态页打开详情时频繁写数据库，可以取消 `POST views`，只展示 `getDisplayViews(task.id)` 的前端估算值。

### 6. 改造后台登录鉴权

`app/composables/useAuth.ts` 里的所有 `$fetch('/api/auth/...')` 增加 `baseURL`：

```ts
const apiBaseUrl = useApiBase()

await $fetch('/api/auth/login', {
  baseURL: apiBaseUrl,
  method: 'POST',
  body: { username, password },
})
```

`logout`、`verify` 同理。

后台管理相关接口如果后续由页面调用，统一通过 `useApi` / `apiPost` / `apiPut` / `apiDelete`，不要在组件里直接写同源 `/api`。

### 7. 配置预渲染路由

`nuxt.config.ts` 增加：

```ts
nitro: {
  prerender: {
    crawlLinks: true,
    routes: ['/', '/admin', '/admin/login'],
  },
},
```

说明：

- `/` 必须预渲染。
- `/admin/login` 和 `/admin` 如果仍放在静态前端里，需要预渲染，否则静态服务器直接访问这些路径可能 404。
- 后台页本质是登录后的客户端应用，SSG 只负责输出入口 HTML，数据仍从外部 API 获取。

### 8. 静态站点路由回退

如果部署到 Nginx，静态站点需要 history fallback：

```nginx
location / {
  root /var/www/data-market-static;
  try_files $uri $uri/ /index.html;
}
```

如果 `/admin/login`、`/admin` 都已生成独立 HTML，直接访问通常可用；但保留 fallback 可以避免未来新增前端路由后 404。

### 9. 外部 API 服务部署

最小改造方案：继续用当前 Nuxt/Nitro 服务作为 API Server。

构建并部署：

```bash
pnpm build
node .output/server/index.mjs
```

环境变量：

```bash
HOST=0.0.0.0
PORT=5001
DATABASE_URL="file:/var/www/data-market-api/data/database.sqlite"
NUXT_PUBLIC_IMAGE_BASE_URL="https://data-market-qa.tos-cn-beijing.volces.com/"
JWT_SECRET="生产随机长密钥"
```

Nginx 可把 API 暴露成独立域名：

```nginx
server {
  server_name api.example.com;

  location / {
    proxy_pass http://127.0.0.1:5001;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
```

也可以同域名反代 `/api`：

```nginx
location /api/ {
  proxy_pass http://127.0.0.1:5001/api/;
}
```

如果静态前端和 API 不同域，API 服务必须开启 CORS，允许静态站点域名访问，并允许 `Authorization` 请求头。

## 构建与发布流程

### 本地验证

1. 启动 API 服务：

```bash
pnpm dev
```

2. 另开环境执行静态生成：

```bash
NUXT_PUBLIC_API_BASE_URL=http://localhost:3000 pnpm generate
```

Windows PowerShell：

```powershell
$env:NUXT_PUBLIC_API_BASE_URL='http://localhost:3000'
pnpm generate
```

3. 预览静态产物：

```bash
npx serve .output/public
```

或部署 `.output/public` 到 Nginx 静态目录。

### 生产发布

1. 部署 API Server，确认以下接口可访问：
   - `GET https://api.example.com/api/tasks`
   - `POST https://api.example.com/api/inquiries`
   - `POST https://api.example.com/api/auth/login`
2. 构建静态前端：

```bash
NUXT_PUBLIC_API_BASE_URL=https://api.example.com pnpm generate
```

3. 发布 `.output/public`。
4. 静态前端发版后，打开浏览器检查：
   - 首页商品卡片正常渲染。
   - 图片使用 `NUXT_PUBLIC_IMAGE_BASE_URL` 拼接后能访问。
   - 询价提交成功入库。
   - 详情弹窗浏览量接口正常。
   - `/admin/login` 可以登录，`/admin` 刷新不 404。

## 关键风险与处理

### 1. 构建时数据会过期

如果首页采用构建时预取，商品上下架后必须重新生成静态产物。可以在后台上下架成功后触发 CI/CD webhook，自动执行 `pnpm generate` 并发布。

### 2. 跨域与鉴权

静态前端和 API 不同域时，API 必须正确返回 CORS 头：

- `Access-Control-Allow-Origin: https://www.example.com`
- `Access-Control-Allow-Headers: Authorization, Content-Type`
- `Access-Control-Allow-Methods: GET,POST,PATCH,PUT,DELETE,OPTIONS`

后台登录目前使用 `localStorage` 保存 JWT，跨域 API 请求时继续通过 `Authorization: Bearer ...` 传递，不需要 cookie。

### 3. SQLite 单文件部署

API Server 仍读写 SQLite。单机部署可以继续用；如果将来 API 多实例部署，SQLite 会成为瓶颈，需要迁移到 PostgreSQL/MySQL。

### 4. 服务端插件

`server/plugins/database.ts` 会在 API Server 启动时初始化默认管理员。SSG 前端没有运行 Nitro 服务端，所以这段逻辑只会在外部 API 服务上执行。

### 5. hCaptcha 安全

当前前端只检查 `hcaptchaToken` 是否存在。SSG 后前端代码完全公开，必须在 `POST /api/inquiries` 里用 hCaptcha secret 调官方验证接口，再决定是否入库。

### 6. 管理后台是否应静态化

后台页面可以作为静态入口存在，但它不是“静态数据页面”。登录、鉴权、订单管理、商品管理都必须依赖外部 API。更稳妥的部署方式是：

- 官网/商城首页：SSG 静态部署。
- 后台：可以继续由 API Server 的 Nuxt 页面提供，或保留在静态前端中但所有接口外部化。

如果后台功能会持续扩展，建议最终把后台改成纯 CSR 管理端，减少预渲染带来的误解。

## 推荐落地顺序

1. 增加 `NUXT_PUBLIC_API_BASE_URL` 和 `useApiBase`。
2. 改造所有 `/api/*` 前端调用，统一支持外部 `baseURL`。
3. 配置 `nitro.prerender.routes`。
4. 本地启动 API，再用 `NUXT_PUBLIC_API_BASE_URL=http://localhost:3000 pnpm generate` 验证。
5. 部署 API Server 到独立域名，配置 CORS。
6. 用生产 API 域名执行 `pnpm generate`，发布 `.output/public`。
7. 视数据实时性需求，决定首页商品列表继续构建时预取，还是改成浏览器运行时取数。

## 验收清单

- `pnpm generate` 能成功执行，并输出 `.output/public`。
- 直接打开 `/` 能看到商品列表。
- 直接刷新 `/admin/login` 和 `/admin` 不出现 404。
- 浏览器 Network 中所有 `/api/*` 请求都指向外部 API 域名或预期的 Nginx 反向代理路径。
- 询价提交后，`data_market_inquiries` 表有新记录。
- 登录后台后，`Authorization` 请求头正常携带 JWT。
- 商品图片完整显示，没有因为 `imageBaseUrl` 配置丢失而变成相对路径。
- API Server 日志无 CORS、Prisma、JWT_SECRET 相关错误。
