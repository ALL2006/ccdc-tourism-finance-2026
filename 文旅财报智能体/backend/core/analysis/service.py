"""
分析服务层

提供统一的业务分析入口，整合各个分析引擎。

功能：
- 对公司进行全面分析（财务+风险+文旅特色）
- 对比多家公司
- 生成分析报告
"""

from typing import Dict, Any, List, Optional
from .financial import FinancialAnalyzer
from .risk import RiskAnalyzer
from .tourism import TourismAnalyzer
from .esg import ESGAnalyzer
import sys
from pathlib import Path

# 添加backend到路径以支持导入
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from data.repository.finance_repo import FinanceRepository


class AnalysisService:
    """
    分析服务 - 统一入口

    整合财务分析、风险评估、文旅特色分析三个引擎，
    提供一站式分析服务。

    使用方法：
        service = AnalysisService()
        result = service.analyze_company("sh600054")
    """

    def __init__(self):
        """初始化分析服务"""
        self.financial_analyzer = FinancialAnalyzer()
        self.risk_analyzer = RiskAnalyzer()
        self.tourism_analyzer = TourismAnalyzer()
        self.repo = FinanceRepository()

    def analyze_company(self, stock_code: str, year: Optional[int] = None) -> Dict[str, Any]:
        """
        对公司进行全面分析

        执行财务分析、风险评估、文旅特色分析，
        返回综合分析结果。

        Args:
            stock_code: 股票代码（如 "sh600054"）
            year: 年份（可选，如 2024），用于筛选特定年份的财务数据

        Returns:
            Dict: 包含公司信息和各类分析结果
            {
                "company": {...},           # 公司信息
                "financial": {...},         # 财务分析结果
                "risk": {...},              # 风险评估结果
                "tourism": {...},           # 文旅特色分析结果
                "summary": {...},           # 综合摘要
            }

        Example:
            >>> service = AnalysisService()
            >>> result = service.analyze_company("sh600054")
            >>> print(result['financial']['health_score'])
            75.5
        """
        # 获取公司信息
        company = self.repo.get_company_info(stock_code)
        if not company:
            return {"error": f"未找到公司信息: {stock_code}"}

        # 根据年份参数获取财务数据
        if year:
            # 指定年份：获取该年份及前一年的数据（用于计算增长率）
            # 前一年数据用于同比计算
            start_date = f"{year - 1}-01-01"
            end_date = f"{year}-12-31"
            all_data = self.repo.get_company_data(stock_code, start_date=start_date, end_date=end_date)

            # 筛选出指定年份和前一年的数据
            year_data = [d for d in all_data if d.get("report_date", "").startswith(str(year))]
            prev_year_data = [d for d in all_data if d.get("report_date", "").startswith(str(year - 1))]

            # 如果指定年份没有数据，返回错误
            if not year_data:
                return {"error": f"无 {year} 年财务数据: {stock_code}"}

            # 将数据重新排列：指定年份的数据在前，前一年的数据在后
            # 这样 data[0] 就是指定年份的最新数据
            data = year_data + prev_year_data
        else:
            # 未指定年份：获取全部数据
            data = self.repo.get_company_data(stock_code)

        if not data:
            return {"error": f"无财务数据: {stock_code}"}

        # 执行各类分析
        financial_result = self.financial_analyzer.analyze(stock_code, data)
        risk_result = self.risk_analyzer.analyze(stock_code, data)
        tourism_result = self.tourism_analyzer.analyze(stock_code, data)

        # 生成综合摘要
        summary = self._generate_summary(financial_result, risk_result, tourism_result)

        return {
            "company": company,
            "financial": {
                "success": financial_result.success,
                "analysis_date": financial_result.analysis_date,
                **financial_result.details
            },
            "risk": {
                "success": risk_result.success,
                **risk_result.details
            },
            "tourism": {
                "success": tourism_result.success,
                **tourism_result.details
            },
            "summary": summary,
        }

    def analyze_companies(self, stock_codes: List[str]) -> Dict[str, Any]:
        """
        批量分析多家公司

        Args:
            stock_codes: 股票代码列表

        Returns:
            Dict: 各公司分析结果
            {
                "results": {stock_code: analysis_result, ...},
                "comparison": {...},  # 对比分析
                "ranking": {...},     # 排名
            }

        Example:
            >>> service = AnalysisService()
            >>> result = service.analyze_companies(["sh600054", "sz000888"])
            >>> for code, analysis in result['results'].items():
            ...     print(f"{code}: {analysis['financial']['health_score']}")
        """
        results = {}
        health_scores = {}

        # 分析各公司
        for code in stock_codes:
            results[code] = self.analyze_company(code)
            if "financial" in results[code]:
                health_scores[code] = results[code]["financial"].get("health_score", 0)

        # 生成对比分析
        comparison = self._compare_companies(results)

        # 生成排名
        ranking = self._generate_ranking(health_scores, results)

        return {
            "results": results,
            "comparison": comparison,
            "ranking": ranking,
        }

    def get_financial_analysis(self, stock_code: str) -> Dict[str, Any]:
        """
        获取财务分析结果

        Args:
            stock_code: 股票代码

        Returns:
            Dict: 财务分析结果
        """
        data = self.repo.get_company_data(stock_code)
        if not data:
            return {"error": f"无财务数据: {stock_code}"}

        result = self.financial_analyzer.analyze(stock_code, data)
        return {
            "success": result.success,
            "analysis_date": result.analysis_date,
            **result.details
        }

    def get_risk_analysis(self, stock_code: str) -> Dict[str, Any]:
        """
        获取风险评估结果

        Args:
            stock_code: 股票代码

        Returns:
            Dict: 风险评估结果
        """
        data = self.repo.get_company_data(stock_code)
        if not data:
            return {"error": f"无财务数据: {stock_code}"}

        result = self.risk_analyzer.analyze(stock_code, data)
        return {
            "success": result.success,
            **result.details
        }

    def get_tourism_analysis(self, stock_code: str) -> Dict[str, Any]:
        """
        获取文旅特色分析结果

        Args:
            stock_code: 股票代码

        Returns:
            Dict: 文旅特色分析结果
        """
        data = self.repo.get_company_data(stock_code)
        if not data:
            return {"error": f"无财务数据: {stock_code}"}

        result = self.tourism_analyzer.analyze(stock_code, data)
        return {
            "success": result.success,
            **result.details
        }

    def _generate_summary(
        self,
        financial_result,
        risk_result,
        tourism_result
    ) -> Dict[str, Any]:
        """
        生成综合摘要

        Args:
            financial_result: 财务分析结果
            risk_result: 风险分析结果
            tourism_result: 文旅特色分析结果

        Returns:
            Dict: 综合摘要
        """
        financial_details = financial_result.details
        risk_details = risk_result.details
        tourism_details = tourism_result.details

        # 健康度评分
        health_score = financial_details.get("health_score", 0)
        health_level = financial_details.get("health_level", "未知")

        # 风险等级
        risk_level = risk_details.get("risk_level", "unknown")
        risk_count = risk_details.get("risk_count", 0)

        # 恢复率
        recovery_rate = tourism_details.get("recovery", {}).get("recovery_rate", 0)

        # 生成评价
        if health_score >= 80 and risk_level == "low":
            evaluation = "企业经营状况良好，无明显风险"
        elif health_score >= 60 and risk_level in ["low", "medium"]:
            evaluation = "企业经营状况尚可，需关注部分风险"
        elif health_score >= 40:
            evaluation = "企业经营面临挑战，存在多项风险"
        else:
            evaluation = "企业经营困难，亟需改进"

        return {
            "health_score": health_score,
            "health_level": health_level,
            "risk_level": risk_level,
            "risk_count": risk_count,
            "recovery_rate": recovery_rate,
            "evaluation": evaluation,
        }

    def _compare_companies(self, results: Dict[str, Dict]) -> Dict[str, Any]:
        """
        对比多家公司

        Args:
            results: 各公司分析结果

        Returns:
            Dict: 对比分析结果
        """
        comparison = {
            "health_scores": {},
            "risk_levels": {},
            "recovery_rates": {},
        }

        for code, result in results.items():
            if "financial" in result:
                comparison["health_scores"][code] = result["financial"].get("health_score", 0)
            if "risk" in result:
                comparison["risk_levels"][code] = result["risk"].get("risk_level", "unknown")
            if "tourism" in result:
                comparison["recovery_rates"][code] = result["tourism"].get("recovery", {}).get("recovery_rate", 0)

        return comparison

    def _generate_ranking(
        self,
        health_scores: Dict[str, float],
        results: Dict[str, Dict]
    ) -> Dict[str, Any]:
        """
        生成排名

        Args:
            health_scores: 各公司健康度评分
            results: 各公司分析结果

        Returns:
            Dict: 排名结果
        """
        # 按健康度评分排序
        sorted_companies = sorted(
            health_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        ranking = {
            "by_health_score": [
                {"stock_code": code, "score": score, "rank": i + 1}
                for i, (code, score) in enumerate(sorted_companies)
            ],
            "best_company": sorted_companies[0][0] if sorted_companies else None,
            "worst_company": sorted_companies[-1][0] if sorted_companies else None,
        }

        return ranking

    def get_all_companies_analysis(self) -> Dict[str, Any]:
        """
        获取所有公司的分析结果

        Returns:
            Dict: 所有公司的分析结果和排名
        """
        all_companies = self.repo.get_all_companies()
        stock_codes = [c["stock_code"] for c in all_companies]

        return self.analyze_companies(stock_codes)

    def _format_value(self, value, format_str="{:.2f}", default="N/A"):
        """
        安全格式化数值，处理None值

        Args:
            value: 要格式化的值
            format_str: 格式化字符串
            default: 当值为None时的默认值

        Returns:
            str: 格式化后的字符串
        """
        if value is None:
            return default
        try:
            return format_str.format(value)
        except (TypeError, ValueError):
            return str(value)

    def generate_report(self, stock_code: str) -> str:
        """
        生成文字分析报告

        Args:
            stock_code: 股票代码

        Returns:
            str: 分析报告（文字格式）
        """
        result = self.analyze_company(stock_code)

        if "error" in result:
            return f"分析失败：{result['error']}"

        company = result["company"]
        financial = result["financial"]
        risk = result["risk"]
        summary = result["summary"]

        # 获取各指标值，处理None情况
        profitability = financial.get('profitability', {})
        growth = financial.get('growth', {})
        solvency = financial.get('solvency', {})

        roe = self._format_value(profitability.get('roe'))
        gross_margin = self._format_value(profitability.get('gross_margin'))
        net_margin = self._format_value(profitability.get('net_margin'))

        revenue_growth = self._format_value(growth.get('revenue_growth'))
        profit_growth = self._format_value(growth.get('profit_growth'))

        debt_ratio = self._format_value(solvency.get('debt_ratio'))
        equity_ratio = self._format_value(solvency.get('equity_ratio'))
        current_ratio = self._format_value(solvency.get('current_ratio'))

        recovery_rate = self._format_value(summary.get('recovery_rate', 0), "{:.1f}%", "N/A")

        report_lines = [
            f"# {company['company_name']}（{company['stock_code']}）分析报告",
            "",
            "## 一、综合评价",
            f"- 健康度评分：{financial.get('health_score', 'N/A')}分（{financial.get('health_level', '未知')}）",
            f"- 风险等级：{risk.get('risk_level', 'unknown')}",
            f"- 疫情恢复率：{recovery_rate}",
            f"- 综合评价：{summary.get('evaluation', '暂无评价')}",
            "",
            "## 二、财务分析",
            f"- 盈利能力：ROE={roe}%，毛利率={gross_margin}%，净利率={net_margin}%",
            f"- 成长性：营收增长{revenue_growth}%，净利润增长{profit_growth}%",
            f"- 偿债能力：资产负债率={debt_ratio}%，权益比率={equity_ratio}%，流动比率={current_ratio}",
            "",
            "## 三、风险评估",
            f"- 发现风险：{risk.get('risk_count', 0)}项",
        ]

        risks = risk.get('risks', [])
        if risks:
            report_lines.append("- 风险详情：")
            for risk_item in risks[:5]:  # 最多显示5项
                report_lines.append(f"  - {risk_item.get('type', '未知')}（{risk_item.get('level', 'unknown')}）：{risk_item.get('description', '无描述')}")

        return "\n".join(report_lines)

    def get_history_trend(self, stock_code: str, years: int = None) -> Dict[str, Any]:
        """
        获取历史趋势数据

        Args:
            stock_code: 股票代码
            years: 获取最近几年的数据（None表示全部历史数据）

        Returns:
            Dict: 历史趋势数据
            {
                "periods": ["1993-12-31", "1994-12-31", ...],
                "revenue": [...],
                "net_profit": [...],
                "roe": [...],
                "roa": [...],
                "health_scores": [...]
            }
        """
        data = self.repo.get_company_data(stock_code)
        if not data:
            return {"error": f"无财务数据: {stock_code}"}

        # 按时间正序排列（从最早到最新）
        sorted_data = sorted(data, key=lambda x: x.get("report_date", ""))

        # 如果指定年数限制，筛选数据
        if years and len(sorted_data) > years * 4:  # 每年约4个季度
            sorted_data = sorted_data[-years * 4:]

        periods = []
        revenue = []
        net_profit = []
        roe = []
        roa = []
        health_scores = []

        for item in sorted_data:
            periods.append(item.get("report_date", ""))
            revenue.append(item.get("revenue", 0) or 0)
            net_profit.append(item.get("net_profit", 0) or 0)
            roe.append(item.get("roe", 0) or 0)
            roa.append(item.get("roa", 0) or 0)

            # 计算历史健康度评分
            metrics = {
                "roe": item.get("roe", 0) or 0,
                "roa": item.get("roa", 0) or 0,
                "gross_profit_margin": item.get("gross_profit_margin", 0) or 0,
                "net_margin": 0,
                "debt_ratio": item.get("debt_to_asset_ratio", 100) or 100,
                "current_ratio": item.get("current_ratio", 0) or 0,
            }

            # 计算净利率
            revenue_val = item.get("revenue", 0) or 0
            net_profit_val = item.get("net_profit", 0) or 0
            if revenue_val > 0:
                metrics["net_margin"] = (net_profit_val / revenue_val) * 100

            score = self.financial_analyzer._calculate_health_score(metrics)[0]
            health_scores.append(score)

        return {
            "periods": periods,
            "revenue": revenue,
            "net_profit": net_profit,
            "roe": roe,
            "roa": roa,
            "health_scores": health_scores
        }
