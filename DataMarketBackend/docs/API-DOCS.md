# FastUMI API 接口文档

所有接口统一响应格式：

```json
{ "code": 0, "msg": "操作成功", "data": ... }
```

`code` 为 `0` 表示成功，非 `0` 表示失败。

---

## 数据商城（前台）

### 1. 获取商品列表

**`GET /api/tasks`**

返回所有 `status=1`（上架）且 `demand_count >= 100` 的商品。

```json
{
  "code": 0,
  "msg": "操作成功",
  "data": [
    {
      "uid": "20260121H011_0",
      "id": "20260121H011",
      "name": "将方形毛巾折叠",
      "desc": ["左夹爪夹取毛巾左下角", "右夹爪夹取毛巾右下角"],
      "duration": 60,
      "operation_type": "two_hand",
      "demand_count": 610,
      "image": "https://data-market-qa.tos-cn-beijing.volces.com/20260121H011.png",
      "tags": ["双臂", "平动夹爪", "柔性物体操作"],
      "l1l2Ids": ["家庭生活/卫浴场景", "酒店服务/客房整理"],
      "status": 1,
      "operate_steps": [
        { "title": "识别与抓取", "desc": "左夹爪夹取毛巾左下角" },
        { "title": "牵拉与初折", "desc": "左右夹爪同时向下拉动" }
      ],
      "source_object_key": "product_videos/xxx.mp4"
    }
  ]
}
```

---

### 2. 获取筛选选项

**`GET /api/tasks/filter`**

返回分类树和标签列表，与管理员筛选接口（`/api/admin/tasks/filter`）返回格式相同。

---

### 3. 获取最新上架商品

**`GET /api/tasks/latest-publish`**

返回最近上架的 3 条商品。

```json
{
  "code": 0,
  "msg": "操作成功",
  "data": [
    {
      "id": "20260121H011",
      "name": "将方形毛巾折叠",
      "categoryPath": "家庭生活/卫浴场景",
      "publishedAt": "2026-01-21T10:00:00"
    }
  ]
}
```

---

### 4. 获取商品浏览量

**`GET /api/tasks/:id/views`**

`:id` 为商品 SKU。

```json
{ "code": 0, "msg": "操作成功", "data": 1250 }
```

---

### 5. 增加商品浏览量

**`POST /api/tasks/:id/views`**

`:id` 为商品 SKU，每次调用浏览量 +1。

```json
{ "code": 0, "msg": "操作成功", "data": 1251 }
```

---

## 询价订单

### 6. 提交询价订单

**`POST /api/inquiries`**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `company` | String | 是 | 公司名称 |
| `contact` | String | 是 | 联系手机号 / 微信 |
| `email` | String | 是 | 企业邮箱 |
| `industry` | String | 否 | 行业，默认 `"无"` |
| `service_type` | String | 否 | `"general"` / `"custom"`，默认 `"general"` |
| `is_labeled` | String | 否 | `"yes"` / `"no"`，默认 `"no"` |
| `transfer_method` | String | 否 | `"火山云"` / `"移动硬盘"` / `"百度云"` |
| `delivery_time` | String | 否 | `"标准交付"` / `"加急交付"` |
| `urgent_desc` | String | 否 | 加急原因，加急交付时填写 |
| `comments` | String | 否 | 补充需求 |
| `estimated_volume` | Float | 否 | 预计数据量（TB） |
| `service_fee` | Float | 否 | 数据服务费（元） |
| `delivery_fee` | Float | 否 | 交付费用（元） |
| `deposit_fee` | Float | 否 | 押金（元） |
| `total_price` | Float | 否 | 总计预估费用（元） |
| `cart_items` | String | 否 | 购物车快照 JSON 字符串 |

```json
{
  "company": "示例公司",
  "contact": "13800138000",
  "email": "example@company.com",
  "service_type": "general",
  "is_labeled": "no",
  "transfer_method": "火山云",
  "delivery_time": "标准交付",
  "estimated_volume": 0.02,
  "service_fee": 394.20,
  "delivery_fee": 0,
  "deposit_fee": 0,
  "total_price": 394.20,
  "cart_items": "[{\"uid\":\"20260121H011_0\",\"id\":\"20260121H011\",\"name\":\"将方形毛巾折叠\",\"demand_count\":100}]"
}
```

