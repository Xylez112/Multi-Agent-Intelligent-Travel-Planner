"""小红书景点搜索工具"""

import asyncio

from .base import BaseTool, ToolContext


class XhsSearchTool(BaseTool):
    """从小红书搜索游记，LLM 提纯景点，补经纬度。

    输入: city, keywords
    输出: 结构化景点文本（含坐标）
    """

    name = "xhs_search"
    description = "从小红书搜游记 → LLM 提纯景点 JSON → 地理编码补坐标"

    async def execute(self, ctx: ToolContext, *, city: str, keywords: str) -> str:
        """执行小红书景点搜索。

        Args:
            ctx: 工具上下文（使用 ctx.language）
            city: 城市名
            keywords: 搜索关键词（如 "历史文化"）
        """
        # 延迟导入，避免循环依赖
        from ..services.xhs_service import search_xhs_attractions

        print(f"  🔍 [XHS_TOOL] 正在搜索 {city} 的景点 (关键词={keywords})")
        return await asyncio.to_thread(
            search_xhs_attractions, city, keywords, ctx.language
        )
