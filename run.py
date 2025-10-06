#!/usr/bin/env python3
"""
Coze Weather Plugin 启动脚本
运行方式: python run.py
"""

import os
import sys

# 确保项目根目录在 Python 路径中
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.app import app

if __name__ == '__main__':
    print("启动 Coze Weather Plugin...")
    print(f"调试模式: {app.config.get('DEBUG', False)}")
    print(f"服务端口: {app.config.get('PORT', 5000)}")

    app.run(
        host='0.0.0.0',
        port=app.config.get('PORT', 5000),
        debug=app.config.get('DEBUG', False)
    )