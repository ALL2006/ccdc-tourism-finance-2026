"""
ESG分析引擎

对文旅企业进行环境(Environment)、社会(Social)、治理(Governance)三个维度的评分分析。

评分体系：
- ESG总分 = E(35%) + S(35%) + G(30%)
- 等级划分：AAA(80+)、AA(60-79)、A(40-59)、BBB(20-39)、BB(<20)

数据来源：
- 生态环境部：环保处罚记录
- 人社部：社保缴纳数据
- 交易所：董监高信息
- 企业社会责任报告：PDF解析

权威参考：
- 商道融绿：中国上市公司ESG评级体系
- 嘉实ESG：A股ESG评级方法论
- 中证ESG：中证ESG评价方法
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import sqlite3
from .base import AnalysisEngine, AnalysisResult, Metrics, RiskItem


class ESGResult(AnalysisResult):
    """ESG分析结果模型"""

    # ESG总分和等级
    esg_score: float = 0.0          # ESG总分 (0-100)
    esg_rating: str = ""            # ESG等级 (AAA/AA/A/BBB/BB)
    esg_level: str = ""             # ESG等级描述

    # 三个维度评分
    environmental_score: float = 0.0  # 环境维度评分 (0-100)
    social_score: float = 0.0         # 社会维度评分 (0-100)
    governance_score: float = 0.0      # 治理维度评分 (0-100)

    # 行业对比
    industry_percentile: float = 0.0  # 行业分位 (0-100)
    industry_rank: Optional[int] = None    # 行业排名

    # 详细指标
    environmental_metrics: Dict[str, Any] = {}
    social_metrics: Dict[str, Any] = {}
    governance_metrics: Dict[str, Any] = {}

    # 风险识别
    risks: List[Dict[str, Any]] = []

    class Config:
        json_schema_extra = {
            "example": {
                "stock_code": "sh600054",
                "company_name": "黄山旅游",
                "analysis_date": "2024-12-31",
                "esg_score": 68.5,
                "esg_rating": "A",
                "environmental_score": 62.0,
                "social_score": 71.0,
                "governance_score": 72.0,
                "industry_percentile": 65.0,
                "success": True
            }
        }


class ESGAnalyzer(AnalysisEngine):
    """
    ESG分析引擎

    通过分析ESG数据，计算企业的环境、社会、治理三个维度的评分，
    并给出综合ESG评级和行业对比。

    评分权重：
    - 环境(E): 35%
    - 社会(S): 35%
    - 治理(G): 30%
    """

    # 评分权重
    WEIGHTS = {
        "environmental": 0.35,
        "social": 0.35,
        "governance": 0.30
    }

    # 等级划分标准
    RATING_THRESHOLDS = {
        "AAA": 80,
        "AA": 60,
        "A": 40,
        "BBB": 20,
        "BB": 0
    }

    # 各维度评分标准
    SCORE_THRESHOLDS = {
        "excellent": 80,    # 优秀
        "good": 60,         # 良好
        "fair": 40,         # 一般
        "weak": 20,         # 较弱
        "poor": 0           # 差
    }

    # 数据来源说明
    DATA_SOURCES = [
        "生态环境部：环保处罚记录",
        "人社部：社保缴纳数据",
        "交易所：董监高信息",
        "企业社会责任报告（CSR报告）",
        "年度报告"
    ]

    # 真实数据源说明
    REAL_DATA_SOURCES = [
        "生态环境部：环保处罚记录（真实数据采集）",
        "国家知识产权局：绿色专利数据（真实数据采集）",
        "企业CSR报告/ESG报告：碳排放、环保投资（真实数据采集）",
        "东方财富ESG数据：ESG评级和指标（备选数据源）",
        "交易所年报：员工人数、培训时长、董事会信息（真实数据采集）"
    ]

    def __init__(self, db_path: str = "data/database/tourism_finance.db",
                 use_real_collector: bool = True):
        """
        初始化ESG分析器

        Args:
            db_path: 数据库文件路径
            use_real_collector: 是否使用真实数据采集器（默认启用）
        """
        self.db_path = db_path
        self.use_real_collector = use_real_collector

        # 延迟导入真实数据采集器（避免循环导入）
        self._real_collector = None

    def analyze(self, stock_code: str, data: Optional[List[Dict[str, Any]]] = None,
              year: Optional[int] = None) -> ESGResult:
        """
        执行ESG分析

        Args:
            stock_code: 股票代码
            data: ESG数据列表（可选，如果为None则从数据库查询）
            year: 分析年份（可选，默认最新年度）

        Returns:
            ESGResult: ESG分析结果
        """
        # 如果启用了真实数据采集器且没有提供数据，先采集数据
        if self.use_real_collector and data is None:
            data = self._fetch_with_real_collector(stock_code, year)
            # 采集后从数据库重新获取以确保数据一致性
            data = self._fetch_esg_data(stock_code, year)

        # 如果没有提供数据，从数据库查询
        if data is None:
            data = self._fetch_esg_data(stock_code, year)

        if not self._validate_data(data):
            return self._empty_result(stock_code, "ESG数据不足")

        latest = data[0] if data else {}
        analysis_year = latest.get("year", datetime.now().year)

        # 计算各维度评分
        environmental = self._calculate_environmental_score(latest)
        social = self._calculate_social_score(latest)
        governance = self._calculate_governance_score(latest)

        # 从字典中提取score值用于计算总分
        environmental_score = environmental.get("score", 0)
        social_score = social.get("score", 0)
        governance_score = governance.get("score", 0)

        # 计算ESG总分
        esg_score = self._calculate_esg_total(environmental_score, social_score, governance_score)

        # 获取ESG等级
        esg_rating = self._get_esg_rating(esg_score)

        # 获取行业对比数据
        industry_comparison = self._get_industry_comparison(stock_code, analysis_year, esg_score)

        # 识别ESG风险
        risks = self._identify_esg_risks(latest, environmental_score, social_score, governance_score)

        # 获取公司名称
        company_name = self._get_company_name(stock_code)

        return ESGResult(
            stock_code=stock_code,
            company_name=company_name,
            analysis_date=f"{analysis_year}-12-31",
            details={},
            success=True,
            # ESG总分和等级
            esg_score=round(esg_score, 1),
            esg_rating=esg_rating,
            esg_level=self._get_rating_description(esg_rating),
            # 三维度评分
            environmental_score=round(environmental_score, 1),
            social_score=round(social_score, 1),
            governance_score=round(governance_score, 1),
            # 行业对比
            industry_percentile=round(industry_comparison.get("percentile", 0), 1),
            industry_rank=industry_comparison.get("rank"),
            # 详细指标
            environmental_metrics=environmental.get("metrics", {}),
            social_metrics=social.get("metrics", {}),
            governance_metrics=governance.get("metrics", {}),
            # 风险
            risks=risks
        )

    def _calculate_esg_total(self, environmental: float, social: float,
                             governance: float) -> float:
        """
        计算ESG总分

        公式：ESG总分 = E(35%) + S(35%) + G(30%)

        Args:
            environmental: 环境维度评分
            social: 社会维度评分
            governance: 治理维度评分

        Returns:
            float: ESG总分 (0-100)
        """
        return (
            environmental * self.WEIGHTS["environmental"] +
            social * self.WEIGHTS["social"] +
            governance * self.WEIGHTS["governance"]
        )

    def _get_esg_rating(self, esg_score: float) -> str:
        """
        根据ESG总分获取等级

        Args:
            esg_score: ESG总分

        Returns:
            str: ESG等级 (AAA/AA/A/BBB/BB)
        """
        if esg_score >= self.RATING_THRESHOLDS["AAA"]:
            return "AAA"
        elif esg_score >= self.RATING_THRESHOLDS["AA"]:
            return "AA"
        elif esg_score >= self.RATING_THRESHOLDS["A"]:
            return "A"
        elif esg_score >= self.RATING_THRESHOLDS["BBB"]:
            return "BBB"
        else:
            return "BB"

    def _get_rating_description(self, rating: str) -> str:
        """
        获取ESG等级描述

        Args:
            rating: ESG等级

        Returns:
            str: 等级描述
        """
        descriptions = {
            "AAA": "优秀 - 行业领先",
            "AA": "良好 - 高于行业平均",
            "A": "一般 - 接近行业平均",
            "BBB": "较弱 - 低于行业平均",
            "BB": "差 - 需要改进"
        }
        return descriptions.get(rating, "")

    def _fetch_with_real_collector(self, stock_code: str,
                                  year: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        使用真实数据采集器获取ESG数据

        Args:
            stock_code: 股票代码
            year: 年份（可选，默认当前年）

        Returns:
            List[Dict]: ESG数据列表
        """
        if self._real_collector is None:
            try:
                from data.collectors.esg_real_collector import RealESGCollector
                self._real_collector = RealESGCollector(self.db_path)
            except ImportError:
                # 真实采集器不可用，跳过
                self._real_collector = False

        if year is None:
            year = datetime.now().year

        # 如果真实采集器不可用，降级到数据库查询
        if not self._real_collector:
            return self._fetch_from_database(stock_code, year)

        try:
            # 使用真实数据采集器采集数据
            esg_data = self._real_collector.collect_all_dimensions(stock_code, year)
            return [esg_data]
        except Exception as e:
            print(f"真实数据采集失败: {e}")
            return self._fetch_from_database(stock_code, year)

    def _fetch_from_database(self, stock_code: str, year: int) -> List[Dict[str, Any]]:
        """
        从数据库获取ESG数据

        Args:
            stock_code: 股票代码
            year: 年份

        Returns:
            List[Dict]: ESG数据列表
        """
        try:
            # 直接查询数据库获取ESG数据
            import sqlite3
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT stock_code, year, e_score, s_score, g_score, esg_score,
                       esg_rating, esg_level, industry_percentile
                FROM esg_data
                WHERE stock_code = ? AND year = ?
            """, (stock_code, year))
            row = cursor.fetchone()
            conn.close()

            if row:
                return [{
                    'stock_code': row[0],
                    'year': row[1],
                    'e_score': row[2],
                    's_score': row[3],
                    'g_score': row[4],
                    'esg_score': row[5],
                    'esg_rating': row[6],
                    'esg_level': row[7],
                    'industry_percentile': row[8],
                }]
            return []
        except Exception as e:
            print(f"数据库查询失败: {e}")
            return []

    def _calculate_environmental_score(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算环境维度评分 (0-100)

        评估指标：
        - 碳排放量：越低越好
        - 环保投资：越高越好
        - 环保处罚：次数越少越好
        - 绿色专利：数量越多越好
        - 可再生能源占比：越高越好

        Args:
            data: ESG数据

        Returns:
            Dict: 包含score和metrics的字典
        """
        metrics = {}
        score = 0
        max_score = 100

        # 1. 碳排放评分 (20分)
        carbon_emissions = data.get("carbon_emissions", 0)
        if carbon_emissions == 0:
            carbon_score = 20  # 无排放或披露
        elif carbon_emissions < 1000:
            carbon_score = 15
        elif carbon_emissions < 5000:
            carbon_score = 10
        else:
            carbon_score = 5
        metrics["carbon_emissions"] = Metrics(
            name="碳排放量",
            value=carbon_emissions,
            unit="吨",
            score=carbon_score
        )
        score += carbon_score

        # 2. 环保投资评分 (25分)
        env_investment = data.get("environmental_investment", 0)
        if env_investment >= 1000:
            investment_score = 25
        elif env_investment >= 500:
            investment_score = 20
        elif env_investment >= 100:
            investment_score = 15
        elif env_investment > 0:
            investment_score = 10
        else:
            investment_score = 0
        metrics["environmental_investment"] = Metrics(
            name="环保投资额",
            value=env_investment,
            unit="万元",
            score=investment_score
        )
        score += investment_score

        # 3. 环保处罚评分 (20分) - 惩罚项
        penalty_count = data.get("penalty_count", 0)
        penalty_score = max(0, 20 - penalty_count * 10)
        metrics["penalty_count"] = Metrics(
            name="环保处罚次数",
            value=penalty_count,
            unit="次",
            score=penalty_score
        )
        score += penalty_score

        # 4. 绿色专利评分 (20分)
        green_patents = data.get("green_patents", 0)
        patent_score = min(20, green_patents * 2)
        metrics["green_patents"] = Metrics(
            name="绿色专利数",
            value=green_patents,
            unit="项",
            score=patent_score
        )
        score += patent_score

        # 5. 可再生能源占比 (15分)
        renewable_ratio = data.get("renewable_energy_ratio", 0)
        energy_score = min(15, renewable_ratio * 0.15)
        metrics["renewable_energy_ratio"] = Metrics(
            name="可再生能源占比",
            value=renewable_ratio,
            unit="%",
            score=energy_score
        )
        score += energy_score

        return {"score": score, "metrics": {k: v.dict() for k, v in metrics.items()}}

    def _calculate_social_score(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算社会维度评分 (0-100)

        评估指标：
        - 社保缴纳率：越高越好
        - 员工培训时长：越高越好
        - 性别多样性：越均衡越好
        - 社区投资：越多越好
        - 客户满意度：越高越好

        Args:
            data: ESG数据

        Returns:
            Dict: 包含score和metrics的字典
        """
        metrics = {}
        score = 0

        # 1. 社保缴纳率 (25分)
        social_security_ratio = data.get("social_security_ratio", 0)
        security_score = min(25, social_security_ratio * 0.25)
        metrics["social_security_ratio"] = Metrics(
            name="社保缴纳率",
            value=social_security_ratio,
            unit="%",
            score=security_score
        )
        score += security_score

        # 2. 员工培训时长 (20分)
        training_hours = data.get("employee_training_hours", 0)
        if training_hours >= 40:
            training_score = 20
        elif training_hours >= 20:
            training_score = 15
        elif training_hours >= 10:
            training_score = 10
        else:
            training_score = 5
        metrics["employee_training_hours"] = Metrics(
            name="员工培训时长",
            value=training_hours,
            unit="小时/年",
            score=training_score
        )
        score += training_score

        # 3. 性别多样性 (20分)
        gender_diversity = data.get("gender_diversity", 0)
        diversity_score = min(20, gender_diversity * 0.2)
        metrics["gender_diversity"] = Metrics(
            name="性别多样性",
            value=gender_diversity,
            unit="%",
            score=diversity_score
        )
        score += diversity_score

        # 4. 社区投资 (20分)
        community_investment = data.get("community_investment", 0)
        if community_investment >= 500:
            investment_score = 20
        elif community_investment >= 100:
            investment_score = 15
        elif community_investment > 0:
            investment_score = 10
        else:
            investment_score = 0
        metrics["community_investment"] = Metrics(
            name="社区投资额",
            value=community_investment,
            unit="万元",
            score=investment_score
        )
        score += investment_score

        # 5. 客户满意度 (15分)
        customer_satisfaction = data.get("customer_satisfaction", 0)
        satisfaction_score = min(15, customer_satisfaction * 0.15)
        metrics["customer_satisfaction"] = Metrics(
            name="客户满意度",
            value=customer_satisfaction,
            unit="分",
            score=satisfaction_score
        )
        score += satisfaction_score

        return {"score": score, "metrics": {k: v.dict() for k, v in metrics.items()}}

    def _calculate_governance_score(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算治理维度评分 (0-100)

        评估指标：
        - 独立董事占比：越高越好
        - 董事会规模：适中为好
        - 关联交易：越少越好
        - 审计意见：标准无保留为最好
        - 高管离职率：越低越好

        Args:
            data: ESG数据

        Returns:
            Dict: 包含score和metrics的字典
        """
        metrics = {}
        score = 0

        # 1. 独立董事占比 (30分)
        independent_directors = data.get("independent_directors", 0)
        board_size = data.get("board_size", 9)
        if board_size > 0:
            independent_ratio = (independent_directors / board_size) * 100
        else:
            independent_ratio = 0

        if independent_ratio >= 40:
            independent_score = 30
        elif independent_ratio >= 33:
            independent_score = 25
        elif independent_ratio >= 25:
            independent_score = 20
        else:
            independent_score = 10
        metrics["independent_directors"] = Metrics(
            name="独立董事占比",
            value=round(independent_ratio, 1),
            unit="%",
            score=independent_score
        )
        score += independent_score

        # 2. 董事会规模 (20分) - 适中为好
        if 7 <= board_size <= 11:
            board_score = 20
        elif 5 <= board_size < 7 or 11 < board_size <= 13:
            board_score = 15
        else:
            board_score = 10
        metrics["board_size"] = Metrics(
            name="董事会规模",
            value=board_size,
            unit="人",
            score=board_score
        )
        score += board_score

        # 3. 关联交易评分 (20分) - 惩罚项
        related_transactions = data.get("related_transactions", 0)
        if related_transactions == 0:
            transaction_score = 20
        elif related_transactions < 100:
            transaction_score = 15
        elif related_transactions < 500:
            transaction_score = 10
        else:
            transaction_score = 5
        metrics["related_transactions"] = Metrics(
            name="关联交易金额",
            value=related_transactions,
            unit="万元",
            score=transaction_score
        )
        score += transaction_score

        # 4. 审计意见 (20分)
        audit_opinion = data.get("audit_opinion", "")
        if "标准无保留" in audit_opinion or not audit_opinion:
            audit_score = 20
        elif "无保留" in audit_opinion:
            audit_score = 15
        elif "保留" in audit_opinion:
            audit_score = 5
        else:
            audit_score = 0
        # 使用评分作为value（因为审计意见是字符串）
        metrics["audit_opinion"] = Metrics(
            name="审计意见",
            value=audit_score,
            unit="分",
            score=audit_score
        )
        score += audit_score

        # 5. 高管离职率 (10分) - 越低越好
        executive_turnover = data.get("executive_turnover", 0)
        if executive_turnover <= 5:
            turnover_score = 10
        elif executive_turnover <= 10:
            turnover_score = 7
        elif executive_turnover <= 20:
            turnover_score = 5
        else:
            turnover_score = 0
        metrics["executive_turnover"] = Metrics(
            name="高管离职率",
            value=executive_turnover,
            unit="%",
            score=turnover_score
        )
        score += turnover_score

        return {"score": score, "metrics": {k: v.dict() for k, v in metrics.items()}}

    def _fetch_esg_data(self, stock_code: str,
                         year: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        从数据库获取ESG数据

        Args:
            stock_code: 股票代码
            year: 年份（可选）

        Returns:
            List[Dict]: ESG数据列表
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            if year:
                cursor.execute("""
                    SELECT * FROM esg_data
                    WHERE stock_code = ? AND year = ?
                    ORDER BY year DESC
                """, (stock_code, year))
            else:
                cursor.execute("""
                    SELECT * FROM esg_data
                    WHERE stock_code = ?
                    ORDER BY year DESC
                """, (stock_code,))

            rows = cursor.fetchall()
            conn.close()

            return [dict(row) for row in rows]

        except Exception as e:
            print(f"Error fetching ESG data: {e}")
            return []

    def _get_industry_comparison(self, stock_code: str, year: int,
                                 esg_score: float) -> Dict[str, Any]:
        """
        获取行业对比数据

        Args:
            stock_code: 股票代码
            year: 年份
            esg_score: ESG总分

        Returns:
            Dict: 行业对比数据（percentile, rank等）
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 获取行业内所有公司的ESG分数进行真实排名
            cursor.execute("""
                SELECT stock_code,
                       (e_score * 0.35 + s_score * 0.35 + g_score * 0.30) as esg_total
                FROM esg_data
                WHERE year = ?
                  AND e_score IS NOT NULL
                  AND s_score IS NOT NULL
                  AND g_score IS NOT NULL
                ORDER BY esg_total DESC
            """, (year,))

            all_scores = [(row[0], row[1]) for row in cursor.fetchall()]
            conn.close()

            if not all_scores:
                return {"percentile": 50, "rank": None, "total": 0}

            # 计算真实排名和百分位
            total_count = len(all_scores)
            rank = 1
            for code, score in all_scores:
                if code == stock_code:
                    break
                rank += 1

            # 计算百分位
            percentile = ((total_count - rank + 1) / total_count) * 100 if total_count > 0 else 50

            # 计算置信区间
            scores_only = [s for _, s in all_scores]
            ci_25 = sorted(scores_only)[int(len(scores_only) * 0.25)] if scores_only else 0
            ci_75 = sorted(scores_only)[int(len(scores_only) * 0.75)] if scores_only else 0

            return {
                "percentile": round(percentile, 1),
                "rank": rank,
                "total": total_count,
                "ci_25": ci_25,
                "ci_75": ci_75
            }

        except Exception as e:
            print(f"Error getting industry comparison: {e}")
            return {"percentile": 50}

    def _identify_esg_risks(self, data: Dict[str, Any], environmental: float,
                            social: float, governance: float) -> List[Dict[str, Any]]:
        """
        识别ESG相关风险

        Args:
            data: ESG数据
            environmental: 环境维度评分
            social: 社会维度评分
            governance: 治理维度评分

        Returns:
            List[Dict]: 风险列表
        """
        risks = []

        # 环境风险
        penalty_count = data.get("penalty_count", 0)
        if penalty_count > 0:
            risks.append({
                "type": "环境风险",
                "level": "高" if penalty_count >= 3 else "中",
                "description": f"存在{penalty_count}次环保处罚记录",
                "suggestion": "加强环保合规管理，避免环保处罚"
            })

        # 社会风险
        social_security_ratio = data.get("social_security_ratio", 100)
        if social_security_ratio < 80:
            risks.append({
                "type": "社会责任风险",
                "level": "中",
                "description": f"社保缴纳率仅为{social_security_ratio}%",
                "suggestion": "提高社保缴纳率，履行社会责任"
            })

        # 治理风险
        related_transactions = data.get("related_transactions", 0)
        if related_transactions > 500:
            risks.append({
                "type": "治理风险",
                "level": "高",
                "description": f"关联交易金额达{related_transactions}万元",
                "suggestion": "减少关联交易，提高公司治理透明度"
            })

        return risks

    def _get_company_name(self, stock_code: str) -> str:
        """获取公司名称"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT company_name FROM companies WHERE stock_code = ?",
                (stock_code,)
            )
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else ""
        except:
            return ""

    def _calculate_tourism_score(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算文旅行业特色评分

        Args:
            data: ESG数据字典

        Returns:
            Dict: 文旅特色评分
        """
        tourism_metrics = {}

        # 景区保护评分（10分）
        # 假设：可以通过企业年报/CSR报告获取景区等级
        # 5A级景区=10分，4A级=8分，3A级=5分，其他=0分
        scenic_level = data.get("scenic_level", "")
        if scenic_level == "5A":
            scenic_score = 10
        elif scenic_level == "4A":
            scenic_score = 8
        elif scenic_level == "3A":
            scenic_score = 5
        else:
            scenic_score = 0
        tourism_metrics["scenic_protection"] = Metrics(
            name="景区保护等级",
            value=scenic_level or "无",
            unit="级",
            score=scenic_score
        )

        # 文化遗产保护评分（8分）
        # 假设：通过公开信息判断是否有文化遗产保护投入
        heritage_investment = data.get("heritage_investment", 0)
        if heritage_investment >= 100:
            heritage_score = 8
        elif heritage_investment >= 50:
            heritage_score = 6
        elif heritage_investment > 0:
            heritage_score = 4
        else:
            heritage_score = 0
        tourism_metrics["heritage_conservation"] = Metrics(
            name="文化遗产保护投入",
            value=heritage_investment,
            unit="万元",
            score=heritage_score
        )

        # 游客安全评分（7分）
        # 假设：通过安全事故统计
        safety_incidents = data.get("tourist_safety_incidents", 0)
        if safety_incidents == 0:
            safety_score = 7
        elif safety_incidents <= 1:
            safety_score = 5
        elif safety_incidents <= 2:
            safety_score = 2
        else:
            safety_score = 0
        tourism_metrics["tourist_safety"] = Metrics(
            name="游客安全事故",
            value=safety_incidents,
            unit="次",
            score=safety_score
        )

        # 本地文化传承评分（5分）
        # 假设：通过文化活动/赞助等评估
        culture_activities = data.get("culture_heritage_activities", 0)
        culture_score = min(5, culture_activities)
        tourism_metrics["culture_heritage"] = Metrics(
            name="本地文化传承活动",
            value=culture_activities,
            unit="项",
            score=culture_score
        )

        # 旅游旺季管理评分（5分）
        # 假设：通过旺季服务能力/投诉率评估
        peak_management = data.get("peak_management_score", 0)
        tourism_metrics["peak_management"] = Metrics(
            name="旅游旺季管理",
            value=peak_management,
            unit="分",
            score=min(5, peak_management)
        )

        # 计算文旅特色总分（最高35分）
        tourism_total = (
            scenic_score + heritage_score + safety_score +
            culture_score + tourism_metrics["peak_management"].score
        )

        return {
            "score": min(35, tourism_total),
            "metrics": {k: v.dict() for k, v in tourism_metrics.items()}
        }

    def _score_scenic_protection(self, data: Dict[str, Any]) -> float:
        """评分：景区保护"""
        scenic_level = data.get("scenic_level", "")
        levels = {"5A": 10, "4A": 8, "3A": 5}
        return levels.get(scenic_level, 0)

    def _score_heritage_conservation(self, data: Dict[str, Any]) -> float:
        """评分：文化遗产保护"""
        investment = data.get("heritage_investment", 0)
        if investment >= 100:
            return 8
        elif investment >= 50:
            return 6
        elif investment > 0:
            return 4
        return 0

    def _score_tourist_safety(self, data: Dict[str, Any]) -> float:
        """评分：游客安全"""
        incidents = data.get("tourist_safety_incidents", 0)
        if incidents == 0:
            return 7
        elif incidents <= 1:
            return 5
        elif incidents <= 2:
            return 2
        return 0

    def _score_culture_heritage(self, data: Dict[str, Any]) -> float:
        """评分：本地文化传承"""
        activities = data.get("culture_heritage_activities", 0)
        return min(5, activities)

    def _score_peak_management(self, data: Dict[str, Any]) -> float:
        """评分：旺季管理"""
        score = data.get("peak_management_score", 0)
        return min(5, score)
