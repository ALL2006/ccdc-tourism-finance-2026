"""
基于LLM的文旅智能体

使用智谱AI GLM-4的Function Calling能力实现真正的AI Agent，
支持意图识别、工具自动调用、对话历史管理等能力。
"""

import json
import re
from typing import Dict, Any, List, Optional
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.llm.config import LLMConfig
from core.memory.conversation_memory import ConversationMemory
from core.agent.prompts import (
    SYSTEM_PROMPT,
    TARGET_COMPANIES,
    COMPANY_NAME_TO_CODE,
)
from core.analysis.service import AnalysisService
from data.repository.finance_repo import FinanceRepository
from core.analysis.esg import ESGAnalyzer
from core.agent.sql_agent_tool import get_smart_query


class LLMTourismAgent:
    """
    基于LLM的文旅智能体

    使用Function Calling实现真正的AI Agent能力：
    - LLM进行意图识别
    - 自动工具选择和调用
    - 对话历史管理
    - 多轮对话支持
    """

    def __init__(self):
        """初始化智能体"""
        self.llm_config = LLMConfig()
        self.memory = ConversationMemory()
        self.analysis_service = AnalysisService()
        self.repo = FinanceRepository()
        self.esg_analyzer = ESGAnalyzer()

        # 工具定义（Function Calling格式）
        self._tool_definitions = self._build_tool_definitions()

        # 工具执行器映射
        self._tool_executors = {
            "get_company_info": self._get_company_info,
            "analyze_financial": self._analyze_financial,
            "detect_risk": self._detect_risk,
            "analyze_tourism": self._analyze_tourism,
            "analyze_full": self._analyze_full,
            "compare_companies": self._compare_companies,
            "get_all_companies": self._get_all_companies,
            "analyze_esg": self._analyze_esg,
            "smart_query": self._smart_query,  # 新增：智能SQL查询工具
        }

    def _build_tool_definitions(self) -> List[dict]:
        """
        构建Function Calling工具定义

        Returns:
            list: 工具定义列表
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_company_info",
                    "description": "获取文旅公司的基本信息",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "stock_code": {
                                "type": "string",
                                "description": "股票代码，如 sh600054（黄山旅游）、sz000888（峨眉山A）"
                            }
                        },
                        "required": ["stock_code"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "analyze_financial",
                    "description": "分析文旅公司的财务状况，包括健康度评分、盈利能力、成长性、偿债能力等",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "stock_code": {
                                "type": "string",
                                "description": "股票代码"
                            }
                        },
                        "required": ["stock_code"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "detect_risk",
                    "description": "检测文旅公司的经营风险，包括财务风险、经营风险、文旅特色风险",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "stock_code": {
                                "type": "string",
                                "description": "股票代码"
                            }
                        },
                        "required": ["stock_code"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "analyze_tourism",
                    "description": "分析文旅公司的文旅特色指标，包括疫情恢复度、营收波动等",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "stock_code": {
                                "type": "string",
                                "description": "股票代码"
                            }
                        },
                        "required": ["stock_code"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "analyze_full",
                    "description": "对文旅公司进行全面分析，包括财务、风险、文旅特色等所有维度",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "stock_code": {
                                "type": "string",
                                "description": "股票代码"
                            }
                        },
                        "required": ["stock_code"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "compare_companies",
                    "description": "对比多家文旅公司的健康度评分和风险等级。仅用于健康度和风险评估对比。如果用户询问营收、利润等具体财务数据的对比，请使用smart_query工具。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "stock_codes": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "股票代码列表，如 ['sh600054', 'sz000888']"
                            }
                        },
                        "required": ["stock_codes"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_all_companies",
                    "description": "获取系统支持的所有文旅公司列表",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "analyze_esg",
                    "description": "分析公司ESG（环境、社会、治理）表现，提供ESG评级和多维度评分",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "stock_code": {
                                "type": "string",
                                "description": "股票代码，如sh600054（黄山旅游）、sz000888（峨眉山A）"
                            },
                            "year": {
                                "type": "integer",
                                "description": "分析年份（可选），默认最新年度"
                            }
                        },
                        "required": ["stock_code"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "smart_query",
                    "description": "【强制使用】当用户询问任何涉及'排名'、'最高'、'最低'、'Top'、'超过'、'增长'、'下降'、'对比'、'列出'、'哪些'、'多少家'等关键词时，必须使用此工具。专门处理营收、利润等财务指标的排名、对比、增长率计算。返回格式化的数据表格。重要：即使用户问'列出所有公司'也要使用此工具！不要与其他工具混淆。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "question": {
                                "type": "string",
                                "description": "用户的原始问题，必须原封不动地传入"
                            }
                        },
                        "required": ["question"]
                    }
                }
            },
        ]

    def chat_with_memory(
        self,
        user_input: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        带记忆的对话（支持多轮对话）

        Args:
            user_input: 用户输入
            session_id: 会话ID（可选，为空则创建新会话）

        Returns:
            dict: {"reply": str, "session_id": str}
        """
        # 创建或使用现有会话
        if not session_id:
            session_id = self.memory.create_session()

        # 获取对话历史
        history = self.memory.get_history(session_id, limit=10)

        # 构建消息（包含历史）
        messages = self.llm_config.format_messages_with_history(
            user_input=user_input,
            history=history,
            system_prompt=SYSTEM_PROMPT
        )

        # 保存用户消息
        self.memory.save_message(session_id, "user", user_input)

        # 调用LLM with tools
        response = self.llm_config.chat_with_tools(
            messages=messages,
            tools=self._tool_definitions
        )

        # 处理工具调用
        reply = self._process_response(response, session_id)

        # 保存助手回复
        self.memory.save_message(session_id, "assistant", reply)

        return {
            "reply": reply,
            "session_id": session_id
        }

    def chat(self, user_input: str) -> str:
        """
        对话（兼容旧接口）

        Args:
            user_input: 用户输入

        Returns:
            str: 智能体回复
        """
        result = self.chat_with_memory(user_input)
        return result["reply"]

    def _process_response(self, response: Any, session_id: str) -> str:
        """
        处理LLM响应

        Args:
            response: LLM响应对象
            session_id: 会话ID

        Returns:
            str: 最终回复内容
        """
        # 如果有工具调用，执行工具
        if hasattr(response, 'tool_calls') and response.tool_calls:
            tool_results = []

            for tool_call in response.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                # 执行工具
                result = self._execute_tool(function_name, function_args)
                tool_results.append(result)

            # 使用工具结果生成自然语言回复
            if tool_results:
                return self._generate_reply_from_tools(tool_results)

        # 如果直接有内容，直接返回
        if hasattr(response, 'content') and response.content:
            return response.content

        # 兜底回复
        return "抱歉，我没有理解您的问题。您可以询问支持的公司：黄山旅游、峨眉山A、云南旅游、中青旅、中国中免、宋城演艺、华侨城A、锦江酒店。"

    def _execute_tool(self, function_name: str, arguments: Dict[str, Any]) -> str:
        """
        执行工具

        Args:
            function_name: 工具名称
            arguments: 工具参数

        Returns:
            str: 工具执行结果
        """
        executor = self._tool_executors.get(function_name)

        if not executor:
            return f"工具 {function_name} 不存在"

        try:
            return executor(**arguments)
        except Exception as e:
            return f"执行工具 {function_name} 时出错: {str(e)}"

    def _generate_reply_from_tools(self, tool_results: List[str]) -> str:
        """
        根据工具结果生成自然语言回复

        Args:
            tool_results: 工具执行结果列表

        Returns:
            str: 自然语言回复
        """
        # 简单合并多个结果
        if len(tool_results) == 1:
            return tool_results[0]
        else:
            return "\n\n".join(tool_results)

    # ==================== 工具执行器 ====================

    def _get_company_info(self, stock_code: str) -> str:
        """获取公司信息（包括最新营收数据）"""
        company = self.repo.get_company_info(stock_code)
        if not company:
            return f"未找到股票代码为 {stock_code} 的公司。"

        # 获取最新财务数据
        financial_data = self.repo.get_latest_financial_data(stock_code)
        print(f"[DEBUG] get_company_info: stock_code={stock_code}, financial_data={financial_data}")

        output = (
            f"{company['company_name']}（{company['stock_code']}）\n"
            f"公司类型：{company['company_type']}\n"
            f"上市日期：{company.get('listing_date', '未知')}"
        )

        # 如果有财务数据，添加营收信息
        if financial_data:
            revenue = financial_data.get('revenue')
            report_date = financial_data.get('report_date')
            print(f"[DEBUG] revenue={revenue}, report_date={report_date}")
            if revenue is not None and report_date:
                # 简单格式化：添加千分位分隔符
                revenue_str = f"{revenue:,.0f}"
                output += f"\n最新报告期({report_date})营收：{revenue_str}元"
        else:
            print(f"[DEBUG] financial_data is None or empty")

        return output

    def _analyze_financial(self, stock_code: str) -> str:
        """分析财务状况"""
        result = self.analysis_service.get_financial_analysis(stock_code)
        if "error" in result:
            return result["error"]

        # 获取最新财务数据用于显示营收
        financial_data = self.repo.get_latest_financial_data(stock_code)

        health_score = result.get("health_score", 0)
        health_level = result.get("health_level", "未知")

        profitability = result.get("profitability", {})
        growth = result.get("growth", {})

        # 安全格式化
        def safe_fmt(val, default="N/A"):
            if val is None:
                return default
            return f"{val:.2f}"

        def format_revenue(rev):
            """格式化营收金额"""
            if rev is None:
                return "N/A"
            try:
                import locale
                locale.setlocale(locale.LC_ALL, 'zh_CN.UTF-8')
                return locale.format_string("%.0f", rev, grouping=True)
            except:
                return f"{rev:,.0f}"

        roe = safe_fmt(profitability.get('roe'))
        gross_margin = safe_fmt(profitability.get('gross_margin'))
        revenue_growth = safe_fmt(growth.get('revenue_growth'))
        profit_growth = safe_fmt(growth.get('profit_growth'))

        output = (
            f"财务分析结果：\n"
            f"健康度评分：{safe_fmt(health_score)}分（{health_level}）\n"
        )

        # 添加营收信息
        if financial_data:
            revenue = financial_data.get('revenue')
            report_date = financial_data.get('report_date')
            if revenue is not None and report_date:
                output += f"最新报告期({report_date})营收：{format_revenue(revenue)}元\n"

        output += (
            f"盈利能力：ROE={roe}%，毛利率={gross_margin}%\n"
            f"成长性：营收增长{revenue_growth}%，净利润增长={profit_growth}%"
        )

        return output

    def _detect_risk(self, stock_code: str) -> str:
        """检测风险"""
        result = self.analysis_service.get_risk_analysis(stock_code)
        if "error" in result:
            return result["error"]

        risk_level = result.get("risk_level", "unknown")
        risk_count = result.get("risk_count", 0)
        risks = result.get("risks", [])

        level_map = {"high": "高", "medium": "中", "low": "低"}
        level_cn = level_map.get(risk_level, risk_level)

        output = f"风险等级：{level_cn}，发现{risk_count}项风险\n"

        if risks:
            output += "风险详情：\n"
            for risk in risks[:5]:
                output += f"- {risk['type']}（{risk['level']}）：{risk['description']}\n"

        return output

    def _analyze_tourism(self, stock_code: str) -> str:
        """分析文旅特色"""
        result = self.analysis_service.get_tourism_analysis(stock_code)
        if "error" in result:
            return result["error"]

        recovery = result.get("recovery", {})
        recovery_rate = recovery.get("recovery_rate", 0)

        return (
            f"文旅特色分析：\n"
            f"疫情恢复率：{recovery_rate:.1f}%（2024 vs 2019）\n"
            f"营收波动：{'较高' if recovery.get('volatility', 0) > 0.3 else '正常'}"
        )

    def _analyze_full(self, stock_code: str) -> str:
        """全面分析"""
        result = self.analysis_service.analyze_company(stock_code)
        if "error" in result:
            return result["error"]

        company = result["company"]
        financial = result["financial"]
        risk = result["risk"]
        summary = result["summary"]

        # 安全格式化函数
        def safe_fmt(value, fmt="{:.2f}", default="N/A"):
            if value is None:
                return default
            try:
                return fmt.format(value)
            except (TypeError, ValueError):
                return str(value)

        profitability = financial.get('profitability', {})
        growth = financial.get('growth', {})

        return (
            f"# {company['company_name']}（{company['stock_code']}）分析报告\n\n"
            f"## 综合评价\n"
            f"健康度评分：{safe_fmt(financial.get('health_score'), '{:.1f}', 'N/A')}分（{financial.get('health_level', '未知')}）\n"
            f"风险等级：{risk.get('risk_level', 'unknown')}\n"
            f"综合评价：{summary.get('evaluation', '暂无评价')}\n\n"
            f"## 财务分析\n"
            f"盈利能力：ROE={safe_fmt(profitability.get('roe'))}%\n"
            f"成长性：营收增长{safe_fmt(growth.get('revenue_growth'))}%\n\n"
            f"## 风险评估\n"
            f"发现风险：{risk.get('risk_count', 0)}项"
        )

    def _compare_companies(self, stock_codes: List[str]) -> str:
        """对比多家公司"""
        if len(stock_codes) < 2:
            return "请提供至少两个股票代码进行对比。"

        result = self.analysis_service.analyze_companies(stock_codes)
        comparison = result.get("comparison", {})
        ranking = result.get("ranking", {})

        output = "公司对比结果：\n\n"

        # 健康度评分对比
        output += "健康度评分：\n"
        for code, score in comparison.get("health_scores", {}).items():
            company = self.repo.get_company_info(code)
            name = company['company_name'] if company else code
            output += f"- {name}：{score:.1f}分\n"

        # 风险等级对比
        output += "\n风险等级：\n"
        level_map = {"high": "高", "medium": "中", "low": "低"}
        for code, level in comparison.get("risk_levels", {}).items():
            company = self.repo.get_company_info(code)
            name = company['company_name'] if company else code
            level_cn = level_map.get(level, level)
            output += f"- {name}：{level_cn}\n"

        return output

    def _get_all_companies(self) -> str:
        """获取所有公司列表"""
        companies = self.repo.get_all_companies()

        output = "系统支持的8家文旅公司：\n\n"

        for company in companies:
            output += f"- {company['company_name']}（{company['stock_code']}）- {company['company_type']}\n"

        return output

    def _analyze_esg(self, stock_code: str, year: Optional[int] = None) -> str:
        """
        分析ESG表现

        Args:
            stock_code: 股票代码
            year: 分析年份（可选）

        Returns:
            str: ESG分析结果
        """
        result = self.esg_analyzer.analyze(stock_code, year=year)

        if not result.success:
            return result.error

        esg_score = result.esg_score
        esg_rating = result.esg_rating
        esg_level = result.esg_level

        # 格式化输出
        output = f"ESG分析结果：\n\n"
        output += f"ESG总分：{esg_score:.1f}分\n"
        output += f"ESG等级：{esg_rating}（{esg_level}）\n\n"

        output += "## 三维度评分\n\n"
        output += f"环境维度(E)：{result.environmental_score:.1f}分\n"
        output += f"社会维度(S)：{result.social_score:.1f}分\n"
        output += f"治理维度(G)：{result.governance_score:.1f}分\n\n"

        output += "## 行业对比\n\n"
        output += f"行业分位：{result.industry_percentile:.1f}%\n"

        # 风险提示
        if result.risks:
            output += "\n## ESG风险\n"
            for risk in result.risks[:3]:
                output += f"- {risk['type']}（{risk['level']}）：{risk['description']}\n"

        return output

    def _smart_query(self, question: str) -> str:
        """
        智能SQL查询工具（增强版）

        使用增强实体识别器进行意图解析，支持：
        - 公司名变体匹配（支持"黄山"、"峨眉"等简称）
        - 多种时间表达（支持"去年"、"今年"、"最近3年"等）
        - 扩展财务指标（支持净利润、ROE、毛利率等）

        Args:
            question: 用户的自然语言问题

        Returns:
            str: 查询结果

        Examples:
            >>> self._smart_query("黄山2024年的营收是多少")
            >>> self._smart_query("峨眉去年的利润")
            >>> self._smart_query("哪家公司营收最高")
        """
        try:
            from core.agent.entity_recognizer import EntityRecognizer
            from core.agent.sql_agent_tool import get_smart_query

            query_tool = get_smart_query()

            # 使用增强实体识别器解析意图
            intent = EntityRecognizer.parse_intent(question)

            # 获取查询参数
            companies = intent["companies"]
            time_info = intent["time"]
            metric = intent["metric"] or "revenue"  # 默认为营收
            action = intent["action"]

            # 根据意图类型路由到不同查询
            if action == "query":
                # 单公司查询
                if len(companies) == 1:
                    company = companies[0]
                    stock_code = EntityRecognizer.format_stock_code(company)

                    if time_info["type"] == "absolute":
                        year = time_info["year"]
                        if year:
                            # 根据指标调用不同查询
                            if metric == "revenue":
                                return query_tool.query_company_revenue_by_year(company, year)
                            elif metric == "net_profit":
                                return query_tool.query_company_profit_by_year(company, year)
                            else:
                                return f"已识别到{company}的{metric}查询，年份{year}，功能开发中..."
                    elif time_info["type"] == "range":
                        # 时间范围查询
                        start_year = time_info["start_year"]
                        end_year = time_info["end_year"]
                        if start_year and end_year:
                            return query_tool.query_company_revenue_range(company, start_year, end_year)

                    # 如果没有明确年份，使用最新年份数据
                    return query_tool.query_company_revenue_by_year(company, datetime.now().year)

            elif action == "compare":
                # 对比查询
                if len(companies) >= 1 and time_info["type"] == "absolute":
                    years = EntityRecognizer.extract_years(question)
                    company = companies[0]

                    if len(years) >= 2:
                        # 多年对比
                        return query_tool.query_revenue_comparison(company, years[0], years[1])
                    elif time_info["year"]:
                        # 单年多公司对比
                        return query_tool.query_multi_company_revenue(companies, time_info["year"])
                    else:
                        return query_tool.query_revenue_comparison(company, datetime.now().year - 1, datetime.now().year)

                # 多公司对比（默认最近两年）
                if len(companies) >= 2:
                    current_year = datetime.now().year
                    return query_tool.query_multi_company_revenue(companies, current_year - 1, current_year)

            elif action == "rank":
                # 排名查询
                if metric == "revenue":
                    return query_tool.query_top_revenue()
                elif metric == "net_profit":
                    return query_tool.query_top_profit()
                else:
                    return f"已识别到{metric}排名查询，功能开发中..."

            elif action == "list":
                # 列出公司
                if "增长" in question and "超过" in question:
                    # 增长率筛选
                    threshold_match = re.search(r'超过\s*(\d+(?:\.\d+)?)%', question)
                    threshold = float(threshold_match.group(1)) if threshold_match else 20
                    return query_tool.query_growth_companies(threshold)
                else:
                    # 默认返回所有公司对比
                    return query_tool.query_top_revenue(10)

            # 降级：如果新逻辑未处理，使用原始逻辑
            return self._smart_query_legacy(question)

        except Exception as e:
            # 出错时降级到原有实现
            return self._smart_query_legacy(question)

    def _smart_query_legacy(self, question: str) -> str:
        """
        智能SQL查询工具（原始版本 - 降级使用）

        保留原有实现作为降级方案。
        """
        try:
            import re

            # 获取智能查询工具
            query_tool = get_smart_query()

            # 意图识别：单公司单年营收查询
            company_match = re.search(
                r'(黄山旅游|峨眉山A|云南旅游|中青旅|中国中免|宋城演艺|华侨城A|锦江酒店)',
                question
            )
            year_match = re.search(r'(\d{4})年', question)

            if company_match and year_match and "营收" in question:
                company = company_match.group(1)
                year = int(year_match.group(1))
                return query_tool.query_company_revenue_by_year(company, year)

            # 意图识别：多年对比
            if "对比" in question and "年" in question:
                company_match = re.search(r'(黄山旅游|峨眉山|丽江旅游|中国中免|中青旅|宋城演艺|华侨城|云南旅游|锦江酒店)', question)
                year_matches = re.findall(r'(\d{4})年', question)

                if company_match and len(year_matches) >= 2:
                    company = company_match.group(1)
                    year1 = int(year_matches[0])
                    year2 = int(year_matches[1])
                    return query_tool.query_revenue_comparison(company, year1, year2)

            # 意图识别：营收排名
            if "最高" in question or "排名" in question or "top" in question.lower():
                return query_tool.query_top_revenue()

            # 意图识别：列出公司、增长率筛选
            if "列出" in question or "哪些" in question or "多少家" in question:
                if "增长" in question and "超过" in question:
                    threshold_match = re.search(r'超过\s*(\d+(?:\.\d+)?)%', question)
                    if threshold_match:
                        threshold = float(threshold_match.group(1))
                        return query_tool.query_growth_companies(threshold)
                    return query_tool.query_growth_companies(20)
                # 默认返回所有公司的营收对比
                return query_tool.query_top_revenue(10)

            # 意图识别：增长超过
            if "增长" in question and "超过" in question:
                threshold_match = re.search(r'超过\s*(\d+(?:\.\d+)?)%', question)
                if threshold_match:
                    threshold = float(threshold_match.group(1))
                    return query_tool.query_growth_companies(threshold)
                return query_tool.query_growth_companies(20)

            # 默认返回提示
            return "抱歉，我暂时无法理解这个问题。请尝试：\n- 黄山旅游2024年的营收是多少？\n- 对比XX公司YYYY年和ZZZZ年的营收\n- 哪家公司的营收最高\n- 列出营收增长超过X%的公司"

        except Exception as e:
            return f"智能查询遇到问题：{str(e)}\n\n请尝试其他分析功能。"
