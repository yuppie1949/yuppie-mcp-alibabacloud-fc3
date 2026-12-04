"""阿里云 FC 3.0 OpenAPI 客户端封装"""

from __future__ import annotations

import io
import json
from typing import Any, Dict, Optional

from alibabacloud_fc20230330 import models as fc_models
from alibabacloud_fc20230330.client import Client as FCClient
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_tea_util import models as util_models

from .config import FC3Config

DEFAULT_READ_TIMEOUT_MS = 60_000
DEFAULT_CONNECT_TIMEOUT_MS = 10_000


def _decode_body(body: Any) -> str:
    """将 InvokeFunction 响应体安全转为 UTF-8 字符串。"""
    if body is None:
        return ""
    if hasattr(body, "read"):
        raw = body.read()
    else:
        raw = body
    if isinstance(raw, bytes):
        return raw.decode("utf-8", errors="replace")
    return str(raw)


def _header_get(headers: Optional[Dict[str, str]], key: str) -> str:
    """大小写不敏感地读取响应头。"""
    if not headers:
        return ""
    target = key.lower()
    for k, v in headers.items():
        if k.lower() == target:
            return str(v)
    return ""


def _serialize_payload(payload: Optional[Dict[str, Any] | str]) -> bytes:
    """将 dict 或 str 载荷编码为 UTF-8 字节流。"""
    if payload is None:
        return b"{}"
    if isinstance(payload, str):
        return payload.encode("utf-8")
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


def _format_error(exc: Exception) -> Dict[str, Any]:
    """统一提取阿里云 Tea/OpenAPI 异常信息。"""
    code = getattr(exc, "code", None) or type(exc).__name__
    message = getattr(exc, "message", None) or str(exc)
    data = getattr(exc, "data", None)
    err: Dict[str, Any] = {"Code": str(code), "Message": str(message)}
    if isinstance(data, dict) and data.get("RequestId"):
        err["RequestId"] = data["RequestId"]
    return err


