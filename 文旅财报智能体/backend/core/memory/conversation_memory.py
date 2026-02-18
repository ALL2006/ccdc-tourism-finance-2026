"""
对话记忆管理

管理用户与智能体的对话历史，支持多轮对话上下文记忆。
"""

import sqlite3
import uuid
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path


class ConversationMemory:
    """
    对话记忆管理类

    负责存储和检索用户与智能体的对话历史，
    支持多轮对话的上下文记忆。
    """

    def __init__(self, db_path: Optional[str] = None):
        """
        初始化对话记忆

        Args:
            db_path: 数据库路径，默认为项目数据库
        """
        if db_path is None:
            # 使用相对路径（从项目根目录）
            db_path = "data/database/tourism_finance.db"

        self.db_path = db_path
        # 确保数据库目录存在
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    def create_session(self) -> str:
        """
        创建新的对话会话

        Returns:
            str: 会话ID
        """
        return str(uuid.uuid4())

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str
    ) -> bool:
        """
        保存对话消息

        Args:
            session_id: 会话ID
            role: 角色 ("user" 或 "assistant")
            content: 消息内容

        Returns:
            bool: 是否保存成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO conversations (session_id, role, content)
                VALUES (?, ?, ?)
            """, (session_id, role, content))

            conn.commit()
            conn.close()
            return True

        except sqlite3.Error as e:
            print(f"保存消息失败: {e}")
            return False

    def get_history(
        self,
        session_id: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        获取会话历史

        Args:
            session_id: 会话ID
            limit: 最多返回的消息数量

        Returns:
            list: 历史消息列表 [{"role": ..., "content": ...}, ...]
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT role, content
                FROM conversations
                WHERE session_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (session_id, limit))

            rows = cursor.fetchall()
            conn.close()

            # 反转顺序（从旧到新）
            messages = [
                {"role": row[0], "content": row[1]}
                for row in reversed(rows)
            ]

            return messages

        except sqlite3.Error as e:
            print(f"获取历史失败: {e}")
            return []

    def get_last_n_messages(
        self,
        session_id: str,
        n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        获取最近N条消息

        Args:
            session_id: 会话ID
            n: 消息数量

        Returns:
            list: 最近N条消息
        """
        return self.get_history(session_id, limit=n)

    def clear_session(self, session_id: str) -> bool:
        """
        清空会话历史

        Args:
            session_id: 会话ID

        Returns:
            bool: 是否清空成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM conversations
                WHERE session_id = ?
            """, (session_id,))

            conn.commit()
            conn.close()
            return True

        except sqlite3.Error as e:
            print(f"清空会话失败: {e}")
            return False

    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """
        获取会话信息

        Args:
            session_id: 会话ID

        Returns:
            dict: 会话信息 {"message_count": ..., "first_message": ..., "last_message": ...}
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 获取消息数量
            cursor.execute("""
                SELECT COUNT(*)
                FROM conversations
                WHERE session_id = ?
            """, (session_id,))
            count = cursor.fetchone()[0]

            # 获取第一条消息
            cursor.execute("""
                SELECT content, timestamp
                FROM conversations
                WHERE session_id = ?
                ORDER BY timestamp ASC
                LIMIT 1
            """, (session_id,))
            first_row = cursor.fetchone()

            # 获取最后一条消息
            cursor.execute("""
                SELECT content, timestamp
                FROM conversations
                WHERE session_id = ?
                ORDER BY timestamp DESC
                LIMIT 1
            """, (session_id,))
            last_row = cursor.fetchone()

            conn.close()

            return {
                "message_count": count,
                "first_message": first_row[0] if first_row else None,
                "first_time": first_row[1] if first_row else None,
                "last_message": last_row[0] if last_row else None,
                "last_time": last_row[1] if last_row else None,
            }

        except sqlite3.Error as e:
            print(f"获取会话信息失败: {e}")
            return {}

    def clean_old_sessions(self, days: int = 7) -> int:
        """
        清理旧会话

        Args:
            days: 保留天数，超过此天数的会话将被删除

        Returns:
            int: 删除的消息数量
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cutoff_date = datetime.now() - timedelta(days=days)

            cursor.execute("""
                DELETE FROM conversations
                WHERE timestamp < ?
            """, (cutoff_date,))

            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()

            return deleted_count

        except sqlite3.Error as e:
            print(f"清理旧会话失败: {e}")
            return 0

    def get_all_sessions(self) -> List[str]:
        """
        获取所有会话ID列表

        Returns:
            list: 会话ID列表
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT DISTINCT session_id
                FROM conversations
                ORDER BY MAX(timestamp) DESC
            """)

            sessions = [row[0] for row in cursor.fetchall()]
            conn.close()

            return sessions

        except sqlite3.Error as e:
            print(f"获取会话列表失败: {e}")
            return []
