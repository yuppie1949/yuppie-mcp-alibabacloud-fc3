# 阿里云 FC 3.0 官方 API 梳理

> 本文档用于汇总整理阿里云函数计算 FC 3.0（API 版本 `2023-03-30`）官方接口文档与参数细节，作为 `yuppie-mcp-alibabacloud-fc3` 工具设计与 SDK 调用的唯一核对基准。

---

## 1. 通用约定

- **API 版本**：`2023-03-30`
- **Python SDK**：`alibabacloud-fc20230330`
- **Endpoint**：待补充 / 核对
- **鉴权与公共 Header**：待补充 / 核对

---

## 2. API 清单总览

| 分类 | API 名称 | HTTP 方法与路径 | 对应 MCP 工具 | 状态 |
|---|---|---|---|---|
| 函数调用 | `InvokeFunction` | `POST /2023-03-30/functions/{functionName}/invocations` | `fc_invoke_async` / `fc_invoke_sync` | 待核对 |
| 异步任务 | `GetAsyncTask` | `GET /2023-03-30/functions/{functionName}/async-tasks/{taskId}` | `fc_get_async_task` | 待核对 |
| 异步任务 | `ListAsyncTasks` | `GET /2023-03-30/functions/{functionName}/async-tasks` | `fc_list_async_tasks` | 待核对 |
| 异步任务 | `StopAsyncTask` | `PUT /2023-03-30/functions/{functionName}/async-tasks/{taskId}/stop` | `fc_stop_async_task` | 待核对 |

---

## 3. 接口详细定义

### 3.1 `InvokeFunction`（调用函数）

> 待补充官方参数、Header、响应字段与示例。

---

### 3.2 `GetAsyncTask`（获取异步任务）

> 待补充官方参数、响应字段与状态枚举。

---

### 3.3 `ListAsyncTasks`（列出异步任务）

> 待补充官方查询条件、分页参数与响应结构。

---

### 3.4 `StopAsyncTask`（停止异步任务）

> 待补充官方参数、可停止状态与返回说明。

---

## 4. 补充说明与注意事项

> 后续根据官方文档持续补充（如配额限制、错误码、与 SDK 字段差异等）。
