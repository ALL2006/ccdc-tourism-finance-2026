"""
ESG分析报告生成器

自动生成专业的ESG分析报告：
- 评级概要
- 三维度详细分析
- 风险识别与建议
- 数据来源说明

使用方法：
    generator = ESGReportGenerator()
    report = generator.generate_report("sh600054", 2024)
"""

import sqlite3
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class ESGReportGenerator:
    """
    ESG报告生成器

    基于ESG数据生成专业的分析报告。
    """

    def __init__(self, db_path: str = "data/database/tourism_finance.db"):
        """
        初始化报告生成器

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path

    def generate_report(self, stock_code: str, year: Optional[int] = None) -> Dict[str, Any]:
        """
        生成ESG分析报告

        Args:
            stock_code: 股票代码
            year: 年份（可选，默认最新年）

        Returns:
            Dict: 报告数据
        """
        if year is None:
            year = datetime.now().year

        # 获取ESG分析数据
        from core.analysis.esg import ESGAnalyzer
        analyzer = ESGAnalyzer(self.db_path)
        result = analyzer.analyze(stock_code, year=year)

        if not result.success:
            return {
                "success": False,
                "error": result.error,
                "stock_code": stock_code,
                "year": year
            }

        # 生成报告
        report = {
            "report_info": {
                "title": f"{result.company_name} ESG分析报告",
                "stock_code": stock_code,
                "year": year,
                "generate_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "generator_version": "1.0"
            },

            # 评级概要
            "rating_summary": self._generate_rating_summary(result),

            # 三维度分析
            "dimension_analysis": {
                "environmental": self._generate_environmental_analysis(result),
                "social": self._generate_social_analysis(result),
                "governance": self._generate_governance_analysis(result)
            },

            # 风险识别
            "risks": result.risks,

            # 行业对比
            "industry_comparison": {
                "percentile": result.industry_percentile,
                "benchmark": self._get_industry_benchmark(year)
            },

            # 数据来源
            "data_sources": self._get_data_sources(year),

            # 建议
            "suggestions": self._generate_suggestions(result)
        }

        return {
            "success": True,
            "report": report
        }

    def _generate_rating_summary(self, result) -> Dict[str, Any]:
        """生成评级概要"""
        return {
            "esg_score": result.esg_score,
            "esg_rating": result.esg_rating,
            "esg_level": result.esg_level,
            "environmental_score": result.environmental_score,
            "social_score": result.social_score,
            "governance_score": result.governance_score,
            "description": f"""{result.company_name}的ESG评级为{result.esg_rating}，总分为{result.esg_score}分。

在文旅行业中，该评级{self._get_rating_descrition(result.esg_rating)}。

- 环境维度得分{result.environmental_score}分，{self._get_dimension_descrition('environmental', result.environmental_score)}
- 社会维度得分{result.social_score}分，{self._get_dimension_descrition('social', result.social_score)}
- 治理维度得分{result.governance_score}分，{self._get_dimension_descrition('governance', result.governance_score)}"""
        }

    def _generate_environmental_analysis(self, result) -> Dict[str, Any]:
        """生成环境维度分析"""
        analysis = f"""### 环境维度分析（{result.environmental_score}分）

{result.company_name}在环境保护方面的表现如下：

**主要指标**：
{self._format_metrics(result.environmental_metrics)}

**优势**：
{self._get_dimension_strengths('environmental', result)}

**改进方向**：
{self._get_dimension_improvements('environmental', result.environmental_metrics)}
"""

        return {
            "score": result.environmental_score,
            "metrics": result.environmental_metrics,
            "analysis": analysis
        }

    def _generate_social_analysis(self, result) -> Dict[str, Any]:
        """生成社会维度分析"""
        analysis = f"""### 社会维度分析（{result.social_score}分）

{result.company_name}在社会责任方面的表现如下：

**主要指标**：
{self._format_metrics(result.social_metrics)}

**优势**：
{self._get_dimension_strengths('social', result)}

**改进方向**：
{self._get_dimension_improvements('social', result.social_metrics)}
"""

        return {
            "score": result.social_score,
            "metrics": result.social_metrics,
            "analysis": analysis
        }

    def _generate_governance_analysis(self, result) -> Dict[str, Any]:
        """生成治理维度分析"""
        analysis = f"""### 治理维度分析（{result.governance_score}分）

{result.company_name}在公司治理方面的表现如下：

**主要指标**：
{self._format_metrics(result.governance_metrics)}

