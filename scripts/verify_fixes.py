# scripts/verify_fixes.py
# !/usr/bin/env python3
"""
验证修复的脚本
"""

import sys
import os
import json

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.app import create_app


def test_fixed_behavior():
    """测试修复后的行为"""
    app = create_app()

    with app.test_client() as client:
        test_cases = [
            {
                "name": "空数据",
                "data": {},
                "expected_status": 200,
                "expected_success": False
            },
            {
                "name": "只有插件名称",
                "data": {"plugin": "weather"},
                "expected_status": 200,
                "expected_success": False
            },
            {
                "name": "有效天气请求",
                "data": {"plugin": "weather", "data": {"city": "北京"}},
                "expected_status": 200,
                "expected_success": True
            },
            {
                "name": "无效 JSON",
                "data": "invalid json",
                "expected_status": 400,
                "expected_success": False,
                "content_type": "application/json"
            },
            {
                "name": "未知插件",
                "data": {"plugin": "unknown", "data": {"city": "北京"}},
                "expected_status": 200,
                "expected_success": False
            }
        ]

        results = []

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

            status_ok = response.status_code == test_case['expected_status']
            response_data = response.get_json() if response.data else {}
            success_ok = response_data.get('success', False) == test_case['expected_success']

            print(
                f"状态码: {response.status_code} (期望: {test_case['expected_status']}) - {'✅' if status_ok else '❌'}")
            print(
                f"成功状态: {response_data.get('success')} (期望: {test_case['expected_success']}) - {'✅' if success_ok else '❌'}")
            print(f"响应: {response_data}")

            results.append(status_ok and success_ok)

            if status_ok and success_ok:
                print("✅ 通过")
            else:
                print("❌ 失败")

        return all(results)


if __name__ == '__main__':
    success = test_fixed_behavior()
    if success:
        print("\n🎉 所有修复验证通过！")
        sys.exit(0)
    else:
        print("\n⚠️  部分修复验证失败")
        sys.exit(1)