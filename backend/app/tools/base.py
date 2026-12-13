"""工具基类与执行上下文"""

from abc import ABC, abstractmethod
from typing import Any, Callable, Optional


class ToolContext:
    """工具执行上下文，透传 LLM、地图供应商、语言等共享状态。

    每个工具通过 ctx 获取自己需要的环境信息，而不直接依赖全局配置。
    """

    def __init__(
        self,
        llm: Any = None,
        map_provider: str = "amap",
        language: str = "zh",
        task_id: str = "",
        trace_hook: Optional[Callable[[dict], None]] = None,
    ):
        self.llm = llm
        self.map_provider = map_provider
        self.language = language
        self.task_id = task_id
        self.trace_hook = trace_hook

    @property
    def lang_hint(self) -> str:
        """根据语言生成附加到 Agent 查询后的提示。

        中文留空，其他语言追加 "Please respond in English/Japanese/…"
        """
        _lang = (self.language or "zh").strip().lower().split("-")[0]
        if _lang == "zh":
            return ""
        _lang_names = {
            "en": "English",
            "ja": "Japanese",
            "ko": "Korean",
            "fr": "French",
            "de": "German",
            "es": "Spanish",
        }
        target = _lang_names.get(_lang, _lang)
        return f" Please respond in {target}."

    def emit_trace(self, event: dict) -> None:
        """Forward a tool trace event to the caller when tracing is enabled."""
        if self.trace_hook is None:
            return
        self.trace_hook(event)


class BaseTool(ABC):
    """所有工具的抽象基类。

    每个工具必须定义 name 和 execute 方法。
    ToolAdapter 通过 name 发现和调用工具。
    """

    name: str = ""
    description: str = ""

    @abstractmethod
    async def execute(self, ctx: ToolContext, **kwargs) -> Any:
        """统一执行入口。

        Args:
            ctx: 工具执行上下文（LLM、地图供应商、语言等）
            **kwargs: 工具特有的参数

        Returns:
            工具执行结果
        """
        ...