**优势**：
{self._get_dimension_strengths('governance', result)}

**改进方向**：
{self._get_dimension_improvements('governance', result.governance_metrics)}
"""

        return {
            "score": result.governance_score,
            "metrics": result.governance_metrics,
            "analysis": analysis
        }

    def _get_rating_description(self, rating: str) -> str:
        """获取评级描述"""
        descriptions = {
            "AAA": "优秀 - 行业领先水平，ESG表现卓越",
            "AA": "良好 - 高于行业平均，ESG表现较好",
            "A": "一般 - 接近行业平均，ESG表现中等",
            "BBB": "较弱 - 低于行业平均，需要改进",
            "BB": "差 - ESG表现不佳，急需改进"
        }
        return descriptions.get(rating, "")

    def _get_dimension_description(self, dimension: str, score: float) -> str:
        """获取维度描述"""
        if score >= 80:
            return "优秀"
        elif score >= 60:
            return "良好"
        elif score >= 40:
            return "一般"
        else:
            return "较弱"

    def _format_metrics(self, metrics: Dict[str, Any]) -> str:
        """格式化指标"""
        lines = []
        for name, value in metrics.items():
            if hasattr(value, 'score'):
                lines.append(f"- **{value.name}**：{value.value or 0}{value.unit or ''}（{value.score or 0}分）")
            else:
                lines.append(f"- **{name}**：{value}")
        return "\n".join(lines) if lines else "无数据"

    def _get_dimension_strengths(self, dimension: str, result) -> str:
        """获取维度优势"""
        strengths = []

        if dimension == "environmental":
            if result.environmental_score >= 70:
                strengths.append("碳排放控制优秀")
            if result.environmental_metrics.get("green_patents", {}).get("value", 0) > 5:
                strengths.append(f"绿色专利数量领先")

        elif dimension == "social":
            if result.social_score >= 70:
                strengths.append("员工培训投入充分")
            if result.social_metrics.get("social_security_ratio", {}).get("value", 0) >= 98:
                strengths.append("社保缴纳率优秀")

        elif dimension == "governance":
            if result.governance_score >= 70:
                strengths.append("公司治理结构完善")
            if result.governance_metrics.get("audit_opinion", "") == "标准无保留意见":
                strengths.append("审计意见良好")

        return "、".join(strengths) if strengths else "暂无明显优势"

    def _get_dimension_improvements(self, dimension: str, score: int,
                                metrics: Dict[str, Any]) -> str:
        """获取改进建议"""
        improvements = []

        if dimension == "environmental":
            if metrics.get("penalty_count", {}).get("value", 0) > 0:
                improvements.append("减少环保处罚")
            if metrics.get("environmental_investment", {}).get("value", 0) < 100:
                improvements.append("增加环保投资")

        elif dimension == "social":
            if metrics.get("social_security_ratio", {}).get("value", 0) < 90:
                improvements.append("提高社保缴纳率")
            if metrics.get("employee_training_hours", {}).get("value", 0) < 20:
                improvements.append("加强员工培训")

        elif dimension == "governance":
            if metrics.get("related_transactions", {}).get("value", 0) > 500:
                improvements.append("减少关联交易")
            if metrics.get("executive_turnover", {}).get("value", 0) > 10:
                improvements.append("降低高管离职率")

        return "、".join(improvements) if improvements else "保持当前水平"

    def _get_industry_benchmark(self, year: int) -> Dict[str, Any]:
        """获取行业基准数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT e_avg, s_avg, g_avg, sample_size, data_source
                FROM esg_benchmarks
                WHERE industry = '文旅' AND year = ?
            """, (year,))

            row = cursor.fetchone()
            conn.close()

            if not row:
                return {}

            e_avg, s_avg, g_avg, sample_size, data_source = row

            return {
                "e_avg": e_avg,
                "s_avg": s_avg,
                "g_avg": g_avg,
                "sample_size": sample_size,
                "data_source": data_source
            }

        except Exception as e:
            return {}

    def _get_data_sources(self, year: int) -> List[str]:
        """获取数据源列表"""
        return [
            f"生态环境部：环保处罚记录",
            f"人社部：社保缴纳数据",
            f"交易所：董监高信息",
            f"企业社会责任报告（CSR报告）",
            f"年度报告"
        ]

    def _generate_suggestions(self, result) -> List[str]:
        """生成改进建议"""
        suggestions = []

        # 基于风险生成建议
        for risk in result.risks:
            suggestions.append(risk.get("suggestion", ""))

        # 基于得分生成建议
        if result.esg_score < 60:
            suggestions.append("总体ESG表现有待提升，建议从环境、社会、治理三方面全面改进")

        if result.environmental_score < 50:
            suggestions.append("环境维度得分较低，建议加强环保投资和碳排放管理")

        if result.social_score < 50:
            suggestions.append("社会维度得分较低，建议提高员工福利和社区关系")

        if result.governance_score < 50:
            suggestions.append("治理维度得分较低，建议优化公司治理结构")

        return suggestions

    def save_report_as_markdown(self, report: Dict[str, Any],
                            output_path: str = None) -> bool:
        """
        保存报告为Markdown格式

        Args:
            report: 报告数据
            output_path: 输出文件路径（可选）

        Returns:
            bool: 保存成功返回True
        """
        if output_path is None:
            output_path = f"data/reports/esg_reports/{report['report_info']['stock_code']}_{report['report_info']['year']}_ESG报告.md"

        try:
            # 确保目录存在
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            # 生成Markdown内容
            md_content = f"""# {report['report_info']['title']}

