"""AliyunFC3Client 单元测试（mock 底层 SDK）"""

from __future__ import annotations

import io
from types import SimpleNamespace
from typing import Any, Dict

from yuppie_alibabacloud_fc3 import AliyunFC3Client


class _FakeModel:
    def __init__(self, data: Dict[str, Any]) -> None:
        self._data = data

    def to_map(self) -> Dict[str, Any]:
        return self._data


class _FakeSDK:
    def __init__(self) -> None:
        self.calls: list[tuple[str, tuple[Any, ...]]] = []

    def invoke_function_with_options(self, fn: str, req: Any, headers: Any, runtime: Any) -> Any:
        self.calls.append(("invoke", (fn, req, headers, runtime)))
        if headers.x_fc_invocation_type == "Async":
            return SimpleNamespace(
                status_code=202,
                headers={"x-fc-request-id": "req-async-1"},
                body=None,
            )
        return SimpleNamespace(
            status_code=200,
            headers={"x-fc-request-id": "req-sync-1"},
            body=io.BytesIO(b'{"ok": true}'),
        )

    def get_async_task_with_options(
        self, fn: str, task_id: str, req: Any, headers: Any, runtime: Any
    ) -> Any:
        self.calls.append(("get", (fn, task_id, req)))
        return SimpleNamespace(
            body=_FakeModel({"taskId": task_id, "status": "Running", "durationMs": 1200})
        )

    def list_async_tasks_with_options(self, fn: str, req: Any, headers: Any, runtime: Any) -> Any:
        self.calls.append(("list", (fn, req)))
        return SimpleNamespace(
            body=_FakeModel({"tasks": [{"taskId": "t1", "status": "Succeeded"}], "nextToken": "nt"})
        )

    def stop_async_task_with_options(
        self, fn: str, task_id: str, req: Any, headers: Any, runtime: Any
    ) -> Any:
        self.calls.append(("stop", (fn, task_id, req)))
        return SimpleNamespace(status_code=200, headers={"x-fc-request-id": "req-stop-1"})


def _make_client() -> tuple[AliyunFC3Client, _FakeSDK]:
    sdk = _FakeSDK()
    client = AliyunFC3Client(
        endpoint="123.eu-central-1.fc.aliyuncs.com",
        access_key_id="ak",
        access_key_secret="sk",
        client=sdk,
    )
    return client, sdk


def test_invoke_async_falls_back_to_request_id() -> None:
    client, sdk = _make_client()
    res = client.invoke_async(
        function_name="my-function",
        payload={"action": "start", "operation": "sales.attr"},
        qualifier="LATEST",
    )

    assert res["success"] is True
    assert res["data"]["task_id"] == "req-async-1"
    assert res["data"]["request_id"] == "req-async-1"
    _, (_, req, headers, _) = sdk.calls[0]
    assert headers.x_fc_invocation_type == "Async"
    assert headers.x_fc_async_task_id is None
    assert b"sales.attr" in req.body.read()


def test_invoke_async_passes_custom_async_task_id() -> None:
    client, sdk = _make_client()
    res = client.invoke_async(
        function_name="my-function",
        payload={"action": "start"},
        async_task_id="task_custom_01",
        qualifier="prod",
    )

    assert res["success"] is True
    assert res["data"]["task_id"] == "task_custom_01"
    _, (_, req, headers, _) = sdk.calls[0]
    assert headers.x_fc_async_task_id == "task_custom_01"
    assert req.qualifier == "prod"


def test_invoke_sync_reads_stream_body() -> None:
    client, _ = _make_client()
    res = client.invoke_sync(function_name="my-function", payload={"action": "get"})

    assert res["success"] is True
    assert res["data"]["body"] == '{"ok": true}'
    assert res["data"]["request_id"] == "req-sync-1"


def test_get_list_stop_async_tasks() -> None:
    client, _ = _make_client()

    g = client.get_async_task(function_name="my-function", task_id="t1", qualifier="LATEST")
    assert g["success"] is True and g["data"]["status"] == "Running"

    lst = client.list_async_tasks(function_name="my-function", status="Succeeded", limit=10)
    assert lst["success"] is True and lst["data"]["nextToken"] == "nt"

    st = client.stop_async_task(function_name="my-function", task_id="t1", qualifier="LATEST")
    assert st["success"] is True and st["data"]["request_id"] == "req-stop-1"
