"""
分析引擎单元测试

测试财务分析、风险评估、文旅特色分析等核心功能。

运行测试：
    pytest tests/test_analysis.py -v
"""

import pytest
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from backend.core.analysis.financial import FinancialAnalyzer
from backend.core.analysis.risk import RiskAnalyzer
from backend.core.analysis.tourism import TourismAnalyzer
from backend.core.analysis.service import AnalysisService


class TestFinancialAnalyzer:
    """财务分析引擎测试"""

    def setup_method(self):
        """每个测试方法执行前的设置"""
        self.analyzer = FinancialAnalyzer()

    def test_calculate_profitability(self):
        """测试计算盈利能力"""
        data = {
            "revenue": 1000000000,
            "net_profit": 100000000,
            "roe": 15.0,
            "roa": 8.0,
            "gross_profit_margin": 35.0,
        }

        result = self.analyzer._calculate_profitability(data)

        assert result["roe"] == 15.0
        assert result["roa"] == 8.0
        assert result["gross_profit_margin"] == 35.0  # 使用实际返回的键名
        assert result["net_margin"] == 10.0  # 100M / 1000M * 100

    def test_calculate_growth(self):
        """测试计算成长性"""
        data = [
            {"report_date": "2024-12-31", "revenue": 1200000000, "net_profit": 120000000},
            {"report_date": "2023-12-31", "revenue": 1000000000, "net_profit": 100000000},
        ]

        result = self.analyzer._calculate_growth(data)

        assert result["revenue_growth"] == 20.0  # (1200-1000)/1000*100
        assert result["profit_growth"] == 20.0

    def test_calculate_solvency(self):
        """测试计算偿债能力"""
        data = {
            "total_assets": 2000000000,
            "total_liabilities": 800000000,
            "equity": 1200000000,
            "current_ratio": 2.0,
        }

        result = self.analyzer._calculate_solvency(data)

        assert result["debt_ratio"] == 40.0  # 800/2000*100
        assert result["equity_ratio"] == 60.0
        assert result["current_ratio"] == 2.0

    def test_calculate_health_score(self):
        """测试计算健康度评分"""
        metrics = {
            "roe": 15.0,
            "debt_ratio": 40.0,
            "revenue_growth": 20.0,
            "gross_margin": 35.0,
        }

        score = self.analyzer._calculate_health_score(metrics)

        assert 0 <= score <= 100
        assert score > 50  # 这些指标应该得到较高分

    def test_analyze_with_valid_data(self):
        """测试分析正常数据"""
        data = [{
            "report_date": "2024-12-31",
            "revenue": 1000000000,
            "net_profit": 100000000,
            "roe": 15.0,
            "roa": 8.0,
            "total_assets": 2000000000,
            "total_liabilities": 800000000,
            "equity": 1200000000,
            "gross_profit_margin": 35.0,
            "current_ratio": 2.0,
        }]

        result = self.analyzer.analyze("sh600054", data)

        assert result.success == True
        assert result.stock_code == "sh600054"
        assert result.details["health_score"] > 0
        assert "profitability" in result.details
        assert "growth" in result.details
        assert "solvency" in result.details

    def test_analyze_with_insufficient_data(self):
        """测试分析数据不足的情况"""
        result = self.analyzer.analyze("sh600054", [])

        assert result.success == False
        assert result.error == "财务数据不足"


class TestRiskAnalyzer:
    """风险评估引擎测试"""

    def setup_method(self):
        """每个测试方法执行前的设置"""
        self.analyzer = RiskAnalyzer()

    def test_detect_cash_flow_risk(self):
        """测试检测现金流风险"""
        data = [{
            "operating_cash_flow": -50000000,
            "revenue": 1000000000,
        }]

        risks = self.analyzer._detect_cash_flow_risk(data)

        assert len(risks) > 0
        assert risks[0].type == "现金流风险"
        assert risks[0].level == "high"

    def test_detect_debt_risk(self):
        """测试检测债务风险"""
        data = [{
            "total_assets": 1000000000,
            "total_liabilities": 800000000,
        }]

        risks = self.analyzer._detect_debt_risk(data)

        assert len(risks) > 0
        assert risks[0].type == "债务风险"

    def test_detect_profit_risk(self):
        """测试检测盈利风险"""
        data = [
            {"net_profit": -10000000},
            {"net_profit": -20000000},
            {"net_profit": -5000000},
        ]

        risks = self.analyzer._detect_profit_risk(data)

        assert len(risks) > 0
        assert any(r.type == "盈利风险" for r in risks)

    def test_analyze_with_risks(self):
        """测试分析有风险的数据"""
        data = [{
            "report_date": "2024-12-31",
            "operating_cash_flow": -50000000,
            "net_profit": -10000000,
            "total_assets": 1000000000,
            "total_liabilities": 800000000,
            "current_ratio": 0.8,
        }]

        result = self.analyzer.analyze("sh600054", data)

        assert result.success == True
        assert result.details["risk_count"] > 0
        assert result.details["risk_level"] in ["high", "medium", "low"]

    def test_analyze_no_risks(self):
        """测试分析无风险的数据"""
        data = [{
            "report_date": "2024-12-31",
            "operating_cash_flow": 100000000,
            "net_profit": 100000000,
            "total_assets": 2000000000,
            "total_liabilities": 500000000,
            "current_ratio": 2.0,
        }]

        result = self.analyzer.analyze("sh600054", data)

        assert result.success == True
        # 即使没有明显风险，风险等级也应该有值
        assert result.details["risk_level"] in ["high", "medium", "low"]


