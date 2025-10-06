# src/app.py
import os
import sys
import logging
import asyncio
from flask import Flask, request, jsonify

# 添加项目根目录到 Python 路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from src.config import get_config
    from src.plugin.weather import get_weather_plugin
    from src.utils.env_loader import load_environment
    from src.utils.helpers import verify_signature
except ImportError as e:
    print(f"导入错误: {e}")
    print(f"当前 Python 路径: {sys.path}")
    raise

# 加载环境变量
load_environment()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# 在 create_app() 函数中添加清理逻辑
def create_app():
    """创建 Flask 应用"""
    app = Flask(__name__)

    # 获取配置
    config = get_config()
    app.config.from_object(config)

    # 初始化插件
    initialize_plugins(app)

    # 注册路由
    register_routes(app)

    # 注册清理函数
    @app.teardown_appcontext
    def close_plugins(error):
        """在应用上下文销毁时清理插件资源"""
        if hasattr(app, 'weather_plugin'):
            try:
                # 注意：这里需要同步运行异步清理函数
                asyncio.run(app.weather_plugin.close())
            except Exception as e:
                logger.error(f"清理插件资源时出错: {e}")

    logger.info("Flask 应用初始化完成")
    return app


def initialize_plugins(app):
    """初始化插件"""
    config_dict = app.config

    try:
        # 初始化天气插件
        weather_plugin = get_weather_plugin()
        weather_plugin.initialize(config_dict)
        app.weather_plugin = weather_plugin
        logger.info("天气插件初始化完成")
    except Exception as e:
        logger.error(f"插件初始化失败: {str(e)}")
        raise


def register_routes(app):
    """注册路由"""

    @app.route('/')
    def index():
        return jsonify({"message": "Coze Weather Plugin API"})

    @app.route('/health')
    def health_check():
        return jsonify({"status": "healthy"})

    @app.route('/coze/webhook', methods=['POST'])
    def handle_webhook():
        """
        处理 Coze webhook 请求 - 同步版本
        """
        try:
            # 检查 Content-Type
            if not request.is_json:
                return jsonify({
                    "success": False,
                    "message": "Content-Type 必须是 application/json"
                }), 400

            # 获取 JSON 数据，使用 silent=True 避免解析错误抛出异常
            payload = request.get_json(silent=True, force=True)

            # 检查 JSON 解析是否成功
            if payload is None:
                return jsonify({
                    "success": False,
                    "message": "无效的 JSON 格式"
                }), 400

            # 空字典是有效的 JSON，应该继续处理
            # 处理插件请求
            plugin_name = payload.get('plugin', 'weather')
            plugin_data = payload.get('data', {})

            # 使用 asyncio.run 运行异步代码
            if plugin_name == 'weather':
                result = asyncio.run(app.weather_plugin.process(plugin_data))
            else:
                result = {"success": False, "message": f"未知插件: {plugin_name}"}

            # 业务逻辑错误应该返回 200，因为请求本身是有效的
            return jsonify(result)

        except Exception as e:
            logger.error(f"Webhook 处理错误: {str(e)}")
            return jsonify({
                "success": False,
                "message": "服务器内部错误"
            }), 500

    @app.route('/weather/query', methods=['POST'])
    def direct_weather_query():
        """直接天气查询接口"""
        try:
            # 检查 Content-Type
            if not request.is_json:
                return jsonify({
                    "success": False,
                    "message": "Content-Type 必须是 application/json"
                }), 400

            # 获取 JSON 数据
            data = request.get_json(silent=True, force=True)

            # 检查 JSON 解析是否成功
            if data is None:
                return jsonify({
                    "success": False,
                    "message": "无效的 JSON 格式"
                }), 400

            city = data.get('city', '').strip()

            if not city:
                return jsonify({
                    "success": False,
                    "message": "城市参数不能为空"
                }), 400

            # 使用 asyncio.run 运行异步代码
            result = asyncio.run(app.weather_plugin.process({"city": city}))
            return jsonify(result)

        except Exception as e:
            logger.error(f"直接天气查询错误: {str(e)}")
            return jsonify({
                "success": False,
                "message": "查询失败"
            }), 500


# 创建应用实例
app = create_app()

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=app.config.get('PORT', 5000),
        debug=app.config.get('DEBUG', False)
    )