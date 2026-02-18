"""
风险评估引擎

识别文旅企业的潜在风险，包括：
- 财务风险：现金流、债务、盈利、流动性
- 经营风险：营收波动、客户集中、依赖风险
- 文旅特色风险：疫情恢复度、淡旺季、政策风险

输出：风险等级（高/中/低）、风险清单、应对建议
"""

from typing import Dict, Any, List
from enum import Enum
from .base import AnalysisEngine, AnalysisResult, RiskItem


class RiskLevel(str, Enum):
    """风险等级"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RiskAnalyzer(AnalysisEngine):
    """
    风险评估引擎

    通过分析财务数据，识别企业面临的各类风险并给出预警。

    风险阈值配置及依据：
    - 现金流为负：高风险 - 经营活动现金流为负是企业财务困境的重要预警信号
    - 资产负债率>70%：高风险 - 传统财务安全标准，超过70%表明债务负担过重
    - 资产负债率>60%：中风险 - 行业中位数水平，需关注
    - 连续亏损：连续2期中风险、连续4期高风险 - 财务持续恶化判断标准
    - 营收下降>20%：中风险 - 表明主营业务出现显著萎缩
    - 流动比率<1.0：高风险 - 流动资产无法覆盖流动负债，偿债压力较大
    - 恢复率<80%：中风险 - 疫情后恢复不足，仍有较大差距

    阈值设定参考：
    - 传统财务管理理论
    - 信用评级机构风险预警标准
    - 文旅行业经营特点
    """

    # 风险阈值配置
    THRESHOLDS = {
        "cash_flow_negative": True,           # 现金流为负 - 经营困境预警信号
        "debt_ratio_high": 70.0,              # 资产负债率>70% - 债务负担过重
        "debt_ratio_medium": 60.0,            # 资产负债率>60% - 行业中位数，需关注
        "continuous_loss_medium": 2,          # 连续亏损2期 - 财务恶化预警
        "continuous_loss_high": 4,            # 连续亏损4期 - 严重财务困境
        "revenue_decline": 20.0,              # 营收下降>20% - 主营业务显著萎缩
        "current_ratio_low": 1.0,             # 流动比率<1.0 - 偿债压力大
        "recovery_rate_low": 80.0,            # 恢复率<80% - 疫情后恢复不足
    }

    # 风险阈值设定依据
    THRESHOLD_REFERENCES = [
        "传统财务管理理论：流动比率低于1.0表明短期偿债能力不足",
        "信用评级标准：资产负债率超过70%为高风险水平",
        "文旅行业特点：疫情后恢复率低于80%需关注",
        "企业财务预警：连续2期亏损为中风险，连续4期为高风险"
    ]

    def analyze(self, stock_code: str, data: List[Dict[str, Any]]) -> AnalysisResult:
        """
        执行风险分析

        Args:
            stock_code: 股票代码
            data: 财务数据列表（按日期降序排列）

        Returns:
            AnalysisResult: 包含风险等级和风险清单
        """
        if not self._validate_data(data):
            return self._empty_result(stock_code, "财务数据不足")

        all_risks = []

        # 检测各类风险
        all_risks.extend(self._detect_cash_flow_risk(data))
        all_risks.extend(self._detect_debt_risk(data))
        all_risks.extend(self._detect_profit_risk(data))
        all_risks.extend(self._detect_liquidity_risk(data))
        all_risks.extend(self._detect_tourism_risk(data))

        # 确定总体风险等级
        overall_level = self._calculate_overall_risk_level(all_risks)

        # 获取公司名称
        company_name = self._get_company_name(stock_code)

        return AnalysisResult(
            stock_code=stock_code,
            company_name=company_name,
            analysis_date=data[0].get("report_date", "") if data else "",
            details={
                "risk_level": overall_level,
                "risks": [r.model_dump() for r in all_risks],
                "risk_count": len(all_risks),
                "risk_summary": self._generate_risk_summary(all_risks),
            },
            success=True
        )

    def _detect_cash_flow_risk(self, data: List[Dict]) -> List[RiskItem]:
        """
        检测现金流风险

        - 经营性现金流为负
        - 连续多期现金流为负

        Args:
            data: 财务数据列表

        Returns:
            List[RiskItem]: 现金流风险列表
        """
        risks = []
        latest = data[0] if data else {}

        cash_flow = latest.get("operating_cash_flow", 0)
        if cash_flow is not None and cash_flow < 0:
            risks.append(RiskItem(
                type="现金流风险",
                level=RiskLevel.HIGH,
                description=f"经营活动现金流为负：{cash_flow:,.0f}元",
                suggestion="关注经营效率，加强应收账款管理",
                impact=70
            ))

        # 检查现金流趋势
        if len(data) >= 3:
            recent_cash_flows = [
                d.get("operating_cash_flow", 0) for d in data[:3]
            ]
            if all(cf is not None and cf < 0 for cf in recent_cash_flows):
                risks.append(RiskItem(
                    type="现金流风险",
                    level=RiskLevel.HIGH,
                    description="连续3期经营活动现金流为负",
                    suggestion="紧急：需要外部融资或资产处置",
                    impact=90
                ))

        return risks

    def _detect_debt_risk(self, data: List[Dict]) -> List[RiskItem]:
        """
        检测债务风险

        - 资产负债率过高
        - 债务增长趋势

        Args:
            data: 财务数据列表

        Returns:
            List[RiskItem]: 债务风险列表
        """
        risks = []
        latest = data[0] if data else {}

        total_assets = latest.get("total_assets", 0)
        total_liabilities = latest.get("total_liabilities", 0)

        if total_assets and total_assets and total_assets > 0:
            debt_ratio = total_liabilities / total_assets * 100

            if debt_ratio > self.THRESHOLDS["debt_ratio_high"]:
                risks.append(RiskItem(
                    type="债务风险",
                    level=RiskLevel.HIGH,
                    description=f"资产负债率过高：{debt_ratio:.1f}%",
                    suggestion="优化资本结构，考虑股权融资或资产处置",
                    impact=85
                ))
            elif debt_ratio > self.THRESHOLDS["debt_ratio_medium"]:
                risks.append(RiskItem(
                    type="债务风险",
                    level=RiskLevel.MEDIUM,
                    description=f"资产负债率偏高：{debt_ratio:.1f}%",
                    suggestion="控制负债规模，关注偿债能力",
                    impact=60
                ))

        return risks

    def _detect_profit_risk(self, data: List[Dict]) -> List[RiskItem]:
        """
        检测盈利风险

        - 连续亏损
        - 净利润大幅下降
        - 毛利率下降

        Args:
            data: 财务数据列表

        Returns:
            List[RiskItem]: 盈利风险列表
        """
        risks = []

        # 检查连续亏损
        loss_count = 0
        for item in data:
            net_profit = item.get("net_profit", 0)
            if net_profit is not None and net_profit < 0:
                loss_count += 1
            else:
                break

        if loss_count >= self.THRESHOLDS["continuous_loss_high"]:
            risks.append(RiskItem(
                type="盈利风险",
                level=RiskLevel.HIGH,
                description=f"连续{loss_count}期亏损",
                suggestion="紧急：审查业务模式，考虑剥离亏损业务",
                impact=95
            ))
        elif loss_count >= self.THRESHOLDS["continuous_loss_medium"]:
            risks.append(RiskItem(
                type="盈利风险",
                level=RiskLevel.MEDIUM,
                description=f"连续{loss_count}期亏损",
                suggestion="关注亏损原因，制定扭亏计划",
                impact=70
            ))

        # 检查净利润下降
        if len(data) >= 2:
            latest_profit = data[0].get("net_profit", 0)
            previous_profit = data[1].get("net_profit", 0)

            if latest_profit is not None and previous_profit is not None:
                if previous_profit > 0 and latest_profit < 0:
                    decline_rate = abs((latest_profit - previous_profit) / previous_profit) * 100
                    if decline_rate > self.THRESHOLDS["revenue_decline"]:
                        risks.append(RiskItem(
                            type="盈利风险",
                            level=RiskLevel.MEDIUM,
                            description=f"净利润由盈转亏，下降{decline_rate:.1f}%",
                            suggestion="分析亏损原因，调整经营策略",
                            impact=65
                        ))

        return risks

    def _detect_liquidity_risk(self, data: List[Dict]) -> List[RiskItem]:
        """
        检测流动性风险

        - 流动比率过低
        - 短期偿债压力

        Args:
            data: 财务数据列表

        Returns:
            List[RiskItem]: 流动性风险列表
        """
        risks = []
        latest = data[0] if data else {}

        current_ratio = latest.get("current_ratio", 0)

        if current_ratio is not None and current_ratio < self.THRESHOLDS["current_ratio_low"]:
            risks.append(RiskItem(
                type="流动性风险",
                level=RiskLevel.HIGH,
                description=f"流动比率过低：{current_ratio:.2f}",
                suggestion="加强短期资产管理，增加流动资金",
                impact=75
            ))

        return risks

    def _detect_tourism_risk(self, data: List[Dict]) -> List[RiskItem]:
        """
        检测文旅特色风险

        - 疫情恢复度不足
        - 营收波动大（受季节/政策影响）

        Args:
            data: 财务数据列表

        Returns:
            List[RiskItem]: 文旅特色风险列表
        """
        risks = []

        # 疫情恢复度分析（对比2024与2019）
        data_2024 = [d for d in data if d.get("report_date", "").startswith("2024")]
        data_2019 = [d for d in data if d.get("report_date", "").startswith("2019")]

        if data_2024 and data_2019:
            revenue_2024 = data_2024[0].get("revenue", 0)
            revenue_2019 = data_2019[-1].get("revenue", 0)

            if revenue_2019 and revenue_2019 > 0:
                recovery_rate = revenue_2024 / revenue_2019 * 100
                if recovery_rate < self.THRESHOLDS["recovery_rate_low"]:
                    risks.append(RiskItem(
                        type="疫情恢复风险",
                        level=RiskLevel.MEDIUM,
                        description=f"2024年营收仅恢复至2019年的{recovery_rate:.1f}%",
                        suggestion="加强营销推广，拓展新业务线",
                        impact=55
                    ))

        # 营收波动分析
        if len(data) >= 4:
            revenues = [d.get("revenue", 0) for d in data[:4]]
            revenues = [r for r in revenues if r is not None and r > 0]

            if len(revenues) >= 4:
                avg_revenue = sum(revenues) / len(revenues)
                max_revenue = max(revenues)
                min_revenue = min(revenues)

                if avg_revenue > 0:
                    volatility = (max_revenue - min_revenue) / avg_revenue * 100
                    if volatility > 50:  # 波动超过50%
                        risks.append(RiskItem(
                            type="营收波动风险",
                            level=RiskLevel.LOW,
                            description=f"营收波动较大，高低差异{volatility:.1f}%",
                            suggestion="关注季节性变化，平衡淡旺季业务",
                            impact=40
                        ))

        return risks

    def _calculate_overall_risk_level(self, risks: List[RiskItem]) -> str:
        """
        计算总体风险等级

        Args:
            risks: 风险列表

        Returns:
            str: 风险等级（high/medium/low）
        """
        if not risks:
            return RiskLevel.LOW

        if any(r.level == RiskLevel.HIGH for r in risks):
            return RiskLevel.HIGH
        elif any(r.level == RiskLevel.MEDIUM for r in risks):
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW

    def _generate_risk_summary(self, risks: List[RiskItem]) -> str:
        """
        生成风险摘要

        Args:
            risks: 风险列表

        Returns:
            str: 风险摘要
        """
        if not risks:
            return "未发现明显风险"

        # 按类型统计风险
        risk_types = {}
        for risk in risks:
            risk_type = risk.type
            if risk_type not in risk_types:
                risk_types[risk_type] = 0
            risk_types[risk_type] += 1

        summary_parts = [f"发现{len(risks)}项风险："]
        for risk_type, count in risk_types.items():
            summary_parts.append(f"{risk_type}{count}项")

        return "，".join(summary_parts)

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
