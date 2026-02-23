"""
Prompts模块

提供多Agent系统所需的各种Prompt模板。
"""

from .router_prompt import get_router_prompt
from .finance_prompt import get_finance_system_prompt
from .market_prompt import get_market_system_prompt

__all__ = [
    "get_router_prompt",
    "get_finance_system_prompt",
    "get_market_system_prompt"
]
