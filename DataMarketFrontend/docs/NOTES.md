## 部署准备

1. 服务器上生成项目的ssh密钥
   `ssh-keygen -t ed25519 -C "data-market"`

2. 复制密钥
   `cat ~/.ssh/id_ed25519.pub`

3. 添加到项目Deploy keys里

4. 拷贝项目到 `var/www/`下
   `git clone xxxx`

## 环境准备

- 装`node`

- 装`npm`

- 装`pm2`

- 装`ngnix`

- 装`pnmp`

- `.env` 配置数据库路径 - 用作于编译打包识别
  `DATABASE_URL="file:/var/www/data-market-prod/data/database.sqlite"`

- 拷贝火山云服务上的数据库`/var/www/fastumipro-nuxt/data/database.sqlite` 到`/data-market-prod/data/`

- 上传 `data-market-prod_deploy.sh`更新部署脚本到 `/var/www/`底下

- 开权限 `chmod +x /var/www/data-market-prod_deploy.sh`

## 编译启动

```
./data-market-prod_deploy.sh
```

## 项目介绍 (有用的代码文件，未提到的都是废弃或者项目原本自带的文件)

- 前端`app`路径底下

components 文件夹下有用的文件

- `BackToTop.vue`
- `FloatingContact.vue`
- `LanguageSwitcher.vue`
- `data-market` 文件夹下的

composables

- `useApi.ts` 封装请求的

layouts

- `data-market.vue`

pages

- `index.vue`
- `index_bak.vue` 本次迁移版本备份

- 数据库

prsima

- `schema.prsima` ORM的自定义

- 后端服务

api

- `admin` 涉及中台管理的相关Controller
- `inquiries` 涉及数据商城订单相关Controller
- `tasks` 涉及数据商城商品任务相关Controller
- `inject_tasks.get` 商品同步字段接口（临时）

plugins

- `database.ts` 数据库初始化

services

- `inquiry.service.ts` 订单相关的业务逻辑
- `task.service.ts` 商品任务相关的业务逻辑
