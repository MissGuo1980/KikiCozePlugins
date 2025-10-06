# tests/conftest.py
import pytest
import sys
import os
import asyncio
from pathlib import Path

# 获取项目根目录
project_root = Path(__file__).parent.parent

# 添加项目根目录到 Python 路径
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 设置测试环境变量
os.environ['FLASK_ENV'] = 'testing'
os.environ['TESTING'] = 'true'

try:
    from src.utils.env_loader import load_environment
except ImportError:
    print("警告: 使用简化的环境加载器")
    from dotenv import load_dotenv


    def load_environment(env_file=None):
        if env_file and os.path.exists(env_file):
            load_dotenv(env_file)
            return True
        elif os.path.exists('.env.testing'):
            load_dotenv('.env.testing')
            return True
        elif os.path.exists('.env'):
            load_dotenv('.env')
            return True
        return False

# 加载环境变量
load_environment()

try:
    from src.app import create_app
except ImportError as e:
    print(f"导入错误: {e}")
    print(f"当前工作目录: {os.getcwd()}")
    print(f"Python 路径: {sys.path}")
    raise


@pytest.fixture
def app():
    """创建测试应用"""
    app = create_app()

    # 更新测试配置
    app.config.update({
        'TESTING': True,
        'SECRET_KEY': 'test-secret-key-for-pytest',
        'COZE_WEBHOOK_SECRET': 'test-webhook-secret',
        'WEATHER_API_KEY': 'test-weather-api-key',
        'DEBUG': True
    })

    yield app

    # 测试结束后清理资源
    if hasattr(app, 'weather_plugin'):
        try:
            # 同步运行异步清理函数
            asyncio.run(app.weather_plugin.close())
        except Exception as e:
            print(f"清理插件资源时出错: {e}")


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture(scope="session")
def event_loop():
    """为异步测试提供事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()