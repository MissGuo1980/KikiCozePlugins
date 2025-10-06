# src/utils/validators.py
import json
from typing import Dict, Any, Tuple, Optional


def validate_webhook_request(request_data: Optional[Dict[str, Any]]) -> Tuple[bool, str, int]:
    """
    验证 webhook 请求

    Returns:
        (is_valid, error_message, status_code)
    """
    if request_data is None:
        return False, "无效的 JSON 格式", 400

    if not isinstance(request_data, dict):
        return False, "请求数据必须是 JSON 对象", 400

    return True, "", 200


def validate_weather_request(data: Dict[str, Any]) -> Tuple[bool, str, int]:
    """
    验证天气请求

    Returns:
        (is_valid, error_message, status_code)
    """
    city = data.get('city', '').strip()

    if not city:
        return False, "城市参数不能为空", 400

    if len(city) > 100:
        return False, "城市名称过长", 400

    # 可以添加更多验证逻辑
    return True, "", 200