---

### 7. 分页获取订单列表

**`GET /api/inquiries`**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `current` | Number | 否 | 页码，默认 `1` |
| `size` | Number | 否 | 每页条数，默认 `10` |
| `orderNo` | String | 否 | 订单号模糊搜索 |
| `phone` | String | 否 | 手机号搜索 |
| `company` | String | 否 | 公司名搜索 |
| `email` | String | 否 | 邮箱搜索 |
| `status` | Number | 否 | 订单状态（见下方枚举） |
| `startDate` | String | 否 | 下单时间起（`"2026-01-01"`） |
| `endDate` | String | 否 | 下单时间止 |
| `tenantId` | String | 否 | 租户 ID |

**订单状态枚举：** `0` 待确认 · `1` 待交付 · `2` 交付中 · `3` 已完成 · `4` 已关闭

```json
{
  "code": 0,
  "msg": "操作成功",
  "data": {
    "total": 150,
    "current": 1,
    "size": 10,
    "items": [
      {
        "id": 15,
        "orderNo": "D26030915301234",
        "status": 0,
        "company": "示例公司",
        "contact": "13800138000",
        "email": "example@com.cn",
        "industry": "无",
        "serviceType": "general",
        "isLabeled": "no",
        "transferMethod": "火山云",
        "deliveryTime": "标准交付",
        "urgentDesc": null,
        "comments": null,
        "estimatedVolume": 0.03,
        "serviceFee": 394.20,
        "deliveryFee": 0,
        "depositFee": 0,
        "totalPrice": 394.20,
        "cartItems": [...],
        "createdAt": "2026-03-09T15:30:00",
        "updatedAt": "2026-03-10T22:25:06",
        "completedAt": null
      }
    ]
  }
}
```

---

### 8. 获取全部订单（无分页）

**`GET /api/inquiries/all`**

返回所有订单，无分页，字段同上。

---

### 9. 更新订单状态

**`PATCH /api/inquiries/:id`**

`:id` 为订单数据库主键。

```json
{ "status": 3 }
```

---

### 10. 更新单个商品交付量

**`PATCH /api/inquiries/:id/item-volume`**

`:id` 为订单数据库主键。

```json
{
  "itemId": "20260121H011",
  "adjustedVolume": 150
}
```

---

### 11. 批量更新商品交付量

**`PATCH /api/inquiries/:id/mult-item-volume`**

`:id` 为订单数据库主键。

```json
{
  "itemsToUpdate": [
    { "itemId": "20260121H011", "adjustedVolume": 500 },
    { "itemId": "20260204K023", "adjustedVolume": 1000 }
  ]
}
```

---

## 后台管理

### 12. 获取商品列表（分页 + 筛选）

**`GET /api/admin/tasks`**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `current` | Number | 否 | 页码，默认 `1` |
| `size` | Number | 否 | 每页条数，默认 `10` |
| `status` | Number | 否 | `1` 上架 / `0` 下架，不传查全部 |
| `sku` | String | 否 | SKU 模糊搜索 |
| `name` | String | 否 | 商品名模糊搜索 |
| `l1_name` | String | 否 | 一级分类名，如 `"家庭生活"` |
| `l2_name` | String | 否 | 二级分类名，如 `"厨房操作"` |
| `tags` | String | 否 | 标签，多个用英文逗号分隔，如 `"双臂,平动夹爪"` |

```json
{
  "code": 0,
  "msg": "操作成功",
  "data": {
    "total": 94,
    "current": 1,
    "size": 10,
    "items": [
      {
        "id": 94,
        "sku": "20260207K037",
        "name": "将蔬菜放入小盆中",
        "duration": 25,
        "demandCount": 500,
        "image": "https://data-market-qa.tos-cn-beijing.volces.com/20260207K037.png",
        "desc": ["左夹爪夹取蔬菜", "放入小盆"],
        "status": 1,
        "createdAt": "2026-03-10T21:43:59",
        "l1": ["家庭生活", "食品与餐饮"],
        "l2": ["厨房操作", "食材处理"],
        "tags": ["双臂", "非平动夹爪"],
        "operate_steps": [
          { "title": "抓取", "desc": "左夹爪夹取蔬菜" }
        ],
        "source_object_key": "product_videos/xxx.mp4"
      }
    ]
  }
}
```

