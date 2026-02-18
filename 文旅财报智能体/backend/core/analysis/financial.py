"""
财务分析引擎

对文旅企业的财务状况进行多维度评估，包括：
- 盈利能力：ROE、ROA、毛利率、净利率
- 成长性：营收增长率、净利润增长率
- 偿债能力：资产负债率、流动比率、权益比率

输出：企业健康度评分（0-100分）
"""

from typing import Dict, Any, List
from .base import AnalysisEngine, AnalysisResult, Metrics


class FinancialAnalyzer(AnalysisEngine):
    """
    财务分析引擎

    通过分析财务报表数据，计算企业的财务指标并评估企业健康度。

    行业基准值及来源：
    - ROE: 10% - 参考龙头文旅企业ROE平均水平(7%-15%)
    - 毛利率: 27.85% - 参考2024年一季度42家文旅集团财务均值
    - 资产负债率: 61% - 参考2024年旅游行业中位数61.08%
    - 流动比率: 1.5 - 传统财务健康标准
    - ROA: 5% - 文旅行业经验值

    健康度评分构成：
    - 盈利能力（25分）：基于ROE和毛利率
    - 偿债能力（25分）：基于资产负债率和流动比率
    - 成长性（25分）：基于营收增长率
    - 毛利率（25分）：与行业基准对比

    数据来源权威机构：
    - 新世纪评级：《文旅基础设施与运营行业2024年信用回顾与2025年展望》
    - 联合资信：《2024年旅游行业运行分析》
    - 国家统计局旅游数据
    """

    # 行业基准值（用于评分）
    BENCHMARKS = {
        "roe": 10.0,           # ROE基准10% - 参考龙头文旅企业ROE平均水平(7%-15%)
        "roa": 5.0,            # ROA基准5% - 文旅行业经验值
        "debt_ratio": 61.0,    # 资产负债率基准61% - 参考2024年旅游行业中位数61.08%
        "current_ratio": 1.5,  # 流动比率基准1.5 - 传统财务健康标准
        "gross_margin": 27.85,  # 毛利率基准27.85% - 参考2024年一季度42家文旅集团财务均值
    }

    # 数据来源说明
    DATA_SOURCES = [
        "新世纪评级：《文旅基础设施与运营行业2024年信用回顾与2025年展望》",
        "联合资信：《2024年旅游行业运行分析》",
        "2024年文旅集团财务分析报告（42家样本）",
        "国家统计局：2024年国内旅游市场数据"
    ]

    def analyze(self, stock_code: str, data: List[Dict[str, Any]]) -> AnalysisResult:
        """
        执行财务分析

        Args:
            stock_code: 股票代码
            data: 财务数据列表（按日期降序排列）

        Returns:
            AnalysisResult: 包含健康度评分和各维度指标
        """
        if not self._validate_data(data):
            return self._empty_result(stock_code, "财务数据不足")

        latest = data[0]

        # 计算各维度指标
        profitability = self._calculate_profitability(latest)
        growth = self._calculate_growth(data)
        solvency = self._calculate_solvency(latest)

        # 计算健康度评分
        all_metrics = {**profitability, **growth, **solvency}
        health_score = self._calculate_health_score(all_metrics)

        # 获取公司名称
        company_name = self._get_company_name(stock_code)

        return AnalysisResult(
            stock_code=stock_code,
            company_name=company_name,
            analysis_date=latest.get("report_date", ""),
            details={
                "health_score": round(health_score, 1),
                "health_level": self._get_health_level(health_score),
                "profitability": profitability,
                "growth": growth,
                "solvency": solvency,
            },
            success=True
        )

    def _calculate_profitability(self, data: Dict[str, Any]) -> Dict[str, float]:
        """
        计算盈利能力指标

        Args:
            data: 单期财务数据

        Returns:
            Dict: 包含ROE、ROA、毛利率、净利率
        """
        revenue = data.get("revenue", 0)
        net_profit = data.get("net_profit", 0)
        equity = data.get("equity", 0)
        total_assets = data.get("total_assets", 0)
        operating_cost = data.get("operating_cost", 0)

        # 优先使用数据库值，如果缺失或为0则计算
        roe = data.get("roe", 0)
        if roe == 0 and equity and equity > 0 and net_profit:
            roe = round((net_profit / equity) * 100, 2)

        roa = data.get("roa", 0)
        if roa == 0 and total_assets and total_assets > 0 and net_profit:
            roa = round((net_profit / total_assets) * 100, 2)

        gross_margin = data.get("gross_profit_margin", 0)
        if gross_margin == 0 and revenue and revenue > 0 and operating_cost:
            gross_margin = round(((revenue - operating_cost) / revenue) * 100, 2)

        # 计算净利率（处理负利润情况）
        if revenue and revenue > 0:
            net_margin = (net_profit / revenue) * 100
        elif revenue == 0 and net_profit < 0:
            # 收入为0但有亏损，净利率为负
            net_margin = -100
        else:
            net_margin = 0

        return {
            "roe": roe,
            "roa": roa,
            "gross_profit_margin": gross_margin,
            "net_margin": round(net_margin, 2),
        }

    def _calculate_growth(self, data: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        计算成长性指标

        对比最近两期数据，计算同比增长率。

        Args:
            data: 财务数据列表（按日期降序）

        Returns:
            Dict: 包含营收增长率、净利润增长率
        """
        if len(data) < 2:
            return {"revenue_growth": 0, "profit_growth": 0}

        latest = data[0]
        previous = data[1]

        revenue_growth = self._calculate_growth_rate(
            latest.get("revenue"),
            previous.get("revenue")
        )
        profit_growth = self._calculate_growth_rate(
            latest.get("net_profit"),
            previous.get("net_profit")
        )

        return {
            "revenue_growth": round(revenue_growth, 2),
            "profit_growth": round(profit_growth, 2),
        }

    def _calculate_solvency(self, data: Dict[str, Any]) -> Dict[str, float]:
        """
        计算偿债能力指标

        Args:
            data: 单期财务数据

        Returns:
            Dict: 包含资产负债率、权益比率、流动比率
        """
        total_assets = data.get("total_assets", 0)
        total_liabilities = data.get("total_liabilities", 0)
        equity = data.get("equity", 0)

        # 计算资产负债率
        debt_ratio = (total_liabilities / total_assets * 100) if total_assets and total_assets > 0 else 0

        # 计算权益比率
        equity_ratio = (equity / total_assets * 100) if total_assets and total_assets > 0 else 0

        return {
            "debt_ratio": round(debt_ratio, 2),
            "equity_ratio": round(equity_ratio, 2),
            "current_ratio": data.get("current_ratio", 0),
        }

    def _calculate_health_score(self, metrics: Dict[str, float]) -> float:
        """
        计算企业健康度评分（0-100）

        评分规则：
        - 盈利能力评分（0-25分）：基于ROE和毛利率
        - 成长性评分（0-25分）：基于营收增长率（分段评分）
        - 偿债能力评分（0-25分）：基于资产负债率和流动比率
        - 毛利率评分（0-25分）：毛利率与行业基准对比

        Args:
            metrics: 各项财务指标

        Returns:
            float: 健康度评分（0-100）
        """
        scores = []

        # 1. 盈利能力评分（0-25分）
        roe = metrics.get("roe", 0)
        if roe is not None and roe > 0:
            roe_score = min(25, roe / self.BENCHMARKS["roe"] * 25)
        else:
            roe_score = 0
        scores.append(roe_score)

        # 2. 偿债能力评分（0-25分）- 结合资产负债率和流动比率
        debt_ratio = metrics.get("debt_ratio", 100)
        current_ratio = metrics.get("current_ratio", 0)

        # 资产负债率评分（0-15分）
        if debt_ratio <= self.BENCHMARKS["debt_ratio"]:
            debt_score = 15
        else:
            debt_score = max(0, 15 - (debt_ratio - self.BENCHMARKS["debt_ratio"]) / 2)

        # 流动比率评分（0-10分）
        if current_ratio is not None and current_ratio >= self.BENCHMARKS["current_ratio"]:
            current_score = 10
        elif current_ratio is not None:
            current_score = max(0, (current_ratio / self.BENCHMARKS["current_ratio"]) * 10)
        else:
            current_score = 0

        solvency_score = debt_score + current_score
        scores.append(solvency_score)

        # 3. 成长性评分（0-25分）- 使用分段评分
        revenue_growth = metrics.get("revenue_growth", 0)
        growth_score = self._calculate_growth_score(revenue_growth)
        scores.append(growth_score)

        # 4. 毛利率评分（0-25分）
        gross_margin = metrics.get("gross_margin", 0)
        if gross_margin is not None and gross_margin > 0:
            margin_score = min(25, gross_margin / self.BENCHMARKS["gross_margin"] * 25)
        else:
            margin_score = 0
        scores.append(margin_score)

        return sum(scores)

    def _calculate_growth_rate(self, current: float, previous: float) -> float:
        """
        计算增长率

        Args:
            current: 当期值
            previous: 上期值

        Returns:
            float: 增长率（百分比）
        """
        if previous is None or previous == 0 or current is None:
            return 0
        return ((current - previous) / abs(previous)) * 100

    def _calculate_growth_score(self, revenue_growth: float) -> float:
        """
        计算成长性评分（0-25分）

        使用分段评分：
        - 负增长：0分
        - 0-5%：线性增长到10分
        - 5-15%：线性增长到20分
        - 15-30%：线性增长到25分
        - >30%：25分
        """
        if revenue_growth <= 0:
            return 0
        elif revenue_growth <= 5:
            return (revenue_growth / 5) * 10
        elif revenue_growth <= 15:
            return 10 + ((revenue_growth - 5) / 10) * 10
        elif revenue_growth <= 30:
            return 20 + ((revenue_growth - 15) / 15) * 5
        else:
            return 25

    def _get_health_level(self, score: float) -> str:
        """
        根据评分获取健康等级

        使用5级评分划分：
        - 优秀：≥90分
        - 良好：≥75分
        - 中等：≥60分
        - 一般：≥45分
        - 较差：≥30分
        - 很差：<30分

        Args:
            score: 健康度评分

        Returns:
            str: 健康等级
        """
        if score >= 90:
            return "优秀"
        elif score >= 75:
            return "良好"
        elif score >= 60:
            return "中等"
        elif score >= 45:
            return "一般"
        elif score >= 30:
            return "较差"
        else:
            return "很差"

    def get_metrics_list(self, details: Dict[str, Any]) -> List[Metrics]:
        """
        将分析结果转换为指标列表

        Args:
            details: 分析详情

        Returns:
            List[Metrics]: 指标列表
        """
        metrics = []

        # 盈利能力指标
        if "profitability" in details:
            prof = details["profitability"]
            metrics.append(Metrics(
                name="净资产收益率(ROE)",
                value=prof.get("roe", 0),
                unit="%",
                benchmark=self.BENCHMARKS["roe"]
            ))
            metrics.append(Metrics(
                name="毛利率",
                value=prof.get("gross_profit_margin", 0),
                unit="%",
                benchmark=self.BENCHMARKS["gross_margin"]
            ))

        # 偿债能力指标
        if "solvency" in details:
            sol = details["solvency"]
            metrics.append(Metrics(
                name="资产负债率",
                value=sol.get("debt_ratio", 0),
                unit="%",
                benchmark=self.BENCHMARKS["debt_ratio"]
            ))
            metrics.append(Metrics(
                name="流动比率",
                value=sol.get("current_ratio", 0),
                unit="",
                benchmark=self.BENCHMARKS["current_ratio"]
            ))

        # 成长性指标
        if "growth" in details:
            gro = details["growth"]
            metrics.append(Metrics(
                name="营收增长率",
                value=gro.get("revenue_growth", 0),
                unit="%"
            ))


    def _get_company_name(self, stock_code: str) -> str:
        """
        获取公司名称

        Args:
            stock_code: 股票代码

        Returns:
            str: 公司名称
        """
        company_names = {
            "sh600054": "黄山旅游",
            "sz000888": "峨眉山A",
            "sz002059": "云南旅游",
            "sh600138": "中青旅",
            "sh601888": "中国中免",
            "sz300144": "宋城演艺",
            "sz000069": "华侨城A",
            "sh600754": "锦江酒店",
        }
        return company_names.get(stock_code, "")

