"""Tool Adapter 注册中心"""

import time
from typing import Any, Dict, List

from .base import BaseTool, ToolContext


class ToolAdapter:
    """工具注册与调用中心。

    用法:
        adapter = ToolAdapter()
        adapter.register(XhsSearchTool())
        result = await adapter.call("xhs_search", ctx, city="北京", keywords="历史文化")
    """

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    @staticmethod
    def _summarize_value(value: Any, max_len: int = 160) -> str:
        """Return a short summary for tool traces."""
        if value is None:
            text = "None"
        elif isinstance(value, str):
            text = value.replace("\n", " ").strip()
        elif isinstance(value, dict):
            text = f"dict(keys={list(value.keys())[:6]})"
        elif isinstance(value, list):
            text = f"list(len={len(value)})"
        elif hasattr(value, "model_dump"):
            dumped = value.model_dump()
            text = f"{value.__class__.__name__}(keys={list(dumped.keys())[:6]})"
        else:
            text = repr(value)
        return text if len(text) <= max_len else text[: max_len - 3] + "..."

    def _emit_trace(
        self,
        ctx: ToolContext,
        *,
        tool_name: str,
        kwargs: dict,
        success: bool,
        latency_ms: int,
        output: Any = None,
        error: str | None = None,
    ) -> None:
        event = {
            "task_id": ctx.task_id,
            "tool_name": tool_name,
            "success": success,
            "latency_ms": latency_ms,
            "input_summary": {
                key: self._summarize_value(value, max_len=80)
                for key, value in kwargs.items()
            },
            "output_summary": self._summarize_value(output),
            "error": error,
        }
        ctx.emit_trace(event)

    def register(self, tool: BaseTool) -> None:
        """注册一个工具。

        Args:
            tool: 实现了 BaseTool 接口的工具实例

        Raises:
            ValueError: 如果同名工具已注册
        """
        if tool.name in self._tools:
            raise ValueError(f"工具 '{tool.name}' 已注册，请先取消注册")
        self._tools[tool.name] = tool

    async def call(self, tool_name: str, ctx: ToolContext, **kwargs) -> Any:
        """按名称调用工具。

        Args:
            tool_name: 工具名（如 "xhs_search"）
            ctx: 工具执行上下文
            **kwargs: 传递给工具 execute() 的特定参数

        Returns:
            工具执行结果

        Raises:
            ValueError: 工具名未注册
        """
        tool = self._tools.get(tool_name)
        if tool is None:
            registered = sorted(self._tools.keys())
            raise ValueError(
                f"未知工具: '{tool_name}'。已注册的工具: {registered}"
            )
        return await tool.execute(ctx, **kwargs)

    def list_tools(self) -> List[str]:
        """列出所有已注册的工具名。"""
        return sorted(self._tools.keys())

    def get_tool(self, tool_name: str) -> BaseTool | None:
        """按名称获取工具实例。"""
        return self._tools.get(tool_name)
