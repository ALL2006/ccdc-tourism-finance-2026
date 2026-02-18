"""
功能开关配置

控制各种优化功能的启用状态，支持渐进式部署和降级。
"""

from typing import Dict, Any


# 功能开关配置
FEATURE_FLAGS: Dict[str, bool] = {
    # 意图识别优化
    "enhanced_entity_recognition": True,    # 增强实体识别（公司名变体、时间表达）
    "fuzzy_company_matching": True,           # 模糊公司名匹配

    # 缓存优化
    "multi_level_cache": True,               # 多级缓存系统
    "l1_memory_cache": True,                # L1内存缓存
    "l3_database_cache": True,              # L3数据库缓存
    "llm_response_cache": False,             # LLM响应缓存（预留）

    # 数据库优化
    "optimized_queries": True,              # 优化查询类
    "database_indexes": True,               # 数据库索引
    "pre_aggregated_tables": True,          # 预聚合表

    # 并行处理
    "parallel_execution": True,             # 并行执行
    "parallel_multi_company": True,          # 多公司并行查询
    "parallel_multi_analysis": True,         # 多分析并行执行

    # 性能监控
    "performance_monitoring": False,          # 性能监控（预留）
    "query_logging": False,                  # 查询日志记录
}


# 开发模式配置
DEV_CONFIG: Dict[str, Any] = {
    # 调试模式
    "debug_mode": False,

    # 日志级别
    "log_level": "INFO",

    # 性能分析
    "enable_profiling": False,

    # 缓存配置
    "cache_ttl_short": 60,      # 短期缓存TTL（秒）
    "cache_ttl_medium": 300,    # 中期缓存TTL（秒）
    "cache_ttl_long": 3600,    # 长期缓存TTL（秒）

    # 并发配置
    "max_parallel_workers": 3,  # 最大并行工作线程数
    "query_timeout": 30,         # 查询超时时间（秒）
}


def is_feature_enabled(feature_name: str) -> bool:
    """
    检查功能是否启用

    Args:
        feature_name: 功能名称

    Returns:
        是否启用

    Examples:
        >>> is_feature_enabled("enhanced_entity_recognition")
        True
    """
    return FEATURE_FLAGS.get(feature_name, False)


def get_feature_flag(feature_name: str) -> bool:
    """获取功能开关状态（同上，兼容命名）"""
    return is_feature_enabled(feature_name)


def set_feature_flag(feature_name: str, enabled: bool = True):
    """
    设置功能开关状态

    Args:
        feature_name: 功能名称
        enabled: 是否启用

    Returns:
        修改前的状态
    """
    old_value = FEATURE_FLAGS.get(feature_name, False)
    FEATURE_FLAGS[feature_name] = enabled

    return old_value


def get_all_feature_flags() -> Dict[str, bool]:
    """获取所有功能开关状态"""
    return FEATURE_FLAGS.copy()


def enable_feature(feature_name: str):
    """启用指定功能"""
    set_feature_flag(feature_name, True)


def disable_feature(feature_name: str):
    """禁用指定功能"""
    set_feature_flag(feature_name, False)


def get_dev_config() -> Dict[str, Any]:
    """获取开发配置"""
    return DEV_CONFIG.copy()


# 性能配置
class PerformanceConfig:
    """性能配置类"""

    # 缓存时间配置
    CACHE_TTL_SHORT = 60      # 1分钟
    CACHE_TTL_MEDIUM = 300    # 5分钟
    CACHE_TTL_LONG = 3600     # 1小时

    # 并发配置
    MAX_PARALLEL_WORKERS = 3
    QUERY_TIMEOUT = 30

    # 批处理配置
    BATCH_SIZE = 100

    @classmethod
    def get_cache_ttl(cls, ttl_type: str = "medium") -> int:
        """
        获取缓存TTL

        Args:
            ttl_type: ttl类型（short/medium/long）

        Returns:
            TTL秒数
        """
        ttl_map = {
            "short": cls.CACHE_TTL_SHORT,
            "medium": cls.CACHE_TTL_MEDIUM,
            "long": cls.CACHE_TTL_LONG
        }
        return ttl_map.get(ttl_type, cls.CACHE_TTL_MEDIUM)


def get_performance_config() -> PerformanceConfig:
    """获取性能配置实例"""
    return PerformanceConfig()


# 兼容性检查
def check_dependencies() -> Dict[str, bool]:
    """
    检查优化功能的依赖是否满足

    Returns:
        {依赖名称: 是否可用}
    """
    dependencies = {
        "cachetools": HAS_CACHE_TOOLS,  # 内存缓存
        "rapidfuzz": _check_rapidfuzz(),   # 模糊匹配
    }

    return dependencies


def _check_rapidfuzz() -> bool:
    """检查rapidfuzz是否可用"""
    try:
        import rapidfuzz
        return True
    except ImportError:
        return False


# 启动时检查
if __name__ == "__main__":
    print("=== 功能开关状态 ===")
    for name, enabled in FEATURE_FLAGS.items():
        status = "✓" if enabled else "✗"
        print(f"{status} {name}")

    print("\n=== 依赖检查 ===")
    deps = check_dependencies()
    for name, available in deps.items():
        status = "✓" if available else "✗"
        print(f"{status} {name}")

    print("\n=== 性能配置 ===")
    config = get_performance_config()
    print(f"缓存TTL: 短期{config.CACHE_TTL_SHORT}秒, "
          f"中期{config.CACHE_TTL_MEDIUM}秒, "
          f"长期{config.CACHE_TTL_LONG}秒")
    print(f"最大并行线程数: {config.MAX_PARALLEL_WORKERS}")
    print(f"查询超时: {config.QUERY_TIMEOUT}秒")
