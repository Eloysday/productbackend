### 1. 提交订单

**接口路径**: `/inquiries`

**请求方式**: `POST`

**Content-Type**: `application/json`

| **字段名**                    | **类型** | **必填** | **中文备注**          | **说明范例**                      |
| ----------------------------- | -------- | -------- | --------------------- | --------------------------------- |
| `company`                     | String   | 是       | 公司名称              | "Test Company"                    |
| `phone`                       | String   | 是       | 联系手机号            | "13800138000"                     |
| `email`                       | String   | 是       | 企业邮箱              | "example@company.com"             |
| `transfer_method`             | String   | 是       | 数据传输方式          | "火山云" / "百度云"               |
| `delivery_time`               | String   | 是       | 预计交付时间          | "标准交付" / "加急交付"           |
| `urgent_delivery_description` | String   | 否       | 加急原因及期望时间    | 当 delivery_time 为加急时必填     |
| `comments`                    | String   | 否       | 补充需求描述          | 客户自己填写的备注                |
| `estimatedDataVolume`         | Number   | 自动生成 | 预计数据总量 (TB)     | `1.5`                             |
| `cartTotalPrice`              | Number   | 自动生成 | 数据服务费用 (元)     | `10000.00`                        |
| `deliveryFee`                 | Number   | 自动生成 | 交付费用 (元)         | `2000`                            |
| `finalTotalPrice`             | Number   | 自动生成 | 最终总计预估费用      | `12000.00`                        |
| `cartItems`                   | Array    | 是       | 需求清单 (购物车数据) | JSON 数组对象，包含具体的商品明细 |

**请求参数 (Body):**

```json
{
  "company": "company2",
  "phone": "13380003231",
  "email": "1@1.com",
  "transfer_method": "百度云",
  "delivery_time": "标准交付",
  "urgent_delivery_description": "",
  "comments": "",
  "service_type": "general",
  "is_labeled": "no",
  "cartItems": [
    {
      "uid": "20260125H013_2",
      "id": "20260125H013",
      "name": "将擦拭布展开并擦拭桌面",
      "l1l2Ids": [
        "家庭生活/厨房操作",
        "家庭生活/清洁作业",
        "家庭生活/生活辅助",
        "家庭生活/卫浴场景",
        "家庭生活/阳台与园艺",
        "酒店服务/公共区域维护",
        "酒店服务/客房整理",
        "酒店服务/卫浴补给",
        "酒店服务/餐饮与宴会协作",
        "食品与餐饮/后厨辅助与清洁",
        "医疗护理/病房管理",
        "医疗护理/清洁与卫生",
        "专业科研/清洁与规范操作",
        "专业科研/液体处理"
      ],
      "desc": "左夹爪抓起擦拭布 → 右夹爪拉起擦拭布 → 左夹爪和右夹爪同时展开擦拭布 → 左夹爪用擦拭布擦拭桌子",
      "tags": ["双臂", "非平动夹爪", "柔性物体操作"],
      "duration": 40,
      "operation_type": "two_hand",
      "demand_count": 100,
      "image": "20260125H013.png",
      "original_stock": 700,
      "selected": true,
      "showError": false
    },
    {
      "uid": "20260121H012_1",
      "id": "20260121H012",
      "name": "将长方形毛巾折叠",
      "l1l2Ids": [
        "家庭生活/厨房操作",
        "家庭生活/清洁作业",
        "家庭生活/生活辅助",
        "家庭生活/卫浴场景",
        "酒店服务/客房整理",
        "酒店服务/卫浴补给",
        "酒店服务/餐饮与宴会协作",
        "商业零售与陈列/商品陈列与整理",
        "食品与餐饮/后厨辅助与清洁",
        "特种作业/柔性与不稳定目标操作"
      ],
      "desc": "暂无详细描述",
      "tags": ["双臂", "平动夹爪", "柔性物体操作"],
      "duration": 60,
      "operation_type": "two_hand",
      "demand_count": 100,
      "image": "20260121H012.png",
      "original_stock": 324,
      "selected": true,
      "showError": false
    }
  ],
  "estimatedDataVolume": 0.02,
  "cartTotalPrice": "394.20",
  "deliveryFee": 0,
  "depositFee": 0,
  "finalTotalPrice": "394.20"
}
```

### 2. 获取订单列表