**报告信息**：
- 股票代码：{report['report_info']['stock_code']}
- 分析年份：{report['report_info']['year']}
- 生成时间：{report['report_info']['generate_time']}

---

## 评级概要

**ESG评级**：{report['rating_summary']['esg_rating']}（{report['rating_summary']['esg_level']}）
**ESG总分**：{report['rating_summary']['esg_score']}分

**三维度得分**：
- 环境(E)：{report['rating_summary']['environmental_score']}分
- 社会(S)：{report['rating_summary']['social_score']}分
- 治理(G)：{report['rating_summary']['governance_score']}分

---

## 环境维度分析

{report['dimension_analysis']['environmental']['analysis']}

---

## 社会维度分析

{report['dimension_analysis']['social']['analysis']}

---

## 治理维度分析

{report['dimension_analysis']['governance']['analysis']}

---

## ESG风险识别

{chr(10).join([f"- **{r['type']}（{r['level']}）**：{r['description']}" for r in report['risks']])}

---

## 行业对比

**行业分位**：{report['industry_comparison']['percentile']}%
**行业基准**：E{report['industry_comparison']['benchmark']['e_avg']}分 / S{report['industry_comparison']['benchmark']['s_avg']}分 / G{report['industry_comparison']['benchmark']['g_avg']}分

---

## 改进建议

{chr(10).join([f"- {s}" for s in report['suggestions']])}

---

**数据来源**：
{chr(10).join([f"- {s}" for s in report['data_sources']])}

---

*本报告由文旅财报智能体自动生成*
*数据来源：{', '.join([report['data_sources']])}
"""

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(md_content)

            print(f"ESG报告已保存：{output_path}")
            return True

        except Exception as e:
            print(f"Error saving report: {e}")
            return False

    def save_report_as_json(self, report: Dict[str, Any],
                         output_path: str = None) -> bool:
        """
        保存报告为JSON格式

        Args:
            report: 报告数据
            output_path: 输出文件路径（可选）

        Returns:
            bool: 保存成功返回True
        """
        if output_path is None:
            output_path = f"data/reports/esg_reports/{report['report_info']['stock_code']}_{report['report_info']['year']}_ESG报告.json"

        try:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)

            print(f"ESG报告已保存：{output_path}")
            return True

        except Exception as e:
            print(f"Error saving report: {e}")
            return False


def main():
    """主函数"""
    import sys

    db_path = "data/database/tourism_finance.db"

    generator = ESGReportGenerator(db_path)

    # 检查命令行参数
    if len(sys.argv) > 1:
        stock_code = sys.argv[1]
        try:
            year = int(sys.argv[2]) if len(sys.argv) > 2 else None
            report = generator.generate_report(stock_code, year)

            if report.get("success"):
                print(f"\n报告生成成功！")
                generator.save_report_as_markdown(report)
            else:
                print(f"\n报告生成失败：{report.get('error', 'Unknown error')}")
        except ValueError as e:
            print(f"年份格式错误：{sys.argv[2]}")
    else:
        print("Usage: python esg_report_generator.py <stock_code> [year]")
    else:
        # 默认行为：测试黄山旅游2024年数据
        report = generator.generate_report("sh600054", 2024)
        if report.get("success"):
            generator.save_report_as_markdown(report)
        else:
            print(f"报告生成失败：{report.get('error')}")


if __name__ == "__main__":
    main()
