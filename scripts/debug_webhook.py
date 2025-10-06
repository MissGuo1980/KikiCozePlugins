# scripts/debug_webhook.py
# !/usr/bin/env python3
"""
调试 webhook 端点
"""

import sys
import os
import json

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.app import create_app


def test_webhook_requests():
    """测试各种 webhook 请求"""
    app = create_app()

    with app.test_client() as client:
        test_cases = [
            {
                "name": "空数据",
                "data": {},
                "expected_status": 200
            },
            {
                "name": "只有插件名称",
                "data": {"plugin": "weather"},
                "expected_status": 200
            },
            {
                "name": "有效天气请求",
                "data": {"plugin": "weather", "data": {"city": "北京"}},
                "expected_status": 200
            },
            {
                "name": "无效 JSON",
                "data": "invalid json",
                "expected_status": 400,
                "content_type": "application/json"
            },
            {
                "name": "未知插件",
                "data": {"plugin": "unknown", "data": {"city": "北京"}},
                "expected_status": 200
            }
        ]

        for test_case in test_cases:
            print(f"\n=== 测试: {test_case['name']} ===")

            data = test_case.get('data', {})
            content_type = test_case.get('content_type', 'application/json')

            if isinstance(data, dict):
                data_str = json.dumps(data)
            else:
                data_str = data

            response = client.post('/coze/webhook',
                                   data=data_str,
                                   content_type=content_type)

            print(f"状态码: {response.status_code} (期望: {test_case['expected_status']})")
            print(f"响应: {response.get_json()}")

            if response.status_code == test_case['expected_status']:
                print("✅ 通过")
            else:
                print("❌ 失败")


if __name__ == '__main__':
    test_webhook_requests()