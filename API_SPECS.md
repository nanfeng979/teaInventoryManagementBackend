# 茶叶进销存 API 接口规范

> 版本: v1.0
> 最后更新: 2026-01-17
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