分页与多维度复杂条件筛选 - 手机号 / 订单号 / 公司名 / 邮箱 / 下单时间范围

**接口路径**: `/inquiries`或者 `/inquiries?company=xxxx`

**请求方式**: `GET`

| **字段名**  | **类型** | **必填** | **中文备注** | **说明范例**                                           |
| ----------- | -------- | -------- | ------------ | ------------------------------------------------------ |
| `current`   | Number   | 否       | 当前页码     | 默认 `1`                                               |
| `size`      | Number   | 否       | 每页条数     | 默认 `10`                                              |
| `orderNo`   | String   | 否       | 订单编号     | 模糊搜索，如 `D260309`                                 |
| `phone`     | String   | 否       | 手机号       | 模糊搜索                                               |
| `company`   | String   | 否       | 公司名称     | 模糊搜索                                               |
| `email`     | String   | 否       | 邮箱         | 模糊搜索                                               |
| `status`    | Number   | 否       | 订单状态     | `0`:待确认 `1`:待交付 `2`:交付中 `3`:已完成 `4`:已关闭 |
| `startDate` | String   | 否       | 开始时间     | 格式: `YYYY-MM-DD`                                     |
| `endDate`   | String   | 否       | 结束时间     | 格式: `YYYY-MM-DD`                                     |

```JSON
{
  "total": 150,           // 总数据条数 (用于分页组件)
  "current": 1,           // 当前页
  "size": 10,             // 每页条数
  "items": [
    {
      "id": 15, // 订单自增主键
      "orderNo": "D26030915301234", // 订单编号
      "status": 0,                  // 订单状态枚举值
      "company": "test",
      "contact": "13800138000",     // 客户手机号
      "email": "example@com.cn",
      "transferMethod": "火山云",     // 数据传输方式
      "deliveryTime": "标准交付",     // 预计交付时间
      "totalPrice": 12000.00,       // 预估金额
      "estimatedVolume": 0.03       // 预估数据量
      "cartItems": [                // 购物车明细
        {
          "uid": "20260129K008_16",  // 可忽略
          "id": "20260129K008",  // 商品SKU
          "name": "将量杯中的液体倒入小碗中", // 商品名
          "l1l2Ids": [
              "家庭生活/厨房操作",  // 对应 => L1分类(行业场景）/ L2分类（任务场景）
              "专业科研/液体处理"
          ],
          "desc": "左夹爪拾取小锅→ 右夹爪拾取量筒→ 右夹爪将量筒口对准小锅倒水 → 右夹爪放置量筒", // 商品描述
          "tags": [  // 商品标签
              "双臂",
              "非平动夹爪",
              "容器与流体转移"
          ],
          "duration": 30, // 任务时长
          "operation_type": "two_hand",  // 单臂 或者 双臂
          "demand_count": 100,  // 货存量
          "image": "20260129K008.png", // 商品图路径名， 拼接OSS可使用 https://data-market-qa.tos-cn-beijing.volces.com/
          "selected": true // 可忽略
        },
      ],
      "createdAt": "2026-03-09T15:30:00.000Z",  // 下单时间
			"updatedAt": "2026-03-10T22:25:06.238Z",  // 更新时间
      "completedAt": null                       // 完成时间 (未完成时为空)
      "comments": null,                         // 补充需求
      "adjustedVolume": 200                     // 调整需求量
    }
  ]
}
```

### 3. 修改订单状态

0:待确认, 1:待交付, 2:交付中, 3:已完成, 4:已关闭

**接口路径**: `/inquiries/:id` （注：`:id` 为订单的自增主键 `id`，非 `orderNo`）

**请求方式**: `PATCH`

**Content-Type**: `application/json`

**请求参数 (Body):**

```JSON
{"status": 3}
```

### 4. 修改订单内单个商品的交付数量

**接口路径**: `/inquiries/:id/item-volume` （注：`:id` 为订单的自增主键 `id`）

**请求方式**: `PATCH`

**Content-Type**: `application/json`

```JSON
{
  "itemId": "20260121H011",   // 需要修改的商品 id (sku)
  "adjustedVolume": 150       // 调整交付量 (Number)
}
```

### 5. 后台：任务商品分页列表

用于管理后台查询商品列表，支持多条件复合筛选、模糊搜索和分页。

