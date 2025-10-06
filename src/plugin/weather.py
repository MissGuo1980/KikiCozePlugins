# src/plugin/weather.py
import logging
import aiohttp
import asyncio
from typing import Dict, Any, Optional
from .base import BasePlugin

logger = logging.getLogger(__name__)


class WeatherPlugin(BasePlugin):
    """
    天气查询 Coze 插件
    """

    def __init__(self):
        super().__init__(name="weather", version="1.0.0")
        self._session: Optional[aiohttp.ClientSession] = None
        self.api_key: Optional[str] = None
        self.base_url: Optional[str] = None
        self.timeout: int = 30

    def _setup(self) -> None:
        """设置天气插件（不创建异步会话）"""
        self.api_key = self.config.get('WEATHER_API_KEY')
        self.base_url = self.config.get('WEATHER_API_BASE_URL', 'https://api.weatherapi.com/v1')
        self.timeout = self.config.get('API_TIMEOUT', 30)

        if not self.api_key:
            raise ValueError("天气 API 密钥未配置")

        logger.info(f"天气插件已配置，使用 API: {self.base_url}")

    @property
    def session(self) -> aiohttp.ClientSession:
        """获取或创建 ClientSession（延迟创建）"""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            )
            logger.debug("创建了新的 aiohttp ClientSession")
        return self._session

    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理天气查询请求 - 异步版本
        """
        if not self._initialized:
            return self.create_response(
                success=False,
                message="插件未初始化",
                error_code="PLUGIN_NOT_INITIALIZED"
            )

        try:
            city = data.get('city', '').strip()
            if not city:
                return self.create_response(
                    success=False,
                    message="城市参数不能为空",
                    error_code="MISSING_CITY"
                )

            # 获取天气数据
            weather_data = await self._fetch_weather_data(city)

            return self.create_response(
                success=True,
                data=weather_data,
                message=f"获取 {city} 天气信息成功"
            )

        except asyncio.TimeoutError:
            logger.error(f"天气 API 请求超时: {city}")
            return self.create_response(
                success=False,
                message="天气服务响应超时",
                error_code="SERVICE_TIMEOUT"
            )
        except Exception as e:
            logger.error(f"获取天气数据失败: {str(e)}")
            return self.create_response(
                success=False,
                message="天气服务暂时不可用",
                error_code="SERVICE_UNAVAILABLE"
            )

    async def _fetch_weather_data(self, city: str) -> Dict[str, Any]:
        """
        从天气 API 获取数据
        """
        # 注意：这里使用模拟数据，实际项目中应该调用真实 API
        # 实际实现示例：
        # url = f"{self.base_url}/current.json?key={self.api_key}&q={city}"
        # async with self.session.get(url) as response:
        #     if response.status == 200:
        #         data = await response.json()
        #         return self._format_weather_data(data)
        #     else:
        #         raise Exception(f"API 返回错误: {response.status}")

        # 模拟 API 调用延迟
        await asyncio.sleep(0.1)

        # 返回模拟数据
        return {
            "location": {
                "name": city,
                "country": "中国",
                "localtime": "2024-01-01 10:00"
            },
            "current": {
                "temp_c": 25,
                "temp_f": 77,
                "condition": {
                    "text": "晴朗",
                    "icon": "//cdn.weatherapi.com/weather/64x64/day/113.png"
                },
                "wind_kph": 12.3,
                "wind_degree": 180,
                "wind_dir": "S",
                "humidity": 65,
                "cloud": 0,
                "feelslike_c": 26.2,
                "uv": 6.0
            }
        }

    def _format_weather_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        格式化天气数据为标准格式
        """
        return {
            "city": raw_data.get("location", {}).get("name", ""),
            "temperature": raw_data.get("current", {}).get("temp_c", 0),
            "condition": raw_data.get("current", {}).get("condition", {}).get("text", ""),
            "humidity": raw_data.get("current", {}).get("humidity", 0),
            "wind_speed": raw_data.get("current", {}).get("wind_kph", 0),
            "feels_like": raw_data.get("current", {}).get("feelslike_c", 0),
            "update_time": raw_data.get("current", {}).get("last_updated", "")
        }

    async def close(self):
        """清理资源"""
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None
            logger.info("天气插件资源已清理")


# 创建插件实例（单例模式）
_weather_plugin_instance = None


def get_weather_plugin() -> WeatherPlugin:
    """获取天气插件实例"""
    global _weather_plugin_instance
    if _weather_plugin_instance is None:
        _weather_plugin_instance = WeatherPlugin()
    return _weather_plugin_instance