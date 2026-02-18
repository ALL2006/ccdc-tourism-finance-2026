"""
Agent工具集

定义智能体可调用的工具，用于查询公司信息、执行分析等。
"""

from typing import Dict, Any
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.analysis.service import AnalysisService
from data.repository.finance_repo import FinanceRepository


class AgentTools:
    """
    Agent工具集

    提供智能体可调用的各种工具方法。
    """

    def __init__(self):
        """初始化工具集"""
        self.analysis_service = AnalysisService()
        self.repo = FinanceRepository()

    @staticmethod
    def _safe_format(value: Any, format_type: str = "float", default: Any = 0) -> str:
        """
        安全格式化数值

        Args:
            value: 要格式化的值
            format_type: 格式类型 ("float", "int")
            default: 默认值

        Returns:
            str: 格式化后的字符串
        """
        if value is None:
            value = default
        if format_type == "float":
            return f"{float(value):.2f}"
        elif format_type == "int":
            return f"{int(value)}"
        return str(value)

    def get_company_info(self, stock_code: str) -> str:
        """
        获取公司基本信息

        Args:
            stock_code: 股票代码（如 "sh600054"）

        Returns:
            str: 公司信息描述
        """
        company = self.repo.get_company_info(stock_code)
        if not company:
            return f"未找到股票代码为 {stock_code} 的公司。"

        return (
            f"{company['company_name']}（{company['stock_code']}）\n"
            f"公司类型：{company['company_type']}\n"
            f"上市日期：{company.get('listing_date', '未知')}"
        )

    def analyze_financial(self, stock_code: str) -> str:
        """
        分析公司财务状况

        Args:
            stock_code: 股票代码

        Returns:
            str: 财务分析结果
        """
        result = self.analysis_service.get_financial_analysis(stock_code)
        if "error" in result:
            return result["error"]

        health_score = result.get("health_score", 0)
        health_level = result.get("health_level", "未知")

        profitability = result.get("profitability", {})
        growth = result.get("growth", {})
        solvency = result.get("solvency", {})

        # 使用安全格式化避免None值错误
        roe = self._safe_format(profitability.get('roe'), "float", 0)
        gross_margin = self._safe_format(profitability.get('gross_margin'), "float", 0)
        revenue_growth = self._safe_format(growth.get('revenue_growth'), "float", 0)
        profit_growth = self._safe_format(growth.get('profit_growth'), "float", 0)
        debt_ratio = self._safe_format(solvency.get('debt_ratio'), "float", 0)

        return (
            f"健康度评分：{self._safe_format(health_score, 'float', 0)}分（{health_level}）\n"
            f"盈利能力：ROE={roe}%，"
            f"毛利率={gross_margin}%\n"
            f"成长性：营收增长{revenue_growth}%，"
            f"净利润增长{profit_growth}%\n"
            f"偿债能力：资产负债率{debt_ratio}%"
        )

    def detect_risk(self, stock_code: str) -> str:
        """
        检测公司风险

        Args:
            stock_code: 股票代码

        Returns:
            str: 风险检测结果
        """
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

    def compare_companies(self, stock_codes_str: str) -> str:
        """
        对比多家公司

        Args:
            stock_codes_str: 股票代码列表（逗号分隔），如 "sh600054,sz000888"

        Returns:
            str: 对比结果
        """
        codes = [c.strip() for c in stock_codes_str.split(",") if c.strip()]

        if len(codes) < 2:
            return "请提供至少两个股票代码进行对比。"

        result = self.analysis_service.analyze_companies(codes)
        comparison = result.get("comparison", {})
        ranking = result.get("ranking", {})

        output = "公司对比结果：\n\n"

        # 健康度评分对比
        output += "健康度评分：\n"
        for code, score in comparison.get("health_scores", {}).items():
            company = self.repo.get_company_info(code)
            name = company['company_name'] if company else code
            score_formatted = self._safe_format(score, "float", 0)
            output += f"- {name}：{score_formatted}分\n"

        # 风险等级对比
        output += "\n风险等级：\n"
        level_map = {"high": "高", "medium": "中", "low": "低"}
        for code, level in comparison.get("risk_levels", {}).items():
            company = self.repo.get_company_info(code)
            name = company['company_name'] if company else code
            level_cn = level_map.get(level, level)
            output += f"- {name}：{level_cn}\n"

        return output

    def get_all_companies(self) -> str:
        """
        获取所有公司列表

        Returns:
            str: 公司列表
        """
        companies = self.repo.get_all_companies()

        output = "系统支持的8家文旅公司：\n\n"

        for company in companies:
            output += f"- {company['company_name']}（{company['stock_code']}）- {company['company_type']}\n"

        return output

    def analyze_tourism(self, stock_code: str) -> str:
        """
        分析公司文旅特色

        Args:
            stock_code: 股票代码

        Returns:
            str: 文旅特色分析结果
        """
        result = self.analysis_service.get_tourism_analysis(stock_code)
        if "error" in result:
            return result["error"]

        recovery = result.get("recovery", {})
        recovery_rate = recovery.get("recovery_rate", 0)

        volatility = result.get("volatility", {})
        volatility_level = volatility.get("volatility", 0)
        status = volatility.get("status", "未知")

        trend = result.get("trend", {})
        trend_desc = trend.get("trend", "未知")

        return (
            f"文旅特色分析：\n"
            f"疫情恢复率：{recovery_rate:.1f}%（2024 vs 2019）\n"
            f"营收波动：{status}（波动系数{volatility_level:.2f}）\n"
            f"增长趋势：{trend_desc}\n"
        )

    def analyze_full(self, stock_code: str) -> str:
        """
        全面分析公司（财务+风险+文旅特色）

        Args:
            stock_code: 股票代码

        Returns:
            str: 全面分析结果
        """
        result = self.analysis_service.analyze_company(stock_code)
        if "error" in result:
            return result["error"]

        company = result["company"]
        financial = result["financial"]
        risk = result["risk"]
        summary = result["summary"]

        output = f"# {company['company_name']}（{company['stock_code']}）分析报告\n\n"
        output += "## 综合评价\n"
        output += f"- 健康度评分：{financial['health_score']:.1f}分（{financial['health_level']}）\n"
        output += f"- 风险等级：{risk['risk_level']}\n"
        output += f"- 综合评价：{summary['evaluation']}\n\n"

        output += "## 财务分析\n"
        profitability = financial.get('profitability', {})
        roe = self._safe_format(profitability.get('roe'), "float", 0)
        output += f"- 盈利能力：ROE={roe}%\n"
        growth = financial.get('growth', {})
        revenue_growth = self._safe_format(growth.get('revenue_growth'), "float", 0)
        output += f"- 成长性：营收增长{revenue_growth}%\n\n"

        output += "## 风险评估\n"
        output += f"- 发现风险：{risk['risk_count']}项\n"

        return output


# 工具描述映射（用于LLM理解）
TOOL_DESCRIPTIONS = {
    "get_company_info": "获取公司基本信息，输入：股票代码（如 sh600054）",
    "analyze_financial": "分析公司财务状况，输入：股票代码",
    "detect_risk": "检测公司风险，输入：股票代码",
    "analyze_tourism": "分析公司文旅特色，输入：股票代码",
    "compare_companies": "对比多家公司，输入：股票代码列表（逗号分隔，如 sh600054,sz000888）",
    "get_all_companies": "获取所有支持的公司列表，无需输入",
    "analyze_full": "全面分析公司（财务+风险+文旅），输入：股票代码",
}
