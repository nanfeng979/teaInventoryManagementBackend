# 茶叶进销存 API 接口规范

> 版本: v1.1
> 最后更新: 2026-01-18
> 说明: 请后端除了实现逻辑外，注意 CORS 跨域配置。涉及金额字段请统一使用 String 类型传输（保留两位小数），前端负责计算显示，后端负责精准存储 (Decimal)。

## 1. 通用约定

*   **API Base URL**: `/api/v1`
*   **Response Format (Success)**: Status 200/201
    ```json
    {
      "id": 1,
      ...data
    }
    // OR for list
    [
      {...},
      {...}
    ]
    ```
*   **Response Format (Error)**: Status 4xx/5xx
    ```json
    {
        "detail": "错误描述信息/Error message"
    }
    ```

## 2. 茶叶库存管理 (Inventory)

### 2.1 获取茶叶列表
*   **Endpoint**: `GET /teas/`
*   **Query Params**:
    *   `search` (可选): 搜索关键字（匹配名称或类型）
*   **Response Example**:
    ```json
    [
      {
        "id": 1,
        "name": "西湖龙井",
        "category": "绿茶",
        "cost_price": "500.00",    // 进价
        "sales_price": "800.00",   // 售价
        "stock_quantity": 100      // 当前库存
      },
      ...
    ]
    ```

### 2.2 新增茶叶
*   **Endpoint**: `POST /teas/`
*   **Body**:
    ```json
    {
      "name": "大红袍",           // 必填
      "category": "乌龙茶",       // 必填
      "cost_price": "200.00",    // 必填，默认 0.00
      "sales_price": "380.00",   // 必填，默认 0.00
      "stock_quantity": 50       // 必填，默认 0
    }
    ```
*   **Response**: Created Tea Object

### 2.3 修改茶叶信息 (含库存修正)
*   **Endpoint**: `PATCH /teas/{id}/`
*   **Description**: 支持部分更新。比如只改库存，或只改价格。
*   **Body** (Example 1: 修改库存):
    ```json
    {
      "stock_quantity": 45
    }
    ```
*   **Body** (Example 2: 修改价格):
    ```json
    {
      "sales_price": "400.00"
    }
    ```
*   **Response**: Updated Tea Object

### 2.4 删除茶叶
*   **Endpoint**: `DELETE /teas/{id}/`
*   **Response**: 204 No Content

## 3. 销售订单 (Orders)

### 3.1 创建销售订单
*   **Endpoint**: `POST /orders/`
*   **Description**: 
    1. 接收订单数据。
    2. 后端需校验库存是否充足。
    3. 扣减对应茶叶库存。
    4. 创建订单记录。
    5. 返回创建后的订单详情。
*   **Body**:
    ```json
    {
      "customer_id": null,        // 可选，客户ID，未选则传null
      "total_amount": "1600.00",  // 订单总金额 (前端计算传给后端校验，或仅作记录)
      "actual_received": "1600.00", // 实收金额
      "payment_method": "wechat", // 支付方式: wechat, alipay, cash, other
      "note": "备注信息",          // 可选
      "items": [
        {
          "tea_id": 1,
          "quantity": 2,          // 销售数量
          "price_at_sale": "800.00" // 销售时的单价 (允许改价)
        },
        {
          "tea_id": 2,
          "quantity": 1,
          "price_at_sale": "50.00"
        }
      ]
    }
    ```
*   **Response**:
    ```json
    {
      "id": 101,
      "order_no": "ORD202601170001",
      "created_at": "2026-01-17T12:00:00Z",
      "customer": {
        "id": 12,
        "name": "老张"
      },
      ...
    }
    ```

### 3.2 获取订单列表
*   **Endpoint**: `GET /orders/`
*   **Query Params**:
    *   `page`: 页码 (默认 1)
    *   `page_size`: 每页数量 (默认 20)
*   **Response**:
    ```json
    {
      "count": 100,
      "next": "...",
      "previous": null,
      "results": [
        {
          "id": 101,
          "order_no": "ORD...",
          "total_amount": "1600.00",
          "actual_received": "1600.00",
          "created_at": "...",
          "note": "备注",
          "customer": {
            "id": 12,
            "name": "老张"
          }
        },
        ...
      ]
    }
    ```

Note: Some existing backends may currently return only `customer_id` (number) in order objects. For front-end consistency we require the API to return a `customer` object with at least `id` and `name` fields in list and detail responses. Servers should continue to accept `customer_id` in create/update requests; when returning orders, include the nested `customer` object (or `null` if none).

### 3.3 获取订单详情
*   **Endpoint**: `GET /orders/{id}/`
*   **Response**: 包含 `items` 列表的完整对象。
    ```json
    {
      "id": 101,
      "customer": {
        "id": 12,
        "name": "老张"
      },
      "items": [
        {
          "tea_name": "西湖龙井",
          "quantity": 1,
          "price_at_sale": "800.00"
        }
      ],
      ...
    }
    ```

## 5. 客户管理 (Customers)

### 5.1 获取客户列表
*   **Endpoint**: `GET /customers/`
*   **Query Params**:
    *   `search` (可选): 支持姓名/手机号模糊查询
*   **Response**:
    ```json
    [
      {
        "id": 12,
        "name": "老张",
        "phone": "13800000000",
        "note": "VIP客户"
      },
      ...
    ]
    ```

### 5.2 新增客户
*   **Endpoint**: `POST /customers/`
*   **Body**:
    ```json
    {
      "name": "老王",
      "phone": "13900000000",
      "note": ""
    }
    ```
*   **Response**: Created Customer Object

### 5.3 修改客户
*   **Endpoint**: `PATCH /customers/{id}/`
*   **Body**:
    ```json
    {
      "name": "王小二",
      "phone": "13900000001",
      "note": "老客户"
    }
    ```
*   **Response**: Updated Customer Object

### 5.4 删除客户
*   **Endpoint**: `DELETE /customers/{id}/`
*   **Response**: 204 No Content

### 3.4 修改订单 (仅备注)
*   **Endpoint**: `PATCH /orders/{id}/`
*   **Description**: 目前 MVP 阶段仅允许修改备注。数据修正请走“冲红/退单”流程(暂未实现)。
*   **Body**:
    ```json
    {
      "note": "老张说下周二给钱"
    }
    ```
*   **Response**: Updated Order Object
