# yuppie-mcp-alibabacloud-fc3

阿里云 FC 3.0 (Function Compute) MCP Server — 让 AI 助手与 Agent 通过 MCP 协议调用阿里云 FC3 函数及管理异步任务。

## 功能

### 函数调用
- **异步提交任务**: 以异步任务模式调用 FC3 函数并立即返回 `task_id` / `request_id`
- **同步调用函数**: 同步调用 FC3 函数并等待返回结果（适合短耗时查询）

### 异步任务管理
- **查询任务状态**: 获取指定异步任务的状态、起止时间、耗时、错误信息与事件时间轴
- **异步任务列表**: 按状态、任务 ID 前缀、时间范围分页查询异步任务
- **停止异步任务**: 强制停止正在执行或排队中的异步任务

## 快速开始

### 安装

```bash
pip install yuppie-mcp-alibabacloud-fc3
```

### 配置

通过环境变量配置阿里云凭证与 FC3 端点：

```bash
export ALIBABA_CLOUD_ACCESS_KEY_ID=your_access_key_id
export ALIBABA_CLOUD_ACCESS_KEY_SECRET=your_access_key_secret
export ALIBABA_CLOUD_ACCOUNT_ID=1234567890123456
```

地域默认 `eu-central-1`，不用配；要操作其它地域的 FC 时再加 `ALIBABA_CLOUD_REGION`。

> ⚠️ **不要用 `FC_` 前缀**：`FC_REGION`、`FC_ACCOUNT_ID` 是 Function Compute 的保留环境变量名，在 FC / AgentRun 上创建函数会直接报 `InvalidArgument: The environment variable name 'FC_REGION' is reserved`。代码只读 `ALIBABA_CLOUD_*`，不做 `FC_*` 兜底——否则在 FC 里会静默读到平台注入的「函数自己」的账号/地域。

### 运行

```bash
yuppie-mcp-alibabacloud-fc3
```

## MCP 集成

### Claude Code

在 `.mcp.json` 中添加：

```json
{
  "mcpServers": {
    "alibabacloud-fc3": {
      "type": "stdio",
      "command": "uvx",
      "args": ["--refresh", "yuppie-mcp-alibabacloud-fc3"],
      "env": {
        "ALIBABA_CLOUD_ACCESS_KEY_ID": "<your_access_key_id>",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET": "<your_access_key_secret>",
        "ALIBABA_CLOUD_ACCOUNT_ID": "<your_account_id>"
      }
    }
  }
}
```

### Cursor

在 `~/.cursor/mcp.json` 中添加同上配置。

### Cherry Studio / Claude Desktop / OpenCode

参照上方 `env` 字段，按各自 MCP 配置格式填入即可。

## 环境变量

| 变量 | 必填 | 默认值 | 说明 |
|------|------|--------|------|
| `ALIBABA_CLOUD_ACCESS_KEY_ID` | 是 | - | 阿里云 AccessKey ID |
| `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | 是 | - | 阿里云 AccessKey Secret |
| `ALIBABA_CLOUD_SECURITY_TOKEN` | 否 | - | STS 临时凭证 Token |
| `ALIBABA_CLOUD_ACCOUNT_ID` | 是 | - | 阿里云主账号 ID，自动拼接端点 `<account_id>.<region>.fc.aliyuncs.com` |
| `ALIBABA_CLOUD_REGION` | 否 | `eu-central-1` | 要操作其它地域的 FC 时才需要设置 |
| `MCP_TRANSPORT` | 否 | `stdio` | 传输协议：`stdio` 或 `streamable-http` |
| `MCP_HOST` | 否 | `127.0.0.1` | `streamable-http` 模式监听地址 |
| `MCP_PORT` | 否 | `8000` | `streamable-http` 模式监听端口 |

## 开发

本仓库采用 `uv workspace` 双包架构：
- `packages/yuppie-alibabacloud-fc3`：纯 Python 客户端库（零 MCP 依赖，可独立安装复用）
- `packages/yuppie-mcp-alibabacloud-fc3`：MCP Server 壳包（依赖库包 + `mcp` + `pydantic`）

```bash
uv sync --all-packages --extra dev
uv run --extra dev pytest -v
uv run --extra dev ruff check packages tests
uv run --extra dev mypy packages
```

### 本地调试

```bash
# 方式1: 直接通过环境变量运行
ALIBABA_CLOUD_ACCESS_KEY_ID=xxx ALIBABA_CLOUD_ACCESS_KEY_SECRET=xxx ALIBABA_CLOUD_ACCOUNT_ID=xxx uv run yuppie-mcp-alibabacloud-fc3

# 方式2: 使用 .env 文件（推荐）
# 先 cp .env.example .env 并填入真实凭证，然后：
uv run yuppie-mcp-alibabacloud-fc3

# 方式3: 使用 MCP Inspector 调试
npx @modelcontextprotocol/inspector uv run yuppie-mcp-alibabacloud-fc3
```

## 工具列表

| 工具名 | 对应 FC3 API | 说明 |
|--------|--------------|------|
| `fc_invoke_async` | `InvokeFunction` (`Async`) | 异步提交任务（`async_task_id` 可选，不传自动返回平台 `requestId`） |
| `fc_invoke_sync` | `InvokeFunction` (`Sync`) | 同步调用函数（如短查询 `action=get`） |
| `fc_get_async_task` | `GetAsyncTask` | 查询单个异步任务状态、起止时间、耗时、报错与事件时间轴 |
| `fc_list_async_tasks` | `ListAsyncTasks` | 按状态/前缀/时间范围分页列出异步任务 |
| `fc_stop_async_task` | `StopAsyncTask` | 强停运行中或排队中的异步任务 |

## 最小 RAM 权限建议

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "fc:InvokeFunction",
        "fc:GetAsyncTask",
        "fc:ListAsyncTasks",
        "fc:StopAsyncTask"
      ],
      "Resource": [
        "acs:fc:eu-central-1:<account_id>:functions/<function_name>",
        "acs:fc:eu-central-1:<account_id>:functions/<function_name>/*"
      ]
    }
  ]
}
```

## 许可证

MIT
