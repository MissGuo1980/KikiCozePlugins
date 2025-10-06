# src/utils/env_loader.py
import os
import sys
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv


def load_environment(env_file: Optional[str] = None) -> bool:
    """
    加载环境变量文件

    Args:
        env_file: 指定的环境变量文件，如果为 None 则自动选择

    Returns:
        是否成功加载
    """
    # 首先尝试加载指定的文件
    if env_file and os.path.exists(env_file):
        load_dotenv(env_file)
        return True

    # 自动查找环境文件
    env_files_to_try = [
        '.env.testing',  # 测试环境
        '.env.local',  # 本地覆盖
        '.env',  # 默认环境
    ]

    for env_file in env_files_to_try:
        if os.path.exists(env_file):
            load_dotenv(env_file)
            print(f"已加载环境文件: {env_file}")
            return True

    print("警告: 未找到环境变量文件，使用系统环境变量")
    return False


def get_project_root() -> Path:
    """获取项目根目录"""
    current_file = Path(__file__).resolve()
    # 向上查找直到找到包含 .git 或 requirements.txt 的目录
    for parent in current_file.parents:
        if (parent / '.git').exists() or (parent / 'requirements.txt').exists():
            return parent
    return current_file.parent.parent


def setup_python_path():
    """设置 Python 路径"""
    project_root = get_project_root()
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))


# 自动设置 Python 路径
setup_python_path()