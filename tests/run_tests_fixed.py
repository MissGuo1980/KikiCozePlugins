# scripts/run_tests_fixed.py
# !/usr/bin/env python3
"""
修复的测试运行脚本
"""

import sys
import os
import subprocess

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)


def run_tests():
    """运行测试"""

    # 检查 pytest-asyncio 是否安装
    try:
        import pytest_asyncio
        print("✅ pytest-asyncio 已安装")
    except ImportError:
        print("❌ pytest-asyncio 未安装，正在安装...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pytest-asyncio"])

    # 运行测试
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--strict-markers",
        "--asyncio-mode=auto",
        "--tb=short"
    ]

    print("运行测试命令:", " ".join(cmd))
    result = subprocess.run(cmd)

    return result.returncode


if __name__ == '__main__':
    sys.exit(run_tests())