"""Tool Adapter 模块 — 统一工具接口与注册中心"""

from .base import BaseTool, ToolContext
from .tracing_tool_adapter import ToolAdapter
from .xhs_search_tool import XhsSearchTool
from .weather_query_tool import WeatherQueryTool, fallback_amap_weather
from .hotel_search_tool import HotelSearchTool
from .plan_generate_tool import PlanGenerateTool

__all__ = [
    "BaseTool",
    "ToolContext",
    "ToolAdapter",
    "XhsSearchTool",
    "WeatherQueryTool",
    "fallback_amap_weather",
    "HotelSearchTool",
    "PlanGenerateTool",
]
