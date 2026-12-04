"""FC3 MCP 工具层单元测试"""

from __future__ import annotations

from typing import Any, Dict

import pytest

from yuppie_alibabacloud_fc3 import FC3Config
from yuppie_mcp_alibabacloud_fc3.tools import tasks


class _StubFC3Client:
    def invoke_async(self, **kwargs: Any) -> Dict[str, Any]:
        return {
            "success": True,
            "data": {
                "function_name": kwargs["function_name"],
                "qualifier": kwargs["qualifier"],
                "status_code": 202,
                "request_id": "req-123",
                "task_id": kwargs.get("async_task_id") or "req-123",
            },
        }

    def invoke_sync(self, **kwargs: Any) -> Dict[str, Any]:
        return {
            "success": True,
            "data": {
                "function_name": kwargs["function_name"],
                "qualifier": kwargs["qualifier"],
                "status_code": 200,
                "request_id": "req-sync",
                "body": '{"ok": true, "phase": "ok"}',
            },
        }

    def get_async_task(self, **kwargs: Any) -> Dict[str, Any]:
        return {
            "success": True,
            "data": {
                "taskId": kwargs["task_id"],
                "qualifier": kwargs["qualifier"],
                "status": "Succeeded",
                "startedTime": 1764810000000,
                "endTime": 1764810071000,
                "durationMs": 71000,
                "alreadyRetriedTimes": 0,
                "instanceId": "c-inst-1",
                "events": [{"timestamp": 1764810000000, "status": "Enqueued"}],
            },
        }

    def list_async_tasks(self, **kwargs: Any) -> Dict[str, Any]:
        return {
            "success": True,
            "data": {
                "tasks": [
                    {
                        "taskId": "task-1",
                        "status": "Running",
                        "startedTime": 1764810000000,
                        "durationMs": 5000,
                        "alreadyRetriedTimes": 0,
                    }
                ],
                "nextToken": "page-2",
            },
        }

    def stop_async_task(self, **kwargs: Any) -> Dict[str, Any]:
        return {
            "success": True,
            "data": {
                "function_name": kwargs["function_name"],
                "qualifier": kwargs["qualifier"],
                "task_id": kwargs["task_id"],
                "request_id": "req-stop",
            },
        }


@pytest.fixture(autouse=True)
def _patch_client(monkeypatch: pytest.MonkeyPatch) -> None:
    tasks.reset_clients()
    cfg = FC3Config(
        access_key_id="ak",
        access_key_secret="sk",
        account_id="1234567890123456",
        region="eu-central-1",
    )
    stub = _StubFC3Client()
    monkeypatch.setattr(tasks, "_get_client", lambda region=None: (stub, cfg))


async def test_invoke_async_tool() -> None:
    out = await tasks.invoke_async(
        tasks.InvokeAsyncInput(
            function_name="my-function",
            payload={"action": "start", "operation": "sales.attr"},
        )
    )
    assert "✅ 异步任务已提交" in out
    assert "`req-123`" in out
    assert "`LATEST`" in out


async def test_invoke_sync_tool() -> None:
    out = await tasks.invoke_sync(
        tasks.InvokeSyncInput(function_name="my-function", payload={"action": "get"})
    )
    assert "✅ 同步调用完成" in out
    assert '"phase": "ok"' in out


async def test_get_async_task_tool() -> None:
    out = await tasks.get_async_task(
        tasks.GetAsyncTaskInput(function_name="my-function", task_id="task-1")
    )
    assert "✅ 异步任务详情" in out
    assert "**Succeeded**" in out
    assert "71.00s" in out
    assert "事件时间轴" in out


async def test_list_async_tasks_tool() -> None:
    out = await tasks.list_async_tasks(
        tasks.ListAsyncTasksInput(function_name="my-function", status="Running", limit=10)
    )
    assert "异步任务列表" in out
    assert "`task-1`" in out
    assert "page-2" in out


async def test_stop_async_task_tool() -> None:
    out = await tasks.stop_async_task(
        tasks.StopAsyncTaskInput(function_name="my-function", task_id="task-1")
    )
    assert "✅ 已提交停止指令" in out
    assert "`task-1`" in out