**接口路径**: `/api/admin/tasks` 或者 `/api/admin/tasks?sku=2026xxxxxx`

**请求方式**: `GET`

**Query 参数 (全部可选):**

| **参数名** | **类型** | **必填** | **说明**                                                     |
| ---------- | -------- | -------- | ------------------------------------------------------------ |
| `current`  | Number   | 否       | 当前页码（默认 `1`）                                         |
| `size`     | Number   | 否       | 每页请求条数（默认 `10`）                                    |
| `status`   | Number   | 否       | 上下架状态（`1` 为上架，`0` 为下架；不传则查询全部）         |
| `sku`      | String   | 否       | SKU 编号（支持模糊搜索）                                     |
| `name`     | String   | 否       | 任务名称（支持模糊搜索）                                     |
| `l1Name`   | String   | 否       | 行业场景 / 一级分类（`"家庭生活"`）                          |
| `l2Name`   | String   | 否       | 任务场景 / 二级分类（`"厨房操作"`）                          |
| `tags`     | String   | 否       | 任务标签（支持多选，英文逗号分隔的字符串，如 `双臂,平动夹爪` |

### 返回：

```JSON
{
    "code": 0,
    "msg": "success",
    "data": {
        "total": 94,
        "current": 1,
        "size": 1,
        "items": [
            {
                "id": 94,
                "sku": "20260207K037",
                "name": "将蔬菜放入小盆中",
                "duration": 25,
                "demandCount": 500, //库存
                "image": "20260207K037.png",
                "status": 1,
                "createdAt": "2026-03-10T21:43:59.220Z",
                "l1": [    // 行业场景 / 一级分类
                    "家庭生活",
                    "食品与餐饮"
                ],
                "l2": [  // 任务场景 / 二级分类
                    "厨房操作",
                    "物品取放与整理",
                    "食材处理",
                    "装盘与摆盘"
                ],
                "tags": [  // 标签
                    "双臂",
                    "非平动夹爪",
                    "双臂协作搬运"
                ]
            }
        ]
    }
}
```

### 6. 商品上下架状态切换

**接口路径**: `/api/admin/tasks/:id/status` （注：`:id` 为商品的主键 `id`）

**请求方式**: `PATCH`

**Content-Type**: `application/json`

**请求参数 (Body):**

```JSON
{
  "status": 0   // 1 代表上架，0 代表下架
}
```

**返回:**

```JSON
{
  "success": true,
  "message": "下架成功",
  "data": null
}
```

### 7. 获取L1L2和标签分类

**接口路径**: `/api/admin/tasks/filter`

**请求方式**: `GET`

**无请求参数**

**返回:**

```json
{
  "success": true,
  "data": {
    "l1l2": [
      {
        "id": 1,
        "name": "家庭生活", // L1 行业场景 / 一级分类
        "parentId": null,
        "children": [
          { "id": 3, "name": "厨房操作", "parentId": 1 }, // L2 任务场景 / 二级分类
          { "id": 4, "name": "清洁作业", "parentId": 1 }
        ]
      }
    ],
    "tags": [
      // 标签
      { "id": 1, "name": "双臂" },
      { "id": 2, "name": "平动夹爪" }
    ]
  }
}
```

### 8. admin新增商品

**接口路径**: `/api/admin/tasks`

**请求方式**: `POST`

