"""
数据库配置模块

统一管理数据库路径，确保所有模块使用同一个数据库文件。
"""

import os
from pathlib import Path

# 项目根目录（backend目录的父目录）
PROJECT_ROOT = Path(__file__).parent.parent

# 数据库目录和文件名
DATABASE_DIR = PROJECT_ROOT / 'data' / 'database'
DATABASE_FILE = DATABASE_DIR / 'tourism_finance.db'

# 确保目录存在
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

def get_db_path() -> str:
    """
    获取统一的数据库文件路径

    Returns:
        str: 数据库文件的绝对路径
    """
    return str(DATABASE_FILE)


def get_db_uri() -> str:
    """
    获取数据库连接URI（用于sqlite3.connect）

    Returns:
        str: 数据库URI
    """
    return f'file:{get_db_path()}?mode=rw'


def ensure_db_exists():
    """确保数据库目录和文件存在"""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    if not DATABASE_FILE.exists():
        # 创建空数据库文件
        DATABASE_FILE.touch()
        print(f'Created empty database: {get_db_path()}')


if __name__ == '__main__':
    # 测试路径
    print('Database Configuration Test')
    print(f'Project root: {PROJECT_ROOT}')
    print(f'Database path: {get_db_path()}')
    print(f'Database exists: {DATABASE_FILE.exists()}')
