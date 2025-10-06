# scripts/run_async_tests.py
#!/usr/bin/env python3
"""
异步测试运行脚本
"""

import sys
import os
import pytest

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

if __name__ == '__main__':
    # 运行异步测试
    exit_code = pytest.main([
        'tests/',
        '-v',
        '--strict-markers',
        '--tb=short',
        '-m', 'asyncio'
    ])
    sys.exit(exit_code)