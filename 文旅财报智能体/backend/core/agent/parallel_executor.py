"""
并行执行器

支持多工具并行调用，提升多公司查询和分析的执行效率。
"""

import asyncio
from typing import List, Dict, Any, Callable, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ParallelExecutor:
    """
    并行执行器

    功能：
    - 并行执行多个独立任务
    - 异步I/O支持
    - 超时控制
    """

    def __init__(self, max_workers: int = 3, timeout: float = 30):
        """
        初始化并行执行器

        Args:
            max_workers: 最大工作线程数
            timeout: 超时时间（秒）
        """
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.timeout = timeout

    def execute_parallel(
        self,
        tasks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        并行执行多个任务

        Args:
            tasks: 任务列表，每个任务包含：
                - func: 可执行函数
                - args: 位置参数
                - kwargs: 关键字参数
                - task_id: 任务标识

        Returns:
            结果列表，按任务顺序返回

        Examples:
            >>> executor = ParallelExecutor()
            >>> tasks = [
            ...     {"func": get_company_info, "args": ("sh600054",)},
            ...     {"func": get_financial_analysis, "args": ("sh600054",)}
            ... ]
            >>> results = executor.execute_parallel(tasks)
        """
        futures = {}
        results = [None] * len(tasks)

        # 提交所有任务
        for idx, task in enumerate(tasks):
            func = task["func"]
            args = task.get("args", ())
            kwargs = task.get("kwargs", {})

            try:
                future = self.executor.submit(func, *args, **kwargs)
                futures[future] = idx
            except Exception as e:
                logger.error(f"Failed to submit task {idx}: {e}")
                results[idx] = {
                    "task_id": task.get("task_id", idx),
                    "success": False,
                    "error": str(e)
                }

        # 收集结果
        for future in as_completed(futures, timeout=self.timeout):
            idx = futures[future]
            task_id = tasks[idx].get("task_id", idx)

            try:
                result = future.result()
                results[idx] = {
                    "task_id": task_id,
                    "success": True,
                    "result": result
                }
            except Exception as e:
                logger.error(f"Task {task_id} failed: {e}")
                results[idx] = {
                    "task_id": task_id,
                    "success": False,
                    "error": str(e)
                }

        return results

    def execute_parallel_async(
        self,
        coroutines: List[Callable]
    ) -> List[Any]:
        """
        异步执行多个协程

        Args:
            coroutines: 协程列表

        Returns:
            结果列表

        Note:
            这需要项目支持异步I/O
        """
        loop = asyncio.get_event_loop()
        try:
            tasks = [asyncio.create_task(coro) for coro in coroutines]
            return loop.run_until_complete(asyncio.gather(*tasks))
        finally:
            # 清理未完成的任务
            for task in tasks:
                if not task.done():
                    task.cancel()

    def shutdown(self, wait: bool = True):
        """
        关闭执行器

        Args:
            wait: 是否等待任务完成
        """
        self.executor.shutdown(wait=wait)


class ParallelAgentExecutor:
    """
    并行Agent执行器

    专门为LLMTourismAgent设计的并行执行器，
    支持多公司并行分析。
    """

    def __init__(self, agent, max_workers: int = 3):
        """
        Args:
            agent: LLMTourismAgent实例
            max_workers: 最大工作线程数
        """
        self.agent = agent
        self.executor = ParallelExecutor(max_workers=max_workers)

    def execute_multi_company_analysis(
        self,
        stock_codes: List[str]
    ) -> Dict[str, Any]:
        """
        并行执行多公司分析

        Args:
            stock_codes: 股票代码列表

        Returns:
            {股票代码: 分析结果}
        """
        tasks = [
            {
                "func": self.agent._analyze_financial,
                "args": (code,),
                "task_id": code
            }
            for code in stock_codes
        ]

        results = self.executor.execute_parallel(tasks)

        return {
            r["task_id"]: r["result"] if r["success"] else r["error"]
            for r in results
        }

    def execute_multi_analysis(
        self,
        stock_code: str
    ) -> Dict[str, Any]:
        """
        并行执行单个公司的多种分析

        Args:
            stock_code: 股票代码

        Returns:
            {分析类型: 分析结果}
        """
        tasks = [
            {
                "func": self.agent._analyze_financial,
                "args": (stock_code,),
                "task_id": "financial"
            },
            {
                "func": self.agent._detect_risk,
                "args": (stock_code,),
                "task_id": "risk"
            },
            {
                "func": self.agent._analyze_tourism,
                "args": (stock_code,),
                "task_id": "tourism"
            }
        ]

        results = self.executor.execute_parallel(tasks)

        return {
            r["task_id"]: r["result"] if r["success"] else r["error"]
            for r in results
        }

    def execute_with_cache_fallback(
        self,
        func: Callable,
        cache_key: str,
        *args,
        **kwargs
    ) -> Any:
        """
        带缓存降级的执行

        流程：
        1. 先查缓存
        2. 未命中则执行
        3. 并行预加载相关数据

        Args:
            func: 要执行的函数
            cache_key: 缓存键
            *args: 函数位置参数
            **kwargs: 函数关键字参数

        Returns:
            函数执行结果
        """
        from core.cache import get_cache_manager

        cache = get_cache_manager()

        # 尝试从缓存获取
        cached = cache.get(cache_key, kwargs.get("params"))
        if cached is not None:
            logger.info(f"Cache hit for key: {cache_key}")
            return cached

        # 缓存未命中，执行查询
        logger.info(f"Cache miss for key: {cache_key}, executing...")
        result = func(*args, **kwargs)

        # 存入缓存
        cache.set(cache_key, result, kwargs.get("params"))

        return result

    def shutdown(self):
        """关闭执行器"""
        self.executor.shutdown()


# 便捷函数
def get_parallel_executor(agent=None, max_workers: int = 3) -> ParallelExecutor:
    """获取并行执行器实例"""
    return ParallelExecutor(max_workers=max_workers)


def get_parallel_agent_executor(agent, max_workers: int = 3) -> ParallelAgentExecutor:
    """获取并行Agent执行器实例"""
    return ParallelAgentExecutor(agent, max_workers=max_workers)