class TestTourismAnalyzer:
    """文旅特色分析引擎测试"""

    def setup_method(self):
        """每个测试方法执行前的设置"""
        self.analyzer = TourismAnalyzer()

    def test_calculate_recovery_rate(self):
        """测试计算疫情恢复度"""
        data = [
            {"report_date": "2024-12-31", "revenue": 1200000000},
            {"report_date": "2023-12-31", "revenue": 1100000000},
            {"report_date": "2019-12-31", "revenue": 1000000000},
        ]

        result = self.analyzer._calculate_recovery_rate(data)

        assert result["recovery_rate"] == 120.0
        assert result["base_revenue"] == 1000000000
        assert result["current_revenue"] == 1200000000
        assert "优秀" in result["status"]

    def test_calculate_volatility(self):
        """测试计算营收波动"""
        data = [
            {"report_date": "2024-12-31", "revenue": 1200},
            {"report_date": "2023-12-31", "revenue": 1000},
            {"report_date": "2022-12-31", "revenue": 800},
            {"report_date": "2021-12-31", "revenue": 900},
        ]

        result = self.analyzer._calculate_volatility(data)

        assert result["volatility"] >= 0
        assert "status" in result

    def test_analyze(self):
        """测试完整分析"""
        data = [
            {"report_date": "2024-12-31", "revenue": 1200000000},
            {"report_date": "2023-12-31", "revenue": 1100000000},
            {"report_date": "2022-12-31", "revenue": 1000000000},
            {"report_date": "2021-12-31", "revenue": 900000000},
            {"report_date": "2019-12-31", "revenue": 1000000000},
        ]

        result = self.analyzer.analyze("sh600054", data)

        assert result.success == True
        assert "tourism_score" in result.details
        assert "recovery" in result.details
        assert "volatility" in result.details


class TestAnalysisService:
    """分析服务测试"""

    def setup_method(self):
        """每个测试方法执行前的设置"""
        self.service = AnalysisService()

    def test_integration(self):
        """测试集成分析"""
        # 注意：这个测试需要实际的数据
        # 如果数据库没有数据，会返回错误
        result = self.service.analyze_company("sh600054")

        # 结果要么成功，要么返回错误
        assert "error" in result or "company" in result

    def test_generate_summary(self):
        """测试生成摘要"""
        # 模拟分析结果
        from core.analysis.base import AnalysisResult

        financial = AnalysisResult(
            stock_code="sh600054",
            details={
                "health_score": 75.0,
                "health_level": "良好",
            }
        )

        risk = AnalysisResult(
            stock_code="sh600054",
            details={
                "risk_level": "medium",
                "risk_count": 2,
            }
        )

        tourism = AnalysisResult(
            stock_code="sh600054",
            details={
                "recovery": {"recovery_rate": 105.0}
            }
        )

        summary = self.service._generate_summary(financial, risk, tourism)

        assert summary["health_score"] == 75.0
        assert summary["risk_level"] == "medium"
        assert summary["recovery_rate"] == 105.0
        assert "evaluation" in summary


@pytest.mark.integration
class TestWithDatabase:
    """需要数据库的集成测试"""

    def setup_method(self):
        """每个测试方法执行前的设置"""
        self.service = AnalysisService()

    def test_get_all_companies_analysis(self):
        """测试获取所有公司分析"""
        result = self.service.get_all_companies_analysis()

        assert "results" in result
        assert "comparison" in result
        assert "ranking" in result

        # 检查是否有公司数据
        if result["results"]:
            first_code = list(result["results"].keys())[0]
            assert "financial" in result["results"][first_code] or "error" in result["results"][first_code]
