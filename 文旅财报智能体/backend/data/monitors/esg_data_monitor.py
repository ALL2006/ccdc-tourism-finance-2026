"""
ESG数据质量监控模块

监控ESG数据的完整性、一致性和质量：
- 数据完整性检查
- 数据一致性检查
- 异常值检测
- 数据更新追踪

使用方法：
    monitor = ESGDataMonitor()
    report = monitor.check_data_quality("sh600054")
    monitor.generate_quality_report()
"""

import sqlite3
import json
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
import sys
from pathlib import Path


class ESGDataMonitor:
    """
    ESG数据质量监控器

    提供数据质量检查和监控功能。
    """

    def __init__(self, db_path: str = "data/database/tourism_finance.db"):
        """
        初始化数据质量监控器

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path

        # 数据质量阈值
        self.quality_thresholds = {
            "min_completeness": 0.7,      # 最低完整度70%
            "max_outlier_ratio": 0.1,      # 最大异常值比例10%
            "min_data_freshness": 365,      # 数据新鲜度（天数）
        }

    def check_data_quality(self, stock_code: Optional[str] = None,
                         year: Optional[int] = None) -> Dict[str, Any]:
        """
        检查ESG数据质量

        Args:
            stock_code: 股票代码（可选）
            year: 年份（可选）

        Returns:
            Dict: 数据质量报告
        """
        report = {
            "check_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "stock_code": stock_code or "ALL",
            "year": year or "ALL",
            "checks": {}
        }

        # 完整性检查
        report["checks"]["completeness"] = self._check_completeness(stock_code, year)

        # 一致性检查
        report["checks"]["consistency"] = self._check_consistency(stock_code, year)

        # 异常值检测
        report["checks"]["outliers"] = self._detect_outliers(stock_code, year)

        # 新鲜度检查
        report["checks"]["freshness"] = self._check_freshness(stock_code, year)

        # 计算总体质量分数
        report["quality_score"] = self._calculate_quality_score(report["checks"])

        return report

    def _check_completeness(self, stock_code: Optional[str],
                           year: Optional[int]) -> Dict[str, Any]:
        """
        检查数据完整性

        Args:
            stock_code: 股票代码
            year: 年份

        Returns:
            Dict: 完整性检查结果
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 构建查询条件
            where_clause = "WHERE 1=1"
            params = []
            if stock_code:
                where_clause += " AND stock_code = ?"
                params.append(stock_code)
            if year:
                where_clause += " AND year = ?"
                params.append(year)

            # 获取所有数据记录
            cursor.execute(f"""
                SELECT stock_code, year,
                       carbon_emissions, environmental_investment, penalty_count, green_patents,
                       employee_count, social_security_ratio, customer_satisfaction,
                       independent_directors, board_size, audit_opinion
                FROM esg_data
                {where_clause}
            """, params)

            rows = cursor.fetchall()
            conn.close()

            if not rows:
                return {"completeness_ratio": 0, "missing_fields": [], "status": "no_data"}

            total_fields = 10  # 检查的字段数
            total_expected = len(rows) * total_fields
            total_present = 0
            missing_by_field = {}

            for field_idx, field_name in enumerate([
                "carbon_emissions", "environmental_investment", "penalty_count", "green_patents",
                "employee_count", "social_security_ratio", "customer_satisfaction",
                "independent_directors", "board_size", "audit_opinion"
            ]):
                present = sum(1 for row in rows if row[field_idx] is not None)
                total_present += present
                missing_by_field[field_name] = len(rows) - present

            completeness_ratio = total_present / total_expected if total_expected > 0 else 0

            return {
                "completeness_ratio": round(completeness_ratio, 2),
                "total_records": len(rows),
                "missing_fields": {k: v for k, v in missing_by_field.items() if v > 0},
                "status": "pass" if completeness_ratio >= self.quality_thresholds["min_completeness"] else "fail"
            }

        except Exception as e:
            return {"error": str(e), "status": "error"}

    def _check_consistency(self, stock_code: Optional[str],
                          year: Optional[int]) -> Dict[str, Any]:
        """
        检查数据一致性

        Args:
            stock_code: 股票代码
            year: 年份

        Returns:
            Dict: 一致性检查结果
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            where_clause = "WHERE 1=1"
            params = []
            if stock_code:
                where_clause += " AND stock_code = ?"
                params.append(stock_code)
            if year:
                where_clause += " AND year = ?"
                params.append(year)

            issues = []

            # 检查逻辑一致性
            cursor.execute(f"""
                SELECT stock_code, year, independent_directors, board_size
                FROM esg_data
                {where_clause}
            """, params)

            for row in cursor.fetchall():
                code, yr, independent, board = row
                if independent is not None and board is not None:
                    if independent > board:
                        issues.append({
                            "type": "logic_error",
                            "field": "independent_directors",
                            "description": f"{code}({yr}): 独立董事数({independent})超过董事会规模({board})"
                        })

            # 检查范围一致性
            cursor.execute(f"""
                SELECT stock_code, year, social_security_ratio, renewable_energy_ratio
                FROM esg_data
                {where_clause}
            """, params)

            for row in cursor.fetchall():
                code, yr, security, renewable = row
                if security is not None and (security < 0 or security > 100):
                    issues.append({
                        "type": "range_error",
                        "field": "social_security_ratio",
                        "description": f"{code}({yr}): 社保缴纳率{security}%超出范围[0,100]"
                    })
                if renewable is not None and (renewable < 0 or renewable > 100):
                    issues.append({
                        "type": "range_error",
                        "field": "renewable_energy_ratio",
                        "description": f"{code}({yr}): 可再生能源占比{renewable}%超出范围[0,100]"
                    })

            conn.close()

            return {
                "issues_found": len(issues),
                "issues": issues[:10],  # 最多返回10个问题
                "status": "pass" if len(issues) == 0 else "fail"
            }

        except Exception as e:
            return {"error": str(e), "status": "error"}

    def _detect_outliers(self, stock_code: Optional[str],
                         year: Optional[int]) -> Dict[str, Any]:
        """
        检测异常值

        Args:
            stock_code: 股票代码
            year: 年份

        Returns:
            Dict: 异常值检测结果
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            where_clause = "WHERE 1=1"
            params = []
            if stock_code:
                where_clause += " AND stock_code = ?"
                params.append(stock_code)
            if year:
                where_clause += " AND year = ?"
                params.append(year)

            outliers = []

            # 检测环保处罚次数异常（超过10次视为异常）
            cursor.execute(f"""
                SELECT stock_code, year, penalty_count
                FROM esg_data
                {where_clause} AND penalty_count IS NOT NULL
            """, params)

            for row in cursor.fetchall():
                if row[2] > 10:
                    outliers.append({
                        "field": "penalty_count",
                        "stock_code": row[0],
                        "year": row[1],
                        "value": row[2],
                        "reason": "环保处罚次数异常偏高"
                    })

            # 检测环保投资异常（超过10000万元）
            cursor.execute(f"""
                SELECT stock_code, year, environmental_investment
                FROM esg_data
                {where_clause} AND environmental_investment IS NOT NULL
            """, params)

            for row in cursor.fetchall():
                if row[2] > 10000:
                    outliers.append({
                        "field": "environmental_investment",
                        "stock_code": row[0],
                        "year": row[1],
                        "value": row[2],
                        "reason": "环保投资额异常偏高"
                    })

            conn.close()

            return {
                "outliers_count": len(outliers),
                "outliers": outliers[:5],
                "status": "pass" if len(outliers) == 0 else "warning"
            }

        except Exception as e:
            return {"error": str(e), "status": "error"}

    def _check_freshness(self, stock_code: Optional[str],
                        year: Optional[int]) -> Dict[str, Any]:
        """
        检查数据新鲜度

        Args:
            stock_code: 股票代码
            year: 年份

        Returns:
            Dict: 新鲜度检查结果
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            where_clause = "WHERE 1=1"
            params = []
            if stock_code:
                where_clause += " AND stock_code = ?"
                params.append(stock_code)
            if year:
                where_clause += " AND year = ?"
                params.append(year)

            # 获取最新数据的更新时间
            cursor.execute(f"""
                SELECT MAX(updated_at) as latest_update
                FROM esg_data
                {where_clause}
            """, params)

            row = cursor.fetchone()
            conn.close()

            if not row or not row[0]:
                return {
                    "days_since_update": None,
                    "status": "no_data"
                }

            try:
                latest_update = datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S")
                days_old = (datetime.now() - latest_update).days

                return {
                    "latest_update": row[0],
                    "days_since_update": days_old,
                    "status": "pass" if days_old <= self.quality_thresholds["min_data_freshness"] else "warning"
                }
            except:
                return {"error": "Invalid date format", "status": "error"}

        except Exception as e:
            return {"error": str(e), "status": "error"}

    def _calculate_quality_score(self, checks: Dict[str, Any]) -> float:
        """
        计算总体质量分数

        Args:
            checks: 各项检查结果

        Returns:
            float: 质量分数 (0-100)
        """
        score = 100

        # 完整性影响30%
        completeness = checks.get("completeness", {})
        if completeness.get("status") == "fail":
            score -= 30 * (1 - completeness.get("completeness_ratio", 0))

        # 一致性影响30%
        consistency = checks.get("consistency", {})
        if consistency.get("status") == "fail":
            score -= 30 * min(consistency.get("issues_found", 0) / 10, 1)

        # 异常值影响20%
        outliers = checks.get("outliers", {})
        if outliers.get("status") == "warning":
            score -= 20 * min(outliers.get("outliers_count", 0) / 5, 1)

        # 新鲜度影响20%
        freshness = checks.get("freshness", {})
        if freshness.get("status") == "warning":
            days_old = freshness.get("days_since_update", 0)
            score -= 20 * min(days_old / 730, 1)  # 2年以上数据扣20分

        return max(0, round(score, 1))

    def generate_quality_report(self, output_path: Optional[str] = None) -> str:
        """
        生成数据质量报告

        Args:
            output_path: 输出文件路径（可选）

        Returns:
            str: JSON格式报告
        """
        # 检查所有公司的数据质量
        report = {
            "report_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "overall_quality": self.check_data_quality(),
            "companies": {}
        }

        # 获取所有公司
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT stock_code FROM esg_data ORDER BY stock_code")
            stock_codes = [row[0] for row in cursor.fetchall()]
            conn.close()

            # 检查每家公司的数据质量
            for code in stock_codes:
                report["companies"][code] = self.check_data_quality(code)

        except Exception as e:
            report["error"] = str(e)

        # 保存报告
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)

        return json.dumps(report, ensure_ascii=False, indent=2)


def main():
    """主函数 - 测试数据质量监控"""
    import sys

    db_path = "data/database/tourism_finance.db"

    monitor = ESGDataMonitor(db_path)

    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == "report":
            report = monitor.generate_quality_report("data/reports/esg_quality_report.json")
            print(f"\n数据质量报告已生成")
        elif sys.argv[1] == "check":
            code = sys.argv[2] if len(sys.argv) > 2 else None
            quality = monitor.check_data_quality(code)
            print(f"\n数据质量检查结果：\n{json.dumps(quality, indent=2, ensure_ascii=False)}")
        else:
            print(f"Unknown command: {sys.argv[1]}")
            print("Usage: python esg_data_monitor.py [report|check [stock_code]]")
    else:
        # 默认行为：生成质量报告
        report = monitor.generate_quality_report()
        print(f"\n数据质量概要：\n{report}")


if __name__ == "__main__":
    main()
