"""
数据质量检查脚本

检查数据库中的数据质量问题，生成质量报告。
"""
import sys
import sqlite3
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))


class DataQualityChecker:
    """数据质量检查器"""

    def __init__(self, db_path: str = "data/database/tourism_finance.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

    def check_all(self) -> dict:
        """检查所有数据质量"""
        print('=' * 60)
        print('【数据质量检查报告】')
        print('=' * 60)
        print()

        results = {
            "companies": self._check_companies(),
            "financial_data": self._check_financial_data(),
            "extended_tables": self._check_extended_tables(),
            "data_gaps": self._check_data_gaps(),
            "field_mapping": self._check_field_mapping(),
        "recommendations": []
        }

        self.conn.close()

        # 打印结果
        print("【1. 公司信息表】")
        print(f'  记录数: {results["companies"]["count"]}')
        print(f'  状态: {results["companies"]["status"]}')
        if results["companies"]["issues"]:
            for issue in results["companies"]["issues"]:
                print(f'  ⚠️  {issue}')
        print()

        print("【2. 财务数据质量】")
        print(f'  总记录数: {results["financial_data"]["total_records"]}')
        print(f'  公司覆盖: {results["financial_data"]["companies_covered"]}/8')
        print(f'  年度覆盖: {results["financial_data"]["years_covered"]}年')
        print(f'  数据完整度: {results["financial_data"]["completeness"]}')
        if results["financial_data"]["issues"]:
            print('  问题:')
            for issue in results["financial_data"]["issues"]:
                print(f'  ⚠️  {issue}')
        print()

        print("【3. 扩展数据表质量】")
        for table_name, table_result in results["extended_tables"].items():
            print(f'{table_name}:20s}')
            print(f'  记录数: {table_result["records"]:5d}')
            print(f'  公司覆盖: {table_result["coverage"]:5d}/8')
            if table_result["issues"]:
                for issue in table_result["issues"]:
                    print(f'  ⚠️  {issue}')
        print()

        print("【4. 数据缺口汇总】")
        print()
        print(f'字段映射问题: {len(results["field_mapping"]["missing_fields"])}个缺失')
        if results["field_mapping"]["missing_fields"]:
            print('  缺失字段:')
            for field in results["field_mapping"]["missing_fields"]:
                print(f'  - {field}')
        print()

        print('【5. 改进建议】')
        for rec in results["recommendations"]:
            print(f'✅ {rec}')
        print()

        return results

    def _check_companies(self) -> dict:
        """检查公司信息表"""
        self.cursor.execute("SELECT COUNT(*) FROM companies")
        count = self.cursor.fetchone()[0]

        issues = []
        if count < 8:
            issues.append("公司数量不足8家")

        return {
            "count": count,
            "expected": 8,
            "status": "✅ 正常" if count == 8 else "⚠️ 异常",
            "issues": issues
        }

    def _check_financial_data(self) -> dict:
        """检查财务数据质量"""
        # 基本数据检查
        self.cursor.execute("""
            SELECT stock_code, COUNT(*) as total,
                   COUNT(DISTINCT report_date) as years,
                   MIN(report_date) as earliest,
                   MAX(report_date) as latest
            FROM financial_data
            GROUP BY stock_code
        """)
        rows = self.cursor.fetchall()

        total_records = 0
        companies_covered = 0
        years_covered = 0
        issues = []

        for row in rows:
            stock_code, total, years, earliest, latest = row
            total_records += total
            companies_covered += 1

            # 检查数据覆盖
            if years < 3:
                issues.append(f"{stock_code}: 仅{years}年数据，建议至少5年")

            # 检查关键字段
            self.cursor.execute(f"""
                SELECT COUNT(*) FROM financial_data
                WHERE stock_code = ? AND (revenue IS NULL OR revenue = 0)
            """, (stock_code,))
            null_revenue = self.cursor.fetchone()[0]
            if null_revenue > 0:
                issues.append(f"{stock_code}: 有{null_revenue}条记录营收为空")

        # 计算完整度
        completeness = (companies_covered / 8) * 100

        return {
            "total_records": total_records,
            "companies_covered": companies_covered,
            "years_covered": years_covered,
            "completeness": completeness,
            "issues": issues
        }

    def _check_extended_tables(self) -> dict:
        """检查扩展数据表"""
        tables = {
            'balance_sheet': '资产负债表',
            'income_statement': '利润表',
            'cash_flow_statement': '现金流量表',
            'financial_indicators': '财务指标表'
        }

        results = {}
        for table_name, display_name in tables.items():
            self.cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            total = self.cursor.fetchone()[0]

            self.cursor.execute(f"SELECT COUNT(DISTINCT stock_code) FROM {table_name}")
            coverage = self.cursor.fetchone()[0]

            issues = []
            if coverage < 8:
                issues.append(f"仅覆盖{coverage}家公司")

            if total == 0:
                issues.append(f"表为空")

            results[table_name] = {
                "records": total,
                "coverage": f"{coverage}/8",
                "issues": issues
            }

        return results

    def _check_data_gaps(self) -> dict:
        """检查数据缺口"""
        gaps = []

        # 检查dividend_history表
        self.cursor.execute("SELECT COUNT(*) FROM dividend_history")
        dividend_count = self.cursor.fetchone()[0]
        if dividend_count == 0:
            gaps.append("dividend_history表为空，建议获取分红数据")

        # 检查所有公司的数据量差异
        self.cursor.execute("""
            SELECT stock_code, COUNT(*) as count
            FROM financial_data
            GROUP BY stock_code
            ORDER BY count
        """)
        rows = self.cursor.fetchall()

        if rows:
            max_count = rows[0][1]
            min_count = rows[-1][1]
            if max_count > min_count * 2:
                gaps.append(f"公司间数据量差异大: 最多{max_count}条,最少{min_count}条")

        return {
            "gaps": gaps,
            "count": len(gaps)
        }

    def _check_field_mapping(self) -> dict:
        """检查字段映射完整性"""
        from backend.data.config.indicator_mapping_fixed import get_all_indicators

        mappings = get_all_indicators()
        all_fields = []
        for category_mapping in mappings.values():
            all_fields.extend(category_mapping.keys())

        # 检查数据库中的字段
        self.cursor.execute("PRAGMA table_info(financial_data)")
        db_columns = set([col[1] for col in self.cursor.description])

        missing_fields = []
        for field in all_fields:
            if field not in db_columns:
                missing_fields.append(field)

        return {
            "db_fields": len(db_columns),
            "mapped_fields": len(all_fields),
            "missing_fields": missing_fields
        }


def main():
    """主函数"""
    checker = DataQualityChecker()

    # 执行所有检查
    results = checker.check_all()

    # 保存报告到文件
    report_path = "data/quality_report.txt"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(results)
    print(f"质量报告已生成: {report_path}")

    # 打印汇总
    total_issues = sum(len(r["issues"]) for r in results.values() if r.get("issues"))
    print(f"\n总计发现 {total_issues}个问题需要处理")
    print(f"详细报告已保存到: {report_path}")


if __name__ == "__main__":
    main()
