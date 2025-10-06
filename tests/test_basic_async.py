# tests/test_basic_async.py
import pytest
import asyncio


class TestAsyncSupport:
    """测试异步支持"""

    @pytest.mark.asyncio
    async def test_basic_async_function(self):
        """测试基本异步函数"""
        await asyncio.sleep(0.01)
        assert True

    @pytest.mark.asyncio
    async def test_async_with_return_value(self):
        """测试带返回值的异步函数"""

        async def async_add(a, b):
            await asyncio.sleep(0.01)
            return a + b

        result = await async_add(2, 3)
        assert result == 5