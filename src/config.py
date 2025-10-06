import os
from typing import Dict, Any
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Config:
    """
    Coze 插件基础配置类
    从环境变量读取配置，提供默认值
    """

    # Flask 基础配置
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-for-coze-plugin')
    PORT = int(os.getenv('PORT', '5000'))

    # Coze 插件特定配置
    COZE_WEBHOOK_SECRET = os.getenv('COZE_WEBHOOK_SECRET', '')
    WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', 'test-key')
    API_TIMEOUT = int(os.getenv('API_TIMEOUT', '30'))

    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    @classmethod
    def validate(cls) -> bool:
        """
        验证必要配置是否完整
        在实际项目中，这里应该检查所有必需的配置
        """
        required_configs = ['COZE_WEBHOOK_SECRET']
        missing = [config for config in required_configs if not getattr(cls, config)]

        if missing:
            raise ValueError(f"缺少必要的环境变量: {', '.join(missing)}")

        return True

    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """将配置转换为字典（用于调试和日志）"""
        return {
            key: value for key, value in cls.__dict__.items()
            if not key.startswith('_') and not callable(value)
        }

    @classmethod
    def print_config(cls):
        """打印配置信息（用于调试）"""
        config_dict = cls.to_dict()
        # 隐藏敏感信息
        for key in ['COZE_WEBHOOK_SECRET', 'WEATHER_API_KEY', 'SECRET_KEY']:
            if key in config_dict and config_dict[key]:
                config_dict[key] = '***' + config_dict[key][-4:]

        print("当前配置:")
        for key, value in config_dict.items():
            print(f"  {key}: {value}")


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    LOG_LEVEL = 'WARNING'


class TestingConfig(Config):
    """测试环境配置"""
    DEBUG = True
    TESTING = True
    COZE_WEBHOOK_SECRET = 'test-secret'
    WEATHER_API_KEY = 'test-key'


# 配置映射
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(env: str = None) -> Config:
    """
    获取指定环境的配置

    Args:
        env: 环境名称 ('development', 'production', 'testing')

    Returns:
        配置类实例
    """
    if env is None:
        env = os.getenv('FLASK_ENV', 'default')

    return config.get(env, config['default'])
