"""
多Agent聊天服务

实现3-Agent架构：
1. Router Agent：路由判断，决定用户问题应该由哪个Agent处理
2. Finance Agent：财务分析，处理财务指标、ESG评分等
3. Market Agent：行情分析，处理股价、成交量等
"""

import json
from pathlib import Path
from typing import Optional, Dict, Any
from core.llm.config import LLMConfig
from core.llm.prompts.router_prompt import get_router_prompt
from core.llm.prompts.finance_prompt import get_finance_system_prompt
from core.llm.prompts.market_prompt import get_market_system_prompt


class MultiAgentChatService:
    """
    多Agent聊天服务

    通过结构化数据Prompt注入，让LLM直接理解数据并生成自然语言回答。
    """

    def __init__(self):
        """初始化服务，加载预处理的数据"""
        self._load_prompt_data()

    def _load_prompt_data(self):
        """加载预处理好的Prompt数据"""
        data_dir = Path(__file__).parent.parent / "llm" / "prompt_data"

        # 加载公司信息
        with open(data_dir / "company_info.json", "r", encoding="utf-8") as f:
            self.company_info: Dict[str, Any] = json.load(f)

        # 加载财务数据
        with open(data_dir / "finance_data.json", "r", encoding="utf-8") as f:
            self.finance_data: Dict[str, Any] = json.load(f)

        # 加载行情数据
        with open(data_dir / "market_data.json", "r", encoding="utf-8") as f:
            self.market_data: Dict[str, Any] = json.load(f)

    def chat(self, user_message: str, session_id: Optional[str] = None) -> Dict[str, str]:
        """
        处理用户消息

        Args:
            user_message: 用户输入的消息
            session_id: 会话ID（可选，用于多轮对话）

        Returns:
            Dict[str, str]: 包含reply和session_id的字典
        """
        # Step 1: 路由判断
        route = self._route_question(user_message)

        # Step 2: 根据路由调用对应Agent
        if route == "finance":
            reply = self._finance_agent_chat(user_message)
        elif route == "market":
            reply = self._market_agent_chat(user_message)
        else:
            reply = self._unknown_route_response()

        return {
            "reply": reply,
            "session_id": session_id or "new_session"
        }

    def _route_question(self, user_message: str) -> str:
        """
        路由判断 - 使用LLM判断用户问题应该路由到哪个Agent

        Args:
            user_message: 用户消息

        Returns:
            str: 路由结果 (finance / market / unknown)
        """
        try:
            # 准备公司列表
            company_list = json.dumps(
                self.company_info["companies"],
                ensure_ascii=False,
                indent=2
            )

            # 获取Router Prompt
            router_prompt = get_router_prompt(company_list)

            # 调用LLM进行路由判断
            response = LLMConfig.chat_simple(
                user_input=user_message,
                system_prompt=router_prompt
            )

            # 解析路由结果
            route = response.strip().lower()

            # 验证路由结果
            if route in ["finance", "market"]:
                return route
            else:
                return "unknown"

        except Exception as e:
            print(f"[Router Error] {e}")
            # 路由失败时，使用关键词匹配作为降级策略
            return self._fallback_route(user_message)

    def _fallback_route(self, user_message: str) -> str:
        """
        降级路由策略 - 使用关键词匹配

        Args:
            user_message: 用户消息

        Returns:
            str: 路由结果
        """
        message_lower = user_message.lower()

        # 财务相关关键词
        finance_keywords = [
            "营收", "利润", "roe", "roa", "负债", "现金流", "财务",
            "esg", "环境", "治理", "健康度", "盈利", "偿债", "成长",
            "毛利", "净利", "资产", "权益", "指标", "分析"
        ]

        # 行情相关关键词
        market_keywords = [
            "股价", "行情", "涨跌", "成交量", "换手率", "收盘价",
            "开盘价", "最高价", "最低价", "k线", "走势", "交易"
        ]

        # 计算匹配分数
        finance_score = sum(1 for kw in finance_keywords if kw in message_lower)
        market_score = sum(1 for kw in market_keywords if kw in message_lower)

        if finance_score > market_score:
            return "finance"
        elif market_score > finance_score:
            return "market"
        elif finance_score > 0:
            return "finance"  # 默认偏向财务
        else:
            return "unknown"

    def _finance_agent_chat(self, user_message: str) -> str:
        """
        财务分析Agent处理

        Args:
            user_message: 用户消息

        Returns:
            str: AI回复
        """
        try:
            # 准备System Prompt
            system_prompt = get_finance_system_prompt(
                company_info=json.dumps(self.company_info, ensure_ascii=False, indent=2),
                finance_data=json.dumps(self.finance_data["financial_data"], ensure_ascii=False, indent=2),
                esg_data=json.dumps(self.finance_data["esg_data"], ensure_ascii=False, indent=2),
                benchmarks=json.dumps(self.finance_data["benchmarks"], ensure_ascii=False, indent=2)
            )

            # 调用LLM
            response = LLMConfig.chat_simple(
                user_input=user_message,
                system_prompt=system_prompt
            )

            return response

        except Exception as e:
            return f"抱歉，财务分析服务暂时不可用。错误信息：{str(e)}"

    def _market_agent_chat(self, user_message: str) -> str:
        """
        行情数据Agent处理

        Args:
            user_message: 用户消息

        Returns:
            str: AI回复
        """
        try:
            # 准备System Prompt
            system_prompt = get_market_system_prompt(
                company_info=json.dumps(self.company_info, ensure_ascii=False, indent=2),
                market_data=json.dumps(self.market_data["stock_prices"], ensure_ascii=False, indent=2)
            )

            # 调用LLM
            response = LLMConfig.chat_simple(
                user_input=user_message,
                system_prompt=system_prompt
            )

            return response

        except Exception as e:
            return f"抱歉，行情分析服务暂时不可用。错误信息：{str(e)}"

    def _unknown_route_response(self) -> str:
        """
        无法识别路由时的响应

        Returns:
            str: 引导性回复
        """
        return """您好！我是文旅财报智能体的智能助手，目前可以为您解答以下两类问题：

**1. 财务分析类**
- 公司财务指标（营收、利润、ROE、ROA等）
- 健康度评分和风险评估
- ESG（环境、社会、治理）评分
- 多公司财务对比分析

**2. 行情数据类**
- 股票价格和走势
- 成交量和换手率
- 日K线数据（近6个月）

请问您想了解哪方面的信息？例如：
- "黄山旅游2024年的财务表现如何？"
- "峨眉山A最近的股价走势怎么样？"
- "对比黄山旅游和峨眉山A的ROE"
"""


# 创建全局实例（延迟初始化）
_multi_agent_service: Optional[MultiAgentChatService] = None


def get_multi_agent_service() -> MultiAgentChatService:
    """获取多Agent服务实例（单例模式）"""
    global _multi_agent_service
    if _multi_agent_service is None:
        _multi_agent_service = MultiAgentChatService()
    return _multi_agent_service
