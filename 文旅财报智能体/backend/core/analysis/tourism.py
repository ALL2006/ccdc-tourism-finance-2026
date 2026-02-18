"""
文旅特色分析引擎

针对文旅行业的特色分析，包括：
- 疫情恢复度：2024年vs 2019年营收对比
- 淡旺季波动：季度收入波动系数
- 客单价变化：人均消费趋势（需要额外数据）
- 政策敏感度：政策发布前后业绩变化（需要额外数据）

输出：恢复率、波动系数、文旅特色评分
"""

from typing import Dict, Any, List
from .base import AnalysisEngine, AnalysisResult

# 尝试多种导入路径
try:
    from backend.data.repository.finance_repo import FinanceRepository
except ImportError:
    try:
        from data.repository.finance_repo import FinanceRepository
    except ImportError:
        FinanceRepository = None


class TourismAnalyzer(AnalysisEngine):
    """
    文旅特色分析引擎

    针对文旅行业特点，分析企业的恢复情况和经营波动。

    分析维度：
    1. 疫情恢复度：对比2024年与2019年营收，评估恢复程度
    2. 营收波动：分析营收的季节性和年度波动
    3. 增长趋势：多年营收增长趋势分析
    """

    # 文旅行业基准值
    BENCHMARKS = {
        "recovery_rate_excellent": 120.0,  # 恢复率>120%为优秀
        "recovery_rate_good": 100.0,       # 恢复率>100%为良好
        "recovery_rate_acceptable": 80.0,  # 恢复率>80%为可接受
        "volatility_low": 20.0,            # 波动<20%为低
        "volatility_medium": 40.0,          # 波动<40%为中
    }

    def analyze(self, stock_code: str, data: List[Dict[str, Any]]) -> AnalysisResult:
        """
        执行文旅特色分析

        Args:
            stock_code: 股票代码
            data: 财务数据列表（按日期降序排列）

        Returns:
            AnalysisResult: 包含恢复度、波动分析等
        """
        if not self._validate_data(data):
            return self._empty_result(stock_code, "财务数据不足")

        # 计算各维度指标
        recovery = self._calculate_recovery_rate(data)
        volatility = self._calculate_volatility(data)
        trend = self._calculate_trend(data)

        # 计算文旅特色评分
        tourism_score = self._calculate_tourism_score(recovery, volatility, trend)

        # 获取公司名称
        company_name = self._get_company_name(stock_code)

        return AnalysisResult(
            stock_code=stock_code,
            company_name=company_name,
            analysis_date=data[0].get("report_date", "") if data else "",
            details={
                "tourism_score": round(tourism_score, 1),
                "recovery": recovery,
                "volatility": volatility,
                "trend": trend,
            },
            success=True
        )

    def _calculate_recovery_rate(self, data: List[Dict]) -> Dict[str, Any]:
        """
        计算疫情恢复度

        对比2024年与2019年营收，评估恢复程度。

        Args:
            data: 财务数据列表

        Returns:
            Dict: 包含恢复率、基准营收、当前营收
        """
        # 获取2019年基准数据
        data_2019 = [d for d in data if d.get("report_date", "").startswith("2019")]
        if not data_2019:
            return {"recovery_rate": 0, "status": "无基准数据", "base_revenue": 0, "current_revenue": 0}

        revenue_2019 = data_2019[-1].get("revenue", 0)
        if not revenue_2019 or revenue_2019 <= 0:
            return {"recovery_rate": 0, "status": "基准数据无效", "base_revenue": 0, "current_revenue": 0}

        # 获取最新数据
        latest = data[0]
        revenue_latest = latest.get("revenue", 0)

        # 计算恢复率
        recovery_rate = (revenue_latest / revenue_2019 * 100) if revenue_latest else 0

        # 判断恢复状态
        if recovery_rate >= self.BENCHMARKS["recovery_rate_excellent"]:
            status = "优秀（超过疫情前水平）"
        elif recovery_rate >= self.BENCHMARKS["recovery_rate_good"]:
            status = "良好（恢复至疫情前水平）"
        elif recovery_rate >= self.BENCHMARKS["recovery_rate_acceptable"]:
            status = "可接受（接近恢复）"
        else:
            status = "恢复缓慢"

        return {
            "recovery_rate": round(recovery_rate, 2),
            "status": status,
            "base_revenue": revenue_2019,
            "current_revenue": revenue_latest,
            "revenue_gap": revenue_latest - revenue_2019,
        }

    def _calculate_volatility(self, data: List[Dict]) -> Dict[str, Any]:
        """
        计算营收波动

        分析营收的年度波动程度。

        Args:
            data: 财务数据列表

        Returns:
            Dict: 包含波动系数、最高/最低营收
        """
        if len(data) < 3:
            return {"volatility": 0, "status": "数据不足"}

        # 获取最近几年的营收数据
        revenues = []
        for item in data[:min(6, len(data))]:  # 最多取6年
            revenue = item.get("revenue", 0)
            if revenue is not None and revenue > 0:
                revenues.append(revenue)

        if len(revenues) < 3:
            return {"volatility": 0, "status": "有效数据不足"}

        avg_revenue = sum(revenues) / len(revenues)
        max_revenue = max(revenues)
        min_revenue = min(revenues)

        # 计算波动系数（标准差/均值）
        variance = sum((r - avg_revenue) ** 2 for r in revenues) / len(revenues)
        std_dev = variance ** 0.5
        volatility = (std_dev / avg_revenue * 100) if avg_revenue > 0 else 0

        # 判断波动等级
        if volatility <= self.BENCHMARKS["volatility_low"]:
            status = "经营稳定"
        elif volatility <= self.BENCHMARKS["volatility_medium"]:
            status = "波动适中"
        else:
            status = "波动较大"

        return {
            "volatility": round(volatility, 2),
            "status": status,
            "max_revenue": max_revenue,
            "min_revenue": min_revenue,
            "avg_revenue": round(avg_revenue, 2),
            "revenue_range": max_revenue - min_revenue,
        }

    def _calculate_trend(self, data: List[Dict]) -> Dict[str, Any]:
        """
        计算增长趋势

        分析多年营收增长趋势。

        Args:
            data: 财务数据列表

        Returns:
            Dict: 包含趋势方向、复合增长率等
        """
        if len(data) < 3:
            return {"trend": "数据不足", "cagr": 0}

        # 获取最近3-5年的营收数据
        revenues = []
        years = 0
        for item in data[:min(5, len(data))]:
            revenue = item.get("revenue", 0)
            if revenue is not None and revenue > 0:
                revenues.append(revenue)
                years += 1

        if len(revenues) < 3:
            return {"trend": "数据不足", "cagr": 0}

        # 计算复合年均增长率(CAGR)
        first_revenue = revenues[-1]
        last_revenue = revenues[0]

        cagr = ((last_revenue / first_revenue) ** (1 / (years - 1)) - 1) * 100 if first_revenue > 0 else 0

        # 判断趋势
        if cagr > 15:
            trend = "高速增长"
        elif cagr > 5:
            trend = "稳步增长"
        elif cagr > -5:
            trend = "基本平稳"
        elif cagr > -15:
            trend = "缓慢下降"
        else:
            trend = "快速下降"

        # 计算最近一期增长
        if len(data) >= 2:
            latest_growth = self._calculate_growth_rate(
                data[0].get("revenue"),
                data[1].get("revenue")
            )
        else:
            latest_growth = 0

        return {
            "trend": trend,
            "cagr": round(cagr, 2),
            "latest_growth": round(latest_growth, 2),
            "years_analyzed": years,
        }

    def _calculate_tourism_score(
        self,
        recovery: Dict[str, Any],
        volatility: Dict[str, Any],
        trend: Dict[str, Any]
    ) -> float:
        """
        计算文旅特色评分（0-100）

        评分构成：
        - 恢复度（40分）：恢复率越高分越高
        - 稳定性（30分）：波动越小分越高
        - 趋势（30分）：增长趋势越好分越高

        Args:
            recovery: 恢复度分析结果
            volatility: 波动分析结果
            trend: 趋势分析结果

        Returns:
            float: 文旅特色评分（0-100）
        """
        scores = []

        # 1. 恢复度评分（0-40分）
        recovery_rate = recovery.get("recovery_rate", 0)
        if recovery_rate >= self.BENCHMARKS["recovery_rate_excellent"]:
            recovery_score = 40
        elif recovery_rate >= self.BENCHMARKS["recovery_rate_good"]:
            recovery_score = 35
        elif recovery_rate >= self.BENCHMARKS["recovery_rate_acceptable"]:
            recovery_score = 25
        else:
            recovery_score = max(0, recovery_rate / 2)  # 最低得分
        scores.append(recovery_score)

        # 2. 稳定性评分（0-30分）
        vol = volatility.get("volatility", 100)
        if vol <= self.BENCHMARKS["volatility_low"]:
            stability_score = 30
        elif vol <= self.BENCHMARKS["volatility_medium"]:
            stability_score = 20
        else:
            stability_score = max(0, 30 - vol / 2)
        scores.append(stability_score)

        # 3. 趋势评分（0-30分）
        cagr = trend.get("cagr", 0)
        if cagr > 15:
            trend_score = 30
        elif cagr > 5:
            trend_score = 25
        elif cagr > -5:
            trend_score = 15
        elif cagr > -15:
            trend_score = 10
        else:
            trend_score = 5
        scores.append(trend_score)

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

    def _get_company_name(self, stock_code: str) -> str:
        """
        获取公司名称

        Args:
            stock_code: 股票代码

        Returns:
            str: 公司名称
        """
        try:
            repo = FinanceRepository()
            company_info = repo.get_company_info(stock_code)
            return company_info["company_name"] if company_info else ""
        except Exception:
            # 如果查询失败，返回空字符串
            return ""

    def get_seasonal_analysis(self, stock_code: str) -> Dict[str, Any]:
        """
        获取淡旺季分析

        基于季度财务数据分析企业的季节性经营特征。

        Args:
            stock_code: 股票代码

        Returns:
            Dict: 淡旺季分析结果，包括：
                - 各季度平均营收
                - 季度营收占比
                - 淡旺季判断
                - 波动系数
        """
        try:
            repo = FinanceRepository()
            # 获取最近4年的季度数据
            quarterly_data = repo.get_quarterly_data(stock_code, years=4)

            if not quarterly_data:
                return {
                    "note": "暂无季度数据",
                    "suggestion": "需要运行数据获取脚本：python scripts/fetch_extended_data.py --auto"
                }

            # 按季度分组统计
            quarterly_revenue = {1: [], 2: [], 3: [], 4: []}

            for record in quarterly_data:
                quarter = record.get("quarter")
                revenue = record.get("revenue")
                if quarter and revenue is not None and revenue > 0:
                    quarterly_revenue[quarter].append(revenue)

            # 计算各季度平均营收
            quarterly_avg = {}
            for q in range(1, 5):
                revenues = quarterly_revenue[q]
                quarterly_avg[q] = sum(revenues) / len(revenues) if revenues else 0

            total_avg = sum(quarterly_avg.values())

            if total_avg == 0:
                return {
                    "note": "季度数据不足以分析",
                    "suggestion": "需要更多有效季度数据"
                }

            # 计算各季度占比
            quarterly_ratio = {
                q: round(avg / total_avg * 100, 2) if total_avg > 0 else 0
                for q, avg in quarterly_avg.items()
            }

            # 判断淡旺季
            max_ratio = max(quarterly_ratio.values())
            min_ratio = min(quarterly_ratio.values())

            peak_quarters = [q for q, ratio in quarterly_ratio.items() if ratio == max_ratio]
            off_quarters = [q for q, ratio in quarterly_ratio.items() if ratio == min_ratio]

            # 计算波动系数（标准差/均值）
            avg_values = list(quarterly_avg.values())
            mean_revenue = sum(avg_values) / len(avg_values) if avg_values else 0
            variance = sum((v - mean_revenue) ** 2 for v in avg_values) / len(avg_values) if avg_values else 0
            std_dev = variance ** 0.5
            volatility_coefficient = (std_dev / mean_revenue * 100) if mean_revenue > 0 else 0

            # 判断季节性特征
            if max_ratio / min_ratio > 1.5:
                seasonality = "显著季节性"
            elif max_ratio / min_ratio > 1.2:
                seasonality = "明显季节性"
            else:
                seasonality = "季节性不明显"

            return {
                "seasonality": seasonality,
                "quarterly_avg": {
                    f"Q{q}": round(avg, 2) for q, avg in quarterly_avg.items()
                },
                "quarterly_ratio": {
                    f"Q{q}": ratio for q, ratio in quarterly_ratio.items()
                },
                "peak_quarter": f"Q{peak_quarters[0]}" if peak_quarters else "",
                "off_quarter": f"Q{off_quarters[0]}" if off_quarters else "",
                "volatility_coefficient": round(volatility_coefficient, 2),
                "data_points": sum(len(revenues) for revenues in quarterly_revenue.values())
            }

        except Exception as e:
            return {
                "note": f"分析失败: {str(e)}",
                "suggestion": "请检查季度数据是否完整"
            }
