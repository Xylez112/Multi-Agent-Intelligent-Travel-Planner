"""Tool adapter registry with lightweight tracing support."""

import time
from typing import Any, Dict, List

from .base import BaseTool, ToolContext


class ToolAdapter:
    """Register and invoke tools through a shared interface."""

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    @staticmethod
    def _summarize_value(value: Any, max_len: int = 160) -> str:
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
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered")
        self._tools[tool.name] = tool

    async def call(self, tool_name: str, ctx: ToolContext, **kwargs) -> Any:
        tool = self._tools.get(tool_name)
        if tool is None:
            registered = sorted(self._tools.keys())
            raise ValueError(f"Unknown tool '{tool_name}'. Registered tools: {registered}")

        started_at = time.perf_counter()
        try:
            result = await tool.execute(ctx, **kwargs)
        except Exception as exc:
            latency_ms = int((time.perf_counter() - started_at) * 1000)
            self._emit_trace(
                ctx,
                tool_name=tool_name,
                kwargs=kwargs,
                success=False,
                latency_ms=latency_ms,
                error=str(exc),
            )
            raise

        latency_ms = int((time.perf_counter() - started_at) * 1000)
        self._emit_trace(
            ctx,
            tool_name=tool_name,
            kwargs=kwargs,
            success=True,
            latency_ms=latency_ms,
            output=result,
        )
        return result

    def list_tools(self) -> List[str]:
        return sorted(self._tools.keys())

    def get_tool(self, tool_name: str) -> BaseTool | None:
        return self._tools.get(tool_name)