| **字段名**      | **类型**        | **必填** | **默认值**     | **说明描述**                                                                                                                                    |
| --------------- | --------------- | -------- | -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `sku`           | `String`        | **是**   | -              | 商品唯一编号，如 `20260121H011`                                                                                                                 |
| `name`          | `String`        | **是**   | -              | 商品名称标题                                                                                                                                    |
| `uid`           | `String`        | 否       | `${sku}_${id}` | 可不传，后端自动生成                                                                                                                            |
| `desc`          | `String`        | 否       | `暂无详细描述` | 商品详细说明文本。（老版本的步骤从这里提取的）                                                                                                  |
| `duration`      | `Number`        | 否       | `60`           | 任务演示时长（单位：秒）。                                                                                                                      |
| `operationType` | `String`        | 否       | `two_hand`     | 操作类型标识，如 `two_hand` (双臂) / `one_hand` (单臂)。                                                                                        |
| `demandCount`   | `Number`        | 否       | `100`          | 需求量/库存数。                                                                                                                                 |
| `image`         | `String`        | 否       | `${sku}.png`   | 可不传，后端默认拼接 `SKU + .png`。                                                                                                             |
| `operateSteps`  | `Array`         | 否       | `[]`           | 操作步骤数组。**直接传JSON对象数组即可**，后端会自动转为字符串存入。规范一个步骤title 配一个描述desc：`[{"title": "抓取", "desc": "左手动作"}]` |
| `categoryIds`   | `Array[Number]` | 否       | `[]`           | 绑定的分类 ID 数组，例如：`[1, 3]`。L1父类分类ID和L2子类ID，ID在filter接口有 （必须L1 L2 父子同时存在）                                         |
| `tagIds`        | `Array[Number]` | 否       | `[]`           | 绑定的标签 ID 数组，例如：`[2, 5, 8]`。ID在filter接口有                                                                                         |
| `status`        | `Number`        | 否       | `0`            | 上下架状态：`1` (上架), `0` (下架)。默认创建后为下架状态。                                                                                      |

```JSON
{
  "sku": "20260408T001",
  "name": "双臂抓取水杯",
  "desc": "适用于家庭服务机器人的通用抓取数据",
  "duration": 45,
  "operationType": "two_hand",
  "demandCount": 200,
  "image": "20260408T001.png",
  "operateSteps": [
    { "title": "目标识别", "desc": "相机定位水杯坐标" },
    { "title": "接近抓取", "desc": "双臂规划轨迹并合拢夹爪" }
  ],
  "categoryIds": [1, 5],
  "tagIds": [2, 7],
  "status": 1
}
```

#### **9. ADMIN 修改商品信息 **

**请求方式**: `PATCH`

**接口路径**: `/api/admin/tasks/:id` (其中 `:id` 为数据库主键 ID)

| **字段名**      | **数据类型**    | **说明描述**                                                                                      |
| --------------- | --------------- | ------------------------------------------------------------------------------------------------- |
| `name`          | `String`        | 商品名称标题                                                                                      |
| `desc`          | `String`        | 商品详细说明文本                                                                                  |
| `duration`      | `Number`        | 任务演示时长（单位：秒）                                                                          |
| `demandCount`   | `Number`        | 需求量/库存数                                                                                     |
| `operationType` | `String`        | 操作类型：`two_hand` (双臂) / `one_hand` (单臂)                                                   |
| `image`         | `String`        | 封面图名称或地址                                                                                  |
| `status`        | `Number`        | 上下架状态：`1` (上架), `0` (下架)                                                                |
| `operateSteps`  | `Array`         | 操作步骤对象数组。示例：`[{"title": "第一步", "desc": "描述"}]`                                   |
| `categoryIds`   | `Array[Number]` | 绑定的**分类 ID** 数组。传入新数组会完全替换该商品的旧分类。示例：`[1, 5]` 必须L1 L2 父子同时存在 |
| `tagIds`        | `Array[Number]` | 绑定的**标签 ID** 数组。传入新数组会完全替换该商品的旧标签。示例：`[2, 7]`                        |

```json
{
  "categoryIds": [1, 5, 50, 51],
  "tagIds": [1, 2, 3, 4, 5, 6]
}
```

#### **10. ADMIN 批量修改商品的交付数量 - 会同步更新订单价格，数量显示**

**请求方式**: `PATCH`

**接口路径**: `/api/inquiries/:id/mult-item-volume` （注：`:id` 为订单的自增主键 `id`）

**Content-Type**: `application/json`

| **字段名**         | **数据类型** | **必填** | **说明描述**                                |
| ------------------ | ------------ | -------- | ------------------------------------------- |
| `itemsToUpdate`    | `Array`      | **是**   | 需要批量更新的商品数组对象。                |
| └ `itemId`         | `String`     | **是**   | 具体的商品 SKU 标识。例如：`"20260121H011"` |
| └ `adjustedVolume` | `Number`     | **是**   | 调整后的最终交付数量。例如：`500`           |

```json
{
  "itemsToUpdate": [
    {
      "itemId": "20260121H011",
      "adjustedVolume": 500
    },
    {
      "itemId": "20260204K023",
      "adjustedVolume": 1000
    },
    {
      "itemId": "20260205K030",
      "adjustedVolume": 200
    }
  ]
}
```
