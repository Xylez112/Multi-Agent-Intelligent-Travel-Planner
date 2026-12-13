"""酒店搜索工具"""

import asyncio

from .base import BaseTool, ToolContext


class HotelSearchTool(BaseTool):
    """通过酒店 Agent 搜索指定城市的酒店。

    输入: city, accommodation
    输出: 酒店列表文本
    """

    name = "hotel_search"
    description = "通过酒店 Agent 搜索城市酒店"

    def __init__(self, hotel_agent):
        """
        Args:
            hotel_agent: hello_agents SimpleAgent 实例，绑定了地图文本搜索工具
        """
        self._agent = hotel_agent

    async def execute(self, ctx: ToolContext, *, city: str, accommodation: str) -> str:
        """执行酒店搜索。

        Args:
            ctx: 工具上下文（使用 ctx.lang_hint）
            city: 城市名
            accommodation: 住宿偏好（如 "经济型酒店"）
        """
        query = f"请搜索{city}的{accommodation}酒店{ctx.lang_hint}"
        print(f"  🏨 [HOTEL_TOOL] 正在搜索 {city} 酒店 (偏好={accommodation})")
        return await asyncio.to_thread(self._agent.run, query)
