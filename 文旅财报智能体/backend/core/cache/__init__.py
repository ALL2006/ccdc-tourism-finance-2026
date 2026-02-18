"""
缓存模块

提供多级缓存功能，优化查询性能。
"""

from .cache_manager import (
    CacheManager,
    get_cache_manager,
    cached,
    CacheStats
)

__all__ = [
    "CacheManager",
    "get_cache_manager",
    "cached",
    "CacheStats"
]