class AliyunFC3Client:
    """阿里云 FC 3.0 客户端（覆盖 InvokeFunction 与异步任务管理）。"""

    def __init__(
        self,
        *,
        endpoint: str,
        access_key_id: str,
        access_key_secret: str,
        security_token: Optional[str] = None,
        client: Any = None,
    ) -> None:
        self.endpoint = endpoint
        if client is not None:
            self._client = client
        else:
            cfg = open_api_models.Config(
                access_key_id=access_key_id,
                access_key_secret=access_key_secret,
                security_token=security_token,
                endpoint=endpoint,
            )
            self._client = FCClient(cfg)

    @classmethod
    def from_config(cls, config: FC3Config, *, region: Optional[str] = None) -> AliyunFC3Client:
        """从 FC3Config 构造客户端实例。"""
        return cls(
            endpoint=config.resolve_endpoint(region),
            access_key_id=config.access_key_id,
            access_key_secret=config.access_key_secret,
            security_token=config.security_token,
        )

    def _runtime(
        self, read_timeout_ms: int = DEFAULT_READ_TIMEOUT_MS
    ) -> util_models.RuntimeOptions:
        return util_models.RuntimeOptions(
            read_timeout=read_timeout_ms,
            connect_timeout=DEFAULT_CONNECT_TIMEOUT_MS,
        )

    def invoke_async(
        self,
        *,
        function_name: str,
        payload: Optional[Dict[str, Any] | str] = None,
        async_task_id: Optional[str] = None,
        qualifier: Optional[str] = None,
    ) -> Dict[str, Any]:
        """异步调用 FC3 函数（x-fc-invocation-type: Async）。"""
        try:
            body_bytes = _serialize_payload(payload)
            request = fc_models.InvokeFunctionRequest(
                body=io.BytesIO(body_bytes),
                qualifier=qualifier,
            )
            headers = fc_models.InvokeFunctionHeaders(
                x_fc_invocation_type="Async",
                x_fc_async_task_id=async_task_id or None,
            )
            resp = self._client.invoke_function_with_options(
                function_name, request, headers, self._runtime()
            )
            resp_headers = getattr(resp, "headers", None) or {}
            request_id = _header_get(resp_headers, "x-fc-request-id")
            returned_task_id = (
                _header_get(resp_headers, "x-fc-async-task-id")
                or async_task_id
                or request_id
            )
            return {
                "success": True,
                "data": {
                    "function_name": function_name,
                    "qualifier": qualifier or "LATEST",
                    "status_code": getattr(resp, "status_code", 202),
                    "request_id": request_id,
                    "task_id": returned_task_id,
                },
            }
        except Exception as e:
            return {"success": False, "error": _format_error(e)}

    def invoke_sync(
        self,
        *,
        function_name: str,
        payload: Optional[Dict[str, Any] | str] = None,
        qualifier: Optional[str] = None,
        read_timeout_ms: int = DEFAULT_READ_TIMEOUT_MS,
    ) -> Dict[str, Any]:
        """同步调用 FC3 函数（x-fc-invocation-type: Sync）。"""
        try:
            body_bytes = _serialize_payload(payload)
            request = fc_models.InvokeFunctionRequest(
                body=io.BytesIO(body_bytes),
                qualifier=qualifier,
            )
            headers = fc_models.InvokeFunctionHeaders(
                x_fc_invocation_type="Sync",
            )
            resp = self._client.invoke_function_with_options(
                function_name,
                request,
                headers,
                self._runtime(read_timeout_ms=read_timeout_ms),
            )
            resp_headers = getattr(resp, "headers", None) or {}
            return {
                "success": True,
                "data": {
                    "function_name": function_name,
                    "qualifier": qualifier or "LATEST",
                    "status_code": getattr(resp, "status_code", 200),
                    "request_id": _header_get(resp_headers, "x-fc-request-id"),
                    "body": _decode_body(getattr(resp, "body", None)),
                },
            }
        except Exception as e:
            return {"success": False, "error": _format_error(e)}

    def get_async_task(
        self,
        *,
        function_name: str,
        task_id: str,
        qualifier: Optional[str] = None,
    ) -> Dict[str, Any]:
        """查询单个异步任务状态与事件轴。"""
        try:
            request = fc_models.GetAsyncTaskRequest(qualifier=qualifier)
            resp = self._client.get_async_task_with_options(
                function_name, task_id, request, {}, self._runtime()
            )
            body = getattr(resp, "body", None)
            data = body.to_map() if body is not None and hasattr(body, "to_map") else (body or {})
            return {"success": True, "data": data}
        except Exception as e:
            return {"success": False, "error": _format_error(e)}

    def list_async_tasks(
        self,
        *,
        function_name: str,
        qualifier: Optional[str] = None,
        status: Optional[str] = None,
        prefix: Optional[str] = None,
        limit: Optional[int] = None,
        next_token: Optional[str] = None,
        started_time_begin: Optional[int] = None,
        started_time_end: Optional[int] = None,
        sort_order_by_time: Optional[str] = None,
        include_payload: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """分页列出异步任务。"""
        try:
            request = fc_models.ListAsyncTasksRequest(
                qualifier=qualifier,
                status=status,
                prefix=prefix,
                limit=limit,
                next_token=next_token,
                started_time_begin=started_time_begin,
                started_time_end=started_time_end,
                sort_order_by_time=sort_order_by_time,
                include_payload=include_payload,
            )
            resp = self._client.list_async_tasks_with_options(
                function_name, request, {}, self._runtime()
            )
            body = getattr(resp, "body", None)
            data = body.to_map() if body is not None and hasattr(body, "to_map") else (body or {})
            return {"success": True, "data": data}
        except Exception as e:
            return {"success": False, "error": _format_error(e)}

    def stop_async_task(
        self,
        *,
        function_name: str,
        task_id: str,
        qualifier: Optional[str] = None,
    ) -> Dict[str, Any]:
        """停止正在执行或排队中的异步任务。"""
        try:
            request = fc_models.StopAsyncTaskRequest(qualifier=qualifier)
            resp = self._client.stop_async_task_with_options(
                function_name, task_id, request, {}, self._runtime()
            )
            resp_headers = getattr(resp, "headers", None) or {}
            return {
                "success": True,
                "data": {
                    "function_name": function_name,
                    "task_id": task_id,
                    "qualifier": qualifier or "LATEST",
                    "status_code": getattr(resp, "status_code", 200),
                    "request_id": _header_get(resp_headers, "x-fc-request-id"),
                },
            }
        except Exception as e:
            return {"success": False, "error": _format_error(e)}
