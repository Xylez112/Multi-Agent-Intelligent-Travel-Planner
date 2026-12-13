"""天气查询工具（含 Google → 高德降级）"""

import asyncio
import json

import httpx

from .base import BaseTool, ToolContext

# 天气查询失败关键词（用于判断是否需要降级）
_WEATHER_FAIL_KEYWORDS = (
    "无法", "失败", "错误", "error", "unknown",
    "抱歉", "sorry", "不能", "cannot",
)


async def fallback_amap_weather(city: str) -> str:
    """高德天气 REST API 降级备选。

    跳过 MCP Agent，直接用 httpx 请求高德天气 API。
    城市名中的国家/省份前缀（如 "中国-北京"）会被自动去除。

    Args:
        city: 城市名

    Returns:
        天气信息文本
    """
    from ..config import get_settings

    settings = get_settings()
    amap_key = settings.vite_amap_web_key
    if not amap_key:
        return "高德 Web Key 未配置，无法降级查询天气"

    clean_city = city.split("-")[-1].strip()
    url = "https://restapi.amap.com/v3/weather/weatherInfo"
    params = {
        "key": amap_key,
        "city": clean_city,
        "extensions": "all",
        "output": "JSON",
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url, params=params)
            data = resp.json()
        forecasts = data.get("forecasts", [])
        if not forecasts:
            return f"高德天气 API 无预报数据: {json.dumps(data, ensure_ascii=False)}"
        casts = forecasts[0].get("casts", [])
        result_lines = []
        for c in casts:
            result_lines.append(
                f"{c.get('date', '')}: 白天{c.get('dayweather', '')} {c.get('daytemp', '')}°C, "
                f"夜间{c.get('nightweather', '')} {c.get('nighttemp', '')}°C, "
                f"{c.get('daywind', '')}风 {c.get('daypower', '')}"
            )
        return "\n".join(result_lines) if result_lines else json.dumps(data, ensure_ascii=False)
    except Exception as e:
        return f"高德天气降级 HTTP 请求失败: {e}"


class WeatherQueryTool(BaseTool):
    """通过天气 Agent 查询城市天气，Google 失败时自动降级到高德。

    输入: city
    输出: 天气信息文本
    """

    name = "weather_query"
    description = "通过天气 Agent 查城市天气，Google 供应商下自动降级到高德 REST API"

    def __init__(self, weather_agent):
        """
        Args:
            weather_agent: hello_agents SimpleAgent 实例，绑定了地图天气工具
        """
        self._agent = weather_agent

    async def execute(self, ctx: ToolContext, *, city: str) -> str:
        """执行天气查询。

        如果当前地图供应商是 Google 且 Agent 返回失败信息，
        自动降级到高德 REST API。

        Args:
            ctx: 工具上下文（使用 ctx.map_provider, ctx.lang_hint）
            city: 城市名
        """
        query = f"请查询{city}的天气信息{ctx.lang_hint}"
        print(f"  🌤️ [WEATHER_TOOL] 正在查询 {city} 天气 (供应商={ctx.map_provider})")

        response = await asyncio.to_thread(self._agent.run, query)

        # Google 地图供应商下的降级逻辑
        if ctx.map_provider == "google" and any(
            kw in response.lower() for kw in _WEATHER_FAIL_KEYWORDS
        ):
            print(f"  ⚠️ [WEATHER_TOOL] {city} Google 天气失败，降级到高德 REST API...")
            try:
                response = await fallback_amap_weather(city)
                print(f"  ✅ [WEATHER_TOOL] {city} 高德天气降级成功")
            except Exception as exc:
                print(f"  ❌ [WEATHER_TOOL] {city} 高德天气降级也失败: {exc}")

        return response
