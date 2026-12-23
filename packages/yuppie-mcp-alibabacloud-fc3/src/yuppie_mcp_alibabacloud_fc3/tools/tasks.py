"""FC3 调用与异步任务管理 MCP 工具"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

from yuppie_alibabacloud_fc3 import AliyunFC3Client, FC3Config

_config: FC3Config | None = None
_clients: Dict[str, AliyunFC3Client] = {}


def _get_config() -> FC3Config:
    global _config
    if _config is None:
        _config = FC3Config.from_env()
    return _config


def _get_client(region: Optional[str] = None) -> tuple[AliyunFC3Client, FC3Config]:
    cfg = _get_config()
    endpoint = cfg.resolve_endpoint(region)
    client = _clients.get(endpoint)
    if client is None:
        client = AliyunFC3Client.from_config(cfg, region=region)
        _clients[endpoint] = client
    return client, cfg


def reset_clients() -> None:
    """清空缓存配置与客户端（供单元测试使用）。"""
    global _config
    _config = None
    _clients.clear()


# ── 输入模型 ──


class InvokeAsyncInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    function_name: str = Field(..., min_length=1, description="FC3 函数名")
    payload: Optional[Union[Dict[str, Any], str]] = Field(
        None, description="传入函数的事件载荷（JSON 字典或字符串）"
    )
    async_task_id: Optional[str] = Field(
        None,
        description="自定义异步任务 ID（可选，用于幂等防重；不传则由平台自动生成 requestId）",
    )
    qualifier: Optional[str] = Field(None, description="版本或别名（默认 LATEST）")
    region: Optional[str] = Field(
        None, description="目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"
    )


class InvokeSyncInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    function_name: str = Field(..., min_length=1, description="FC3 函数名")
    payload: Optional[Union[Dict[str, Any], str]] = Field(
        None, description="传入函数的事件载荷（JSON 字典或字符串）"
    )
    qualifier: Optional[str] = Field(None, description="版本或别名（默认 LATEST）")
    region: Optional[str] = Field(
        None, description="目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"
    )


class GetAsyncTaskInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    function_name: str = Field(..., min_length=1, description="FC3 函数名")
    task_id: str = Field(..., min_length=1, description="异步任务 ID（或平台返回的 requestId）")
    qualifier: Optional[str] = Field(None, description="版本或别名（默认 LATEST）")
    region: Optional[str] = Field(
        None, description="目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"
    )


class ListAsyncTasksInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    function_name: str = Field(..., min_length=1, description="FC3 函数名")
    qualifier: Optional[str] = Field(None, description="版本或别名（默认 LATEST）")
    status: Optional[
        Literal[
            "Enqueued",
            "Dequeued",
            "Running",
            "Succeeded",
            "Failed",
            "Stopped",
            "Stopping",
            "Expired",
            "Retrying",
            "Invalid",
        ]
    ] = Field(None, description="按任务状态过滤")
    prefix: Optional[str] = Field(None, description="按 task_id 前缀过滤")
    limit: Optional[int] = Field(None, ge=1, le=100, description="返回数量上限（1～100）")
    next_token: Optional[str] = Field(None, description="分页令牌")
    started_time_begin: Optional[int] = Field(None, description="开始时间下限（毫秒时间戳）")
    started_time_end: Optional[int] = Field(None, description="开始时间上限（毫秒时间戳）")
    sort_order_by_time: Optional[Literal["asc", "desc"]] = Field(
        None, description="按时间排序方式（asc / desc）"
    )
    include_payload: Optional[bool] = Field(None, description="是否返回原始 taskPayload")
    region: Optional[str] = Field(
        None, description="目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"
    )


class StopAsyncTaskInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    function_name: str = Field(..., min_length=1, description="FC3 函数名")
    task_id: str = Field(..., min_length=1, description="要停止的异步任务 ID")
    qualifier: Optional[str] = Field(None, description="版本或别名（默认 LATEST）")
    region: Optional[str] = Field(
        None, description="目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"
    )


# ── 格式化辅助 ──


def _fmt_ms_ts(ts: Any) -> str:
    """将毫秒时间戳格式化为可读 UTC 时间字符串。"""
    if not ts:
        return "-"
    try:
        val = int(ts)
        if val <= 0:
            return "-"
        dt = datetime.fromtimestamp(val / 1000.0, tz=timezone.utc)
        return dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    except (TypeError, ValueError, OSError):
        return str(ts)


def _fmt_duration(ms: Any) -> str:
    if ms is None:
        return "-"
    try:
        val = int(ms)
        if val < 1000:
            return f"{val}ms"
        return f"{val / 1000.0:.2f}s"
    except (TypeError, ValueError):
        return str(ms)


# ── 工具实现 ──


async def invoke_async(args: InvokeAsyncInput) -> str:
    """异步提交 FC3 函数任务。"""
    try:
        client, cfg = _get_client(args.region)
        qualifier = cfg.resolve_qualifier(args.qualifier)
        result = await asyncio.to_thread(
            client.invoke_async,
            function_name=args.function_name,
            payload=args.payload,
            async_task_id=args.async_task_id,
            qualifier=qualifier,
        )
        if not result.get("success"):
            err = result.get("error", {})
            return f"❌ 异步提交失败：{err.get('Message', err)}"

        data = result["data"]
        return (
            f"✅ 异步任务已提交\n\n"
            f"| 属性 | 值 |\n"
            f"|------|-----|\n"
            f"| 函数名 | `{data.get('function_name', args.function_name)}` |\n"
            f"| 版本/别名 | `{data.get('qualifier', qualifier)}` |\n"
            f"| 任务 ID | `{data.get('task_id', '')}` |\n"
            f"| 请求 ID | `{data.get('request_id', '')}` |\n"
            f"| HTTP 状态 | {data.get('status_code', 202)} |"
        )
    except Exception as e:
        return f"❌ 异步提交失败：{e}"


async def invoke_sync(args: InvokeSyncInput) -> str:
    """同步调用 FC3 函数并等待返回。"""
    try:
        client, cfg = _get_client(args.region)
        qualifier = cfg.resolve_qualifier(args.qualifier)
        result = await asyncio.to_thread(
            client.invoke_sync,
            function_name=args.function_name,
            payload=args.payload,
            qualifier=qualifier,
        )
        if not result.get("success"):
            err = result.get("error", {})
            return f"❌ 同步调用失败：{err.get('Message', err)}"

        data = result["data"]
        body = data.get("body", "")
        lines = [
            "✅ 同步调用完成\n",
            "| 属性 | 值 |",
            "|------|-----|",
            f"| 函数名 | `{data.get('function_name', args.function_name)}` |",
            f"| 版本/别名 | `{data.get('qualifier', qualifier)}` |",
            f"| 请求 ID | `{data.get('request_id', '')}` |",
            f"| HTTP 状态 | {data.get('status_code', 200)} |",
        ]
        if body:
            lines.append(f"\n**返回结果**:\n```json\n{body}\n```")
        return "\n".join(lines)
    except Exception as e:
        return f"❌ 同步调用失败：{e}"


async def get_async_task(args: GetAsyncTaskInput) -> str:
    """查询单个异步任务状态、耗时、报错与事件轴。"""
    try:
        client, cfg = _get_client(args.region)
        qualifier = cfg.resolve_qualifier(args.qualifier)
        result = await asyncio.to_thread(
            client.get_async_task,
            function_name=args.function_name,
            task_id=args.task_id,
            qualifier=qualifier,
        )
        if not result.get("success"):
            err = result.get("error", {})
            return f"❌ 查询异步任务失败：{err.get('Message', err)}"

        data = result["data"]
        lines = [
            "✅ 异步任务详情\n",
            "| 属性 | 值 |",
            "|------|-----|",
            f"| 函数名 | `{args.function_name}` |",
            f"| 任务 ID | `{data.get('taskId', args.task_id)}` |",
            f"| 版本/别名 | `{data.get('qualifier', qualifier)}` |",
            f"| 状态 | **{data.get('status', '-')}** |",
            f"| 开始时间 | {_fmt_ms_ts(data.get('startedTime'))} |",
            f"| 结束时间 | {_fmt_ms_ts(data.get('endTime'))} |",
            f"| 耗时 | {_fmt_duration(data.get('durationMs'))} |",
            f"| 已重试次数 | {data.get('alreadyRetriedTimes', 0)} |",
            f"| 回调目标状态 | {data.get('destinationStatus') or '-'} |",
            f"| 实例 ID | `{data.get('instanceId') or '-'}` |",
        ]
        if data.get("taskErrorMessage"):
            lines.append(f"\n**错误信息**:\n```\n{data['taskErrorMessage']}\n```")
        if data.get("returnPayload"):
            lines.append(f"\n**返回载荷**:\n```json\n{data['returnPayload']}\n```")
        events = data.get("events") or []
        if events:
            lines.append(f"\n**事件时间轴（共 {len(events)} 条）**:")
            for ev in events:
                ts = _fmt_ms_ts(ev.get("timestamp"))
                status = ev.get("status", "")
                detail = ev.get("eventDetail") or ""
                suffix = f" — {detail}" if detail else ""
                lines.append(f"- `{ts}` **{status}**{suffix}")
        return "\n".join(lines)
    except Exception as e:
        return f"❌ 查询异步任务失败：{e}"


async def list_async_tasks(args: ListAsyncTasksInput) -> str:
    """分页列出函数的异步任务。"""
    try:
        client, cfg = _get_client(args.region)
        qualifier = cfg.resolve_qualifier(args.qualifier)
        result = await asyncio.to_thread(
            client.list_async_tasks,
            function_name=args.function_name,
            qualifier=qualifier,
            status=args.status,
            prefix=args.prefix,
            limit=args.limit,
            next_token=args.next_token,
            started_time_begin=args.started_time_begin,
            started_time_end=args.started_time_end,
            sort_order_by_time=args.sort_order_by_time,
            include_payload=args.include_payload,
        )
        if not result.get("success"):
            err = result.get("error", {})
            return f"❌ 查询异步任务列表失败：{err.get('Message', err)}"

        data = result["data"]
        tasks = data.get("tasks") or []
        if not tasks:
            return f"函数 `{args.function_name}`（`{qualifier}`）暂无匹配的异步任务"

        lines = [
            f"**异步任务列表 — `{args.function_name}`（`{qualifier}`，共 {len(tasks)} 条）**\n",
            "| # | 任务 ID | 状态 | 开始时间 | 耗时 | 重试 |",
            "|---|---------|------|----------|------|------|",
        ]
        for idx, item in enumerate(tasks, 1):
            lines.append(
                f"| {idx} | `{item.get('taskId', '')}` | {item.get('status', '-')} "
                f"| {_fmt_ms_ts(item.get('startedTime'))} "
                f"| {_fmt_duration(item.get('durationMs'))} "
                f"| {item.get('alreadyRetriedTimes', 0)} |"
            )

        if data.get("nextToken"):
            lines.append(f"\n> 📄 下一页 token: `{data['nextToken']}`")
        return "\n".join(lines)
    except Exception as e:
        return f"❌ 查询异步任务列表失败：{e}"


async def stop_async_task(args: StopAsyncTaskInput) -> str:
    """强停运行中或排队中的异步任务。"""
    try:
        client, cfg = _get_client(args.region)
        qualifier = cfg.resolve_qualifier(args.qualifier)
        result = await asyncio.to_thread(
            client.stop_async_task,
            function_name=args.function_name,
            task_id=args.task_id,
            qualifier=qualifier,
        )
        if not result.get("success"):
            err = result.get("error", {})
            return f"❌ 停止异步任务失败：{err.get('Message', err)}"

        data = result["data"]
        return (
            f"✅ 已提交停止指令\n\n"
            f"| 属性 | 值 |\n"
            f"|------|-----|\n"
            f"| 函数名 | `{data.get('function_name', args.function_name)}` |\n"
            f"| 版本/别名 | `{data.get('qualifier', qualifier)}` |\n"
            f"| 任务 ID | `{data.get('task_id', args.task_id)}` |\n"
            f"| 请求 ID | `{data.get('request_id', '')}` |"
        )
    except Exception as e:
        return f"❌ 停止异步任务失败：{e}"
