#!/usr/bin/env python3
"""
项目初始化脚本
创建所有必要的文件和目录
"""

import os
import sys
from pathlib import Path


def create_file(file_path, content):
    """创建文件"""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"创建文件: {file_path}")


def main():
    """主函数"""
    project_root = Path(__file__).parent.parent

    # 创建必要的目录
    directories = [
        project_root / 'src' / 'utils',
        project_root / 'src' / 'plugin',
        project_root / 'tests',
        project_root / 'logs',
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"创建目录: {directory}")

    # 创建必要的文件
    files_to_create = {
        project_root / 'src' / '__init__.py': '# src package\n',
        project_root / 'src' / 'utils' / '__init__.py': '# utils package\n',
        project_root / 'src' / 'plugin' / '__init__.py': '# plugin package\n',
        project_root / 'tests' / '__init__.py': '# tests package\n',
    }

    for file_path, content in files_to_create.items():
        create_file(file_path, content)

    # 创建 env_loader.py
    env_loader_content = '''import os
from typing import Optional
from dotenv import load_dotenv


def load_environment(env_file: Optional[str] = None) -> bool:
    """
    加载环境变量文件
    """
    if env_file and os.path.exists(env_file):
        load_dotenv(env_file)
        return True

    # 自动查找环境文件
    env_files_to_try = [
        '.env.testing',
        '.env.local', 
        '.env',
    ]

    for env_file in env_files_to_try:
        if os.path.exists(env_file):
            load_dotenv(env_file)
            print(f"已加载环境文件: {env_file}")
            return True

    print("警告: 未找到环境变量文件")
    return False
'''
    create_file(project_root / 'src' / 'utils' / 'env_loader.py', env_loader_content)

    # 创建 helpers.py
    helpers_content = '''import hashlib
import hmac
import json
import os
from typing import Optional, Dict, Any


def verify_signature(signature: str, payload: Dict[str, Any], secret: Optional[str] = None) -> bool:
    """
    验证 Coze webhook 签名
    """
    if not secret:
        secret = os.getenv('COZE_WEBHOOK_SECRET', '')

    if os.getenv('DEBUG', 'False').lower() == 'true' and not secret:
        return True

    if not secret or not signature:
        return False

    try:
        payload_str = json.dumps(payload, sort_keys=True, separators=(',', ':'))
        computed_signature = hmac.new(
            secret.encode('utf-8'),
            payload_str.encode('utf-8'), 
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(signature, computed_signature)
    except Exception:
        return False
'''
    create_file(project_root / 'src' / 'utils' / 'helpers.py', helpers_content)

    print("项目初始化完成！")


if __name__ == '__main__':
    main()