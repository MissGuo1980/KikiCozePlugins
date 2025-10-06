# src/utils/helpers.py
import hashlib
import hmac
import json
import os
from typing import Optional, Dict, Any


def verify_signature(signature: str, payload: Dict[str, Any], secret: Optional[str] = None) -> bool:
    """
    验证 Coze webhook 签名

    Args:
        signature: 请求头中的签名
        payload: 请求体数据
        secret: 签名密钥

    Returns:
        验证是否通过
    """
    if not secret:
        secret = os.getenv('COZE_WEBHOOK_SECRET', '')

    # 开发环境可以跳过签名验证
    if os.getenv('DEBUG', 'False').lower() == 'true' and not secret:
        return True

    if not secret or not signature:
        return False

    try:
        # 根据 Coze 文档实现签名验证
        # 这里是一个示例实现，实际需要根据 Coze 的签名算法调整
        payload_str = json.dumps(payload, sort_keys=True, separators=(',', ':'))
        computed_signature = hmac.new(
            secret.encode('utf-8'),
            payload_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(signature, computed_signature)
    except Exception:
        return False


def format_error_response(message: str, error_code: str = None, details: Dict = None) -> Dict[str, Any]:
    """
    格式化错误响应

    Args:
        message: 错误消息
        error_code: 错误代码
        details: 错误详情

    Returns:
        错误响应字典
    """
    response = {
        "success": False,
        "message": message
    }

    if error_code:
        response["error_code"] = error_code

    if details:
        response["details"] = details

    return response