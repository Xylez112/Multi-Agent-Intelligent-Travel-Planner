"""行程规划生成工具"""

import asyncio
import os
from typing import Any, Callable

from ..models.schemas import TripPlan, TripRequest
from .base import BaseTool, ToolContext


class PlanGenerateTool(BaseTool):
    """拼装所有城市信息，调用 LLM 生成完整 TripPlan JSON。

    输入: request, attractions, weather, hotels (均为 Dict[str, str])
    输出: TripPlan Pydantic 对象

    内部流程:
        1. _build_query() — 拼装 planner prompt
        2. _run_with_retry() — LLM 生成 JSON，超时自动重试
        3. _parse() — 多层 JSON 清洗 + Pydantic 转换
    """

    name = "plan_generate"
    description = "拼装景点/天气/酒店信息，LLM 生成 TripPlan JSON（超时重试 + 多层清洗）"

    def __init__(
        self,
        planner_agent,
        build_query_fn: Callable,
        run_with_retry_fn: Callable,
        parse_fn: Callable[..., TripPlan],
    ):
        """
        Args:
            planner_agent: hello_agents SimpleAgent（无工具）
            build_query_fn: 拼装 planner prompt 的函数
            run_with_retry_fn: 带超时重试的运行函数
            parse_fn: JSON 解析 + Pydantic 转换函数
        """
        self._agent = planner_agent
        self._build_query = build_query_fn
        self._run_with_retry = run_with_retry_fn
        self._parse = parse_fn

    async def execute(
        self,
        ctx: ToolContext,
        *,
        request: TripRequest,
        attractions: dict,
        weather: dict,
        hotels: dict,
    ) -> TripPlan:
        """执行行程规划。

        Args:
            ctx: 工具上下文
            request: 原始旅行请求
            attractions: {city_name: 景点搜索结果文本}
            weather: {city_name: 天气查询结果文本}
            hotels: {city_name: 酒店搜索结果文本}

        Returns:
            完整的 TripPlan 对象
        """
        print(f"  📋 [PLAN_TOOL] 正在生成旅行计划...")
        response = await self._run_with_retry(request, attractions, weather, hotels)
        return self._parse(response, request)
