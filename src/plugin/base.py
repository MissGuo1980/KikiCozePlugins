from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class BasePlugin(ABC):
    """
    Coze 插件基类
    所有 Coze 插件都应该继承这个基类
    """

    def __init__(self, name: str, version: str = "1.0.0"):
        self.name = name
        self.version = version
        self._initialized = False
        self.logger = logging.getLogger(f"plugin.{name}")

    def initialize(self, config: Dict[str, Any]) -> None:
        """
        初始化插件

        Args:
            config: 插件配置字典
        """
        try:
            self.config = config
            self._setup()
            self._initialized = True
            self.logger.info(f"插件 {self.name} v{self.version} 初始化完成")
        except Exception as e:
            self.logger.error(f"插件初始化失败: {str(e)}")
            raise

    @abstractmethod
    def _setup(self) -> None:
        """插件设置，子类必须实现"""
        pass

    @abstractmethod
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理插件请求

        Args:
            data: 输入数据

        Returns:
            处理结果
        """
        pass

    def validate_input(self, data: Dict[str, Any]) -> bool:
        """
        验证输入数据

        Args:
            data: 输入数据

        Returns:
            验证是否通过
        """
        return True

    def create_response(self,
                        success: bool,
                        data: Optional[Dict] = None,
                        message: str = "",
                        error_code: Optional[str] = None) -> Dict[str, Any]:
        """
        创建标准响应格式

        Args:
            success: 是否成功
            data: 响应数据
            message: 响应消息
            error_code: 错误代码

        Returns:
            标准响应字典
        """
        response = {
            "success": success,
            "data": data or {},
            "message": message
        }

        if not success and error_code:
            response["error_code"] = error_code

        return response

    def health_check(self) -> Dict[str, Any]:
        """
        插件健康检查

        Returns:
            健康状态信息
        """
        return {
            "status": "healthy" if self._initialized else "unhealthy",
            "plugin": self.name,
            "version": self.version,
            "initialized": self._initialized
        }