---

### 13. 获取筛选选项

**`GET /api/admin/tasks/filter`**

```json
{
  "code": 0,
  "msg": "操作成功",
  "data": {
    "l1l2": [
      {
        "id": 1,
        "name": "家庭生活",
        "children": [
          { "id": 3, "name": "厨房操作" },
          { "id": 4, "name": "清洁作业" }
        ]
      }
    ],
    "tags": {
      "acquisition_unit": ["单臂", "双臂", "头箍相机", "背包"],
      "gripper_type": ["平动夹爪", "非平动夹爪"],
      "all": [
        { "id": 1, "name": "双臂" },
        { "id": 2, "name": "平动夹爪" }
      ]
    }
  }
}
```

---

### 14. 新增商品

**`POST /api/admin/tasks`**

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `sku` | String | 是 | - | 商品唯一编号 |
| `name` | String | 是 | - | 商品名称 |
| `uid` | String | 否 | `${sku}_${时间戳}` | 前端唯一标识，不传自动生成 |
| `desc` | String | 否 | - | 描述文本，用 `→` 分隔步骤 |
| `duration` | Number | 否 | `60` | 任务时长（秒） |
| `operation_type` | String | 否 | `"two_hand"` | `"two_hand"` / `"one_hand"` |
| `demand_count` | Number | 否 | `0` | 库存数量 |
| `image` | String | 否 | `${sku}.png` | 封面图文件名 |
| `operate_steps` | Array | 否 | `[]` | `[{"title": "步骤名", "desc": "说明"}]` |
| `category_ids` | Array | 否 | `[]` | 分类 ID 数组，L1/L2 需同时传入 |
| `tag_ids` | Array | 否 | `[]` | 标签 ID 数组 |
| `status` | Number | 否 | `0` | `1` 上架 / `0` 下架 |
| `source_object_key` | String | 否 | - | 视频对象存储 key |

```json
{
  "sku": "20260408T001",
  "name": "双臂抓取水杯",
  "duration": 45,
  "operation_type": "two_hand",
  "demand_count": 200,
  "operate_steps": [
    { "title": "目标识别", "desc": "相机定位水杯坐标" },
    { "title": "抓取", "desc": "双臂规划轨迹并合拢夹爪" }
  ],
  "category_ids": [1, 5],
  "tag_ids": [2, 7],
  "status": 1,
  "source_object_key": "product_videos/xxx.mp4"
}
```

---

### 15. 修改商品信息

**`PATCH /api/admin/tasks/:id`**

`:id` 为商品数据库主键。所有字段均可选，只传需要修改的字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | String | 商品名称 |
| `desc` | String | 描述文本 |
| `duration` | Number | 任务时长（秒） |
| `demand_count` | Number | 库存数量 |
| `operation_type` | String | `"two_hand"` / `"one_hand"` |
| `image` | String | 封面图文件名 |
| `status` | Number | `1` 上架 / `0` 下架 |
| `operate_steps` | Array | `[{"title": "步骤名", "desc": "说明"}]` |
| `category_ids` | Array | 完全替换旧分类，L1/L2 需同时传入 |
| `tag_ids` | Array | 完全替换旧标签（系统标签自动保护） |
| `source_object_key` | String | 视频对象存储 key |

---

### 16. 商品上下架

**`PATCH /api/admin/tasks/:id/status`**

`:id` 为商品数据库主键。

```json
{ "status": 1 }
```

上架时自动追加「最新上架」标签（tag id=17）；下架时自动移除。

---

## 其他

### 17. 数据注入

**`GET /api/admin/script/tasks-inject`**

用于将预置数据批量写入数据库，仅在初始化时使用。

```json
{
  "code": 0,
  "msg": "注入成功！数据库共新增 4 条，更新 0 条数据。",
  "data": null
}
```
