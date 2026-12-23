"""阿里云 FC 3.0 MCP Server 主入口"""

from __future__ import annotations

import os
from typing import Annotated, Any, Dict, Literal, Optional, Union

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from . import __version__
from .tools import tasks

mcp = MCPServer(
    "fc3_mcp",
    instructions=(
        "阿里云 FC 3.0 (Function Compute) MCP Server。"
        "提供函数同步/异步调用及异步任务管理（提交、查询状态、分页列表、停止任务）功能。"
    ),
    version=__version__,
)


@mcp.tool(
    name="fc_invoke_async",
    annotations=ToolAnnotations(
        title="异步提交 FC3 函数任务",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=False,
        open_world_hint=True,
    ),
)
async def tool_invoke_async(
    function_name: Annotated[str, "FC3 函数名"],
    payload: Annotated[
        Optional[Union[Dict[str, Any], str]],
        "传入函数的事件载荷（JSON 字典或字符串）",
    ] = None,
    async_task_id: Annotated[
        Optional[str],
        "自定义异步任务 ID（可选，用于幂等防重；不传则自动返回平台 requestId）",
    ] = None,
    qualifier: Annotated[Optional[str], "版本或别名（默认 LATEST）"] = None,
    region: Annotated[Optional[str], "目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"] = None,
) -> str:
    """异步调用 FC3 函数（x-fc-invocation-type: Async），立即返回 task_id / request_id。"""
    return await tasks.invoke_async(
        tasks.InvokeAsyncInput(
            function_name=function_name,
            payload=payload,
            async_task_id=async_task_id,
            qualifier=qualifier,
            region=region,
        )
    )


@mcp.tool(
    name="fc_invoke_sync",
    annotations=ToolAnnotations(
        title="同步调用 FC3 函数",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=False,
        open_world_hint=True,
    ),
)
async def tool_invoke_sync(
    function_name: Annotated[str, "FC3 函数名"],
    payload: Annotated[
        Optional[Union[Dict[str, Any], str]],
        "传入函数的事件载荷（JSON 字典或字符串）",
    ] = None,
    qualifier: Annotated[Optional[str], "版本或别名（默认 LATEST）"] = None,
    region: Annotated[Optional[str], "目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"] = None,
) -> str:
    """同步调用 FC3 函数（适合短耗时查询，如 action=get），等待执行完成并返回响应体。"""
    return await tasks.invoke_sync(
        tasks.InvokeSyncInput(
            function_name=function_name,
            payload=payload,
            qualifier=qualifier,
            region=region,
        )
    )


@mcp.tool(
    name="fc_get_async_task",
    annotations=ToolAnnotations(
        title="查询 FC3 异步任务状态",
        read_only_hint=True,
        destructive_hint=False,
        idempotent_hint=True,
        open_world_hint=True,
    ),
)
async def tool_get_async_task(
    function_name: Annotated[str, "FC3 函数名"],
    task_id: Annotated[str, "异步任务 ID（或平台返回的 requestId）"],
    qualifier: Annotated[Optional[str], "版本或别名（默认 LATEST）"] = None,
    region: Annotated[Optional[str], "目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"] = None,
) -> str:
    """查询单个 FC3 异步任务的状态、起止时间、耗时、错误信息与事件时间轴。"""
    return await tasks.get_async_task(
        tasks.GetAsyncTaskInput(
            function_name=function_name,
            task_id=task_id,
            qualifier=qualifier,
            region=region,
        )
    )


@mcp.tool(
    name="fc_list_async_tasks",
    annotations=ToolAnnotations(
        title="查询 FC3 异步任务列表",
        read_only_hint=True,
        destructive_hint=False,
        idempotent_hint=True,
        open_world_hint=True,
    ),
)
async def tool_list_async_tasks(
    function_name: Annotated[str, "FC3 函数名"],
    qualifier: Annotated[Optional[str], "版本或别名（默认 LATEST）"] = None,
    status: Annotated[
        Optional[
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
        ],
        "按任务状态过滤",
    ] = None,
    prefix: Annotated[Optional[str], "按 task_id 前缀过滤"] = None,
    limit: Annotated[Optional[int], "返回数量上限（1～100）"] = None,
    next_token: Annotated[Optional[str], "分页令牌"] = None,
    started_time_begin: Annotated[Optional[int], "开始时间下限（毫秒时间戳）"] = None,
    started_time_end: Annotated[Optional[int], "开始时间上限（毫秒时间戳）"] = None,
    sort_order_by_time: Annotated[
        Optional[Literal["asc", "desc"]], "按时间排序方式（asc / desc）"
    ] = None,
    include_payload: Annotated[Optional[bool], "是否返回原始 taskPayload"] = None,
    region: Annotated[Optional[str], "目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"] = None,
) -> str:
    """按状态、前缀或时间范围分页列出 FC3 函数的异步任务。"""
    return await tasks.list_async_tasks(
        tasks.ListAsyncTasksInput(
            function_name=function_name,
            qualifier=qualifier,
            status=status,
            prefix=prefix,
            limit=limit,
            next_token=next_token,
            started_time_begin=started_time_begin,
            started_time_end=started_time_end,
            sort_order_by_time=sort_order_by_time,
            include_payload=include_payload,
            region=region,
        )
    )


@mcp.tool(
    name="fc_stop_async_task",
    annotations=ToolAnnotations(
        title="停止 FC3 异步任务",
        read_only_hint=False,
        destructive_hint=True,
        idempotent_hint=False,
        open_world_hint=True,
    ),
)
async def tool_stop_async_task(
    function_name: Annotated[str, "FC3 函数名"],
    task_id: Annotated[str, "要停止的异步任务 ID"],
    qualifier: Annotated[Optional[str], "版本或别名（默认 LATEST）"] = None,
    region: Annotated[Optional[str], "目标地域（可选，覆盖默认 ALIBABA_CLOUD_REGION）"] = None,
) -> str:
    """强制停止正在执行或排队中的 FC3 异步任务。"""
    return await tasks.stop_async_task(
        tasks.StopAsyncTaskInput(
            function_name=function_name,
            task_id=task_id,
            qualifier=qualifier,
            region=region,
        )
    )


def main() -> None:
    transport = os.getenv("MCP_TRANSPORT", "stdio")
    if transport == "streamable-http":
        mcp.run(
            transport="streamable-http",
            host=os.getenv("MCP_HOST", "127.0.0.1"),
            port=int(os.getenv("MCP_PORT", "8000")),
        )
    else:
        mcp.run()


if __name__ == "__main__":
    main()
