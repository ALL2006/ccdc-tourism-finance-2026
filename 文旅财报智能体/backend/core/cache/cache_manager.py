"""
多级缓存管理器

三级缓存架构：
1. L1: 内存缓存（LRU）- 最近查询结果
2. L2: Redis缓存（可选）- 分布式缓存
3. L3: 数据库缓存表 - 持久化缓存

使用场景：
- LLM响应缓存
- 数据库查询结果缓存
- 分析结果缓存
"""

import json
import hashlib
import sqlite3
from typing import Any, Optional, Dict, List, Callable
from datetime import datetime, timedelta
from pathlib import Path
from functools import wraps

try:
    from cachetools import TTLCache
    HAS_CACHETOOLS = True
except ImportError:
    HAS_CACHETOOLS = False


class CacheManager:
    """
    缓存管理器

    功能：
    - 三级缓存架构（L1内存 + L2 Redis + L3数据库）
    - 自动缓存过期管理
    - 缓存命中统计
    - 装饰器支持
    """

    def __init__(
        self,
        l1_size: int = 1000,
        l1_ttl: int = 300,  # 5分钟
        l2_enabled: bool = False,
        db_path: str = None
    ):
        """
        Args:
            l1_size: L1缓存容量
            l1_ttl: L1缓存过期时间（秒）
            l2_enabled: 是否启用Redis
            db_path: 数据库路径
        """
        self.l1_enabled = HAS_CACHETOOLS
        if self.l1_enabled:
            self.l1_cache = TTLCache(maxsize=l1_size, ttl=l1_ttl)

        self.l2_enabled = l2_enabled

        # 确定数据库路径
        if db_path is None:
            db_path = self._get_default_db_path()

        self.db_path = db_path
        self._init_db_cache()

    def _get_default_db_path(self) -> str:
        """获取默认数据库路径"""
        try:
            from data.config import get_db_path
            db_dir = Path(get_db_path()).parent
        except:
            # 默认使用项目数据库所在目录
            project_root = Path(__file__).parent.parent.parent.parent
            db_dir = project_root / "data" / "database"

        db_dir.mkdir(parents=True, exist_ok=True)
        return str(db_dir / "cache.db")

    def _init_db_cache(self):
        """初始化数据库缓存表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 创建缓存表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS query_cache (
                key TEXT PRIMARY KEY,
                value TEXT,
                value_type TEXT,
                created_at TIMESTAMP,
                expires_at TIMESTAMP,
                hit_count INTEGER DEFAULT 0,
                last_hit TIMESTAMP
            )
        """)

        # 创建索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_cache_created
            ON query_cache(created_at)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_cache_expires
            ON query_cache(expires_at)
        """)

        conn.commit()
        conn.close()

    def _generate_key(self, query: str, params: Dict = None) -> str:
        """
        生成缓存键

        Args:
            query: 查询语句或函数名
            params: 参数字典

        Returns:
            MD5哈希值
        """
        key_data = {"query": query, "params": params or {}}
        key_str = json.dumps(key_data, sort_keys=True, default=str)
        return hashlib.md5(key_str.encode()).hexdigest()

    def get(self, query: str, params: Dict = None) -> Optional[Any]:
        """
        获取缓存（按L1 -> L3顺序）

        Args:
            query: 查询语句或函数名
            params: 参数字典

        Returns:
            缓存的值，未命中返回None
        """
        key = self._generate_key(query, params)

        # L1: 内存缓存
        if self.l1_enabled:
            value = self.l1_cache.get(key)
            if value is not None:
                self._update_hit_count(key, level="L1")
                return value

        # L3: 数据库缓存
        value = self._get_from_db(key)
        if value is not None:
            # 回填L1
            if self.l1_enabled:
                self.l1_cache[key] = value
            self._update_hit_count(key, level="L3")
            return value

        return None

    def set(
        self,
        query: str,
        value: Any,
        params: Dict = None,
        ttl: int = None,
        value_type: str = "json"
    ):
        """
        设置缓存（同时写入L1和L3）

        Args:
            query: 查询语句或函数名
            value: 要缓存的值
            params: 参数字典
            ttl: 过期时间（秒），默认使用L1的TTL
            value_type: 值类型（json、str等）
        """
        if ttl is None:
            ttl = 300  # 默认5分钟

        key = self._generate_key(query, params)

        # 序列化值
        if value_type == "json":
            value_str = json.dumps(value, ensure_ascii=False)
        else:
            value_str = str(value)

        # 计算过期时间
        expires_at = datetime.now() + timedelta(seconds=ttl)

        # L1: 内存缓存
        if self.l1_enabled:
            self.l1_cache[key] = value

        # L3: 数据库缓存
        self._set_to_db(key, value_str, value_type, expires_at)

    def _get_from_db(self, key: str) -> Optional[Any]:
        """从数据库获取缓存"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 检查是否过期
        cursor.execute("""
            SELECT value, value_type, expires_at
            FROM query_cache
            WHERE key = ? AND (expires_at IS NULL OR expires_at > datetime('now'))
        """, (key,))

        row = cursor.fetchone()
        conn.close()

        if row:
            value_str, value_type, _ = row

            # 反序列化
            if value_type == "json":
                return json.loads(value_str)
            else:
                return value_str

        return None

    def _set_to_db(
        self,
        key: str,
        value_str: str,
        value_type: str,
        expires_at: datetime
    ):
        """写入数据库缓存"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO query_cache (key, value, value_type, created_at, expires_at, last_hit)
            VALUES (?, ?, ?, datetime('now'), ?, datetime('now'))
        """, (key, value_str, value_type, expires_at))

        conn.commit()
        conn.close()

    def _update_hit_count(self, key: str, level: str = "L1"):
        """
        更新命中计数

        Args:
            key: 缓存键
            level: 缓存级别（L1/L3）
        """
        if level == "L3":
            # 只更新数据库的命中计数
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE query_cache
                SET hit_count = hit_count + 1, last_hit = datetime('now')
                WHERE key = ?
            """, (key,))

            conn.commit()
            conn.close()

    def invalidate(self, query: str = None, params: Dict = None):
        """
        失效缓存

        Args:
            query: 指定查询（为空则清空所有）
            params: 参数字典
        """
        if query:
            key = self._generate_key(query, params)

            # 从L1删除
            if self.l1_enabled and key in self.l1_cache:
                del self.l1_cache[key]

            # 从L3删除
            conn = sqlite3.connect(self.db_path)
            conn.execute("DELETE FROM query_cache WHERE key = ?", (key,))
            conn.commit()
            conn.close()
        else:
            # 清空所有缓存
            if self.l1_enabled:
                self.l1_cache.clear()

            conn = sqlite3.connect(self.db_path)
            conn.execute("DELETE FROM query_cache")
            conn.commit()
            conn.close()

    def cleanup_expired(self, older_than_days: int = 7) -> int:
        """
        清理过期缓存

        Args:
            older_than_days: 删除多少天前的过期缓存

        Returns:
            删除的记录数
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cutoff_date = datetime.now() - timedelta(days=older_than_days)

        cursor.execute("""
            DELETE FROM query_cache
            WHERE expires_at < ?
        """, (cutoff_date,))

        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()

        return deleted_count

    def get_stats(self) -> Dict:
        """
        获取缓存统计信息

        Returns:
            {
                "l1_size": int,      # L1缓存大小
                "l1_enabled": bool,   # L1是否启用
                "l3_total": int,      # L3总记录数
                "total_hits": int,    # 总命中次数
                "hit_rate": float     # 命中率
            }
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # L3统计
        cursor.execute("SELECT COUNT(*), SUM(hit_count) FROM query_cache")
        l3_total, total_hits = cursor.fetchone()

        conn.close()

        l1_size = len(self.l1_cache) if self.l1_enabled else 0

        return {
            "l1_size": l1_size,
            "l1_enabled": self.l1_enabled,
            "l3_total": l3_total or 0,
            "total_hits": total_hits or 0,
            "hit_rate": (total_hits / l3_total * 100) if l3_total else 0
        }

    def clear_all(self):
        """清空所有缓存"""
        if self.l1_enabled:
            self.l1_cache.clear()

        conn = sqlite3.connect(self.db_path)
        conn.execute("DELETE FROM query_cache")
        conn.commit()
        conn.close()


# 全局单例
_cache_manager: CacheManager = None


def get_cache_manager() -> CacheManager:
    """
    获取缓存管理器单例

    Returns:
        CacheManager实例
    """
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager


def cached(ttl: int = 300, value_type: str = "json"):
    """
    缓存装饰器

    Args:
        ttl: 缓存时间（秒）
        value_type: 值类型

    Usage:
        @cached(ttl=600)
        def expensive_function(param):
            # 耗时操作
            return result
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache = get_cache_manager()

            # 生成缓存键
            func_name = func.__name__
            params_str = json.dumps(
                {"args": args, "kwargs": kwargs},
                sort_keys=True,
                default=str
            )
            cache_key = f"{func_name}:{params_str}"

            # 尝试获取缓存
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                return cached_value

            # 执行函数
            result = func(*args, **kwargs)

            # 存入缓存
            cache.set(cache_key, result, ttl=ttl, value_type=value_type)

            return result

        return wrapper
    return decorator


class CacheStats:
    """缓存统计类"""

    @staticmethod
    def log_stats():
        """记录缓存统计到日志"""
        cache = get_cache_manager()
        stats = cache.get_stats()

        import logging
        logger = logging.getLogger(__name__)

        logger.info(f"Cache Stats: L1={stats['l1_size']}, "
                     f"L3={stats['l3_total']}, "
                     f"Hits={stats['total_hits']}, "
                     f"Rate={stats['hit_rate']:.1f}%")

    @staticmethod
    def print_stats():
        """打印缓存统计到控制台"""
        cache = get_cache_manager()
        stats = cache.get_stats()

        print("\n=== 缓存统计 ===")
        print(f"L1 内存缓存: {'启用' if stats['l1_enabled'] else '禁用'} ({stats['l1_size']} 条)")
        print(f"L3 数据库缓存: {stats['l3_total']} 条")
        print(f"总命中次数: {stats['total_hits']}")
        print(f"命中率: {stats['hit_rate']:.1f}%")
        print("=================\n")
