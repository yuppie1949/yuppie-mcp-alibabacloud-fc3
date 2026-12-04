# yuppie-alibabacloud-fc3

阿里云 FC 3.0（Function Compute）轻量 Python 客户端库（零 MCP 依赖），封装 `InvokeFunction`（同步/异步）与异步任务管理（`GetAsyncTask` / `ListAsyncTasks` / `StopAsyncTask`）。

```python
from yuppie_alibabacloud_fc3 import AliyunFC3Client, FC3Config

cfg = FC3Config.from_env()
client = AliyunFC3Client.from_config(cfg)
res = client.invoke_async(function_name="my-function", payload={"action": "start"})
```
