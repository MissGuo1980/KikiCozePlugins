#!/usr/bin/env python3
"""
测试异步环境配置
"""

import sys
import os
import pytest
import asyncio

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)


async def simple_async_function():
    """简单的异步函数用于测试"""
    await asyncio.sleep(0.1)
    return "async works"


def test_asyncio_installation():
    """测试 asyncio 是否正常工作"""
    result = asyncio.run(simple_async_function())
    assert result == "async works"
    print("✅ asyncio 测试通过")


def test_pytest_asyncio_installation():
    """测试 pytest-asyncio 是否安装"""
    try:
        import pytest_asyncio
        print("✅ pytest-asyncio 已安装")
        return True
    except ImportError:
        print("❌ pytest-asyncio 未安装")
        return False


if __name__ == '__main__':
    print("测试异步环境配置...")

    # 测试 asyncio
    test_asyncio_installation()

    # 测试 pytest-asyncio
    if test_pytest_asyncio_installation():
        print("所有异步测试依赖已正确安装")
    else:
        print("请运行: pip install pytest-asyncio")
        sys.exit(1)