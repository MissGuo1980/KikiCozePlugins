import pytest
import asyncio


class TestWeatherPlugin:
    """天气插件测试"""

    def test_plugin_initialization(self, app):
        """测试插件初始化"""
        assert hasattr(app, 'weather_plugin')
        assert app.weather_plugin is not None
        assert app.weather_plugin._initialized == True

    def test_plugin_health_check(self, app):
        """测试插件健康检查"""
        health_info = app.weather_plugin.health_check()
        assert health_info['status'] == 'healthy'
        assert health_info['plugin'] == 'weather'
        assert health_info['initialized'] == True

    @pytest.mark.asyncio
    async def test_weather_query_success(self, app):
        """测试成功的天气查询"""
        test_data = {"city": "北京"}
        result = await app.weather_plugin.process(test_data)

        assert result['success'] == True
        assert 'data' in result
        assert result['message'] == "获取 北京 天气信息成功"

        # 验证返回的数据结构
        weather_data = result['data']
        assert 'location' in weather_data
        assert 'current' in weather_data

    @pytest.mark.asyncio
    async def test_weather_query_missing_city(self, app):
        """测试缺少城市参数的天气查询"""
        test_data = {}
        result = await app.weather_plugin.process(test_data)

        assert result['success'] == False
        assert result['error_code'] == 'MISSING_CITY'
        assert '城市参数不能为空' in result['message']


class TestWeatherPluginSync:
    """天气插件同步测试（备用方案）"""

    def test_weather_query_sync_wrapper(self, app):
        """使用同步包装器测试异步函数"""

        async def run_test():
            test_data = {"city": "北京"}
            return await app.weather_plugin.process(test_data)

        result = asyncio.run(run_test())
        assert result['success'] == True

    def test_weather_query_missing_city_sync_wrapper(self, app):
        """使用同步包装器测试缺少城市参数的情况"""

        async def run_test():
            test_data = {}
            return await app.weather_plugin.process(test_data)

        result = asyncio.run(run_test())
        assert result['success'] == False