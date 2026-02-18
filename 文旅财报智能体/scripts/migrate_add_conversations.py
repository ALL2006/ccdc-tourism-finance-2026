"""
对话历史数据库迁移脚本

添加conversations表用于存储多轮对话历史。
"""

import sqlite3
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent))


def add_conversations_table():
    """添加对话历史表"""
    # 数据库路径
    db_path = Path(__file__).parent.parent / "data" / "database" / "tourism_finance.db"

    if not db_path.exists():
        print(f"数据库文件不存在: {db_path}")
        return False

    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        # 创建conversations表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 创建索引以加速查询
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_session ON conversations(session_id)")

        # 创建时间戳索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON conversations(timestamp)")

        conn.commit()
        conn.close()

        print("[OK] 对话历史表创建成功")
        print(f"   数据库位置: {db_path}")
        return True

    except sqlite3.Error as e:
        print(f"[ERROR] 创建表失败: {e}")
        return False


def drop_conversations_table():
    """删除对话历史表（慎用！）"""
    db_path = Path(__file__).parent.parent / "data" / "database" / "tourism_finance.db"

    if not db_path.exists():
        print(f"数据库文件不存在: {db_path}")
        return False

    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        # 删除表
        cursor.execute("DROP TABLE IF EXISTS conversations")

        conn.commit()
        conn.close()

        print("[OK] 对话历史表已删除")
        return True

    except sqlite3.Error as e:
        print(f"[ERROR] 删除表失败: {e}")
        return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="对话历史数据库迁移")
    parser.add_argument("--drop", action="store_true", help="删除对话历史表")
    args = parser.parse_args()

    if args.drop:
        drop_conversations_table()
    else:
        add_conversations_table()
