"""
Excel报告生成器

使用OpenPyXL生成专业的Excel格式分析报告，支持：
- 公司财务分析报告
- ESG分析报告
- 公司对比报告
- 多公司数据导出

使用方法：
    generator = ExcelReportGenerator()
    excel_bytes = generator.generate_financial_report("sh600054", data)
    # 或直接保存文件
    generator.save_financial_report("sh600054", data, "output.xlsx")
"""

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class ExcelReportGenerator:
    """
    Excel报告生成器

    生成专业的Excel格式分析报告，支持多工作表和丰富的格式。
    """

    def __init__(self):
        """初始化Excel生成器"""
        # 定义样式
        self.title_font = Font(name='微软雅黑', size=14, bold=True, color='FFFFFF')
        self.header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
        self.body_font = Font(name='微软雅黑', size=10)

        self.title_fill = PatternFill(start_color='2C3E50', end_color='2C3E50', fill_type='solid')
        self.header_fill = PatternFill(start_color='3498DB', end_color='3498DB', fill_type='solid')

        self.title_alignment = Alignment(horizontal='center', vertical='center')
        self.header_alignment = Alignment(horizontal='center', vertical='center')
        self.body_alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        self.number_alignment = Alignment(horizontal='right', vertical='center')

        self.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def _create_title(self, ws, title: str, merge_range: str = 'A1:E1'):
        """创建标题行"""
        ws.merge_cells(merge_range)
        cell = ws[merge_range.split(':')[0]]
        cell.value = title
        cell.font = self.title_font
        cell.fill = self.title_fill
        cell.alignment = self.title_alignment

    def _create_header(self, ws, row: int, headers: List[str], start_col: int = 1):
        """创建表头"""
        for col, header in enumerate(headers, start_col):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = self.header_alignment
            cell.border = self.border

    def _auto_adjust_column_width(self, ws):
        """自动调整列宽"""
        for column in ws.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)

            for cell in column:
                try:
                    if cell.value:
                        cell_length = len(str(cell.value))
                        if cell_length > max_length:
                            max_length = cell_length
                except:
                    pass

            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

    def generate_financial_report(self, stock_code: str, data: Dict[str, Any],
                                   company_name: str = None) -> bytes:
        """
        生成财务分析报告Excel

        Args:
            stock_code: 股票代码
            data: 分析数据
            company_name: 公司名称（可选）

        Returns:
            bytes: Excel文件的字节数据
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "财务分析报告"

        # 获取公司信息
        company = company_name or data.get('company', {}).get('company_name', stock_code)
        financial = data.get('financial', {})
        risk = data.get('risk', {})
        tourism = data.get('tourism', {})

        row = 1

        # 标题
        self._create_title(ws, f"{company} 财务分析报告", 'A1:D1')
        row += 2

        # 报告信息
        ws.cell(row=row, column=1, value="股票代码：").font = self.body_font
        ws.cell(row=row, column=2, value=stock_code.upper()).font = self.body_font
        row += 1

        ws.cell(row=row, column=1, value="生成时间：").font = self.body_font
        ws.cell(row=row, column=2, value=datetime.now().strftime('%Y-%m-%d %H:%M:%S')).font = self.body_font
        row += 2

        # 一、综合评价
        ws.cell(row=row, column=1, value="一、综合评价").font = Font(name='微软雅黑', size=12, bold=True)
        row += 1

        # 健康度评分
        health_score = financial.get('health_score', 0)
        health_level = financial.get('health_level', '未知')

        ws.cell(row=row, column=1, value="健康度评分：").font = self.body_font
        ws.cell(row=row, column=2, value=f"{health_score:.1f} 分").font = self.body_font
        row += 1

        ws.cell(row=row, column=1, value="健康等级：").font = self.body_font
        ws.cell(row=row, column=2, value=health_level).font = self.body_font
        row += 1

        risk_level = risk.get('risk_level', 'unknown')
        ws.cell(row=row, column=1, value="风险等级：").font = self.body_font
        ws.cell(row=row, column=2, value=self._get_risk_level_text(risk_level)).font = self.body_font
        row += 2

        # 二、财务指标明细
        ws.cell(row=row, column=1, value="二、财务指标明细").font = Font(name='微软雅黑', size=12, bold=True)
        row += 2

        # 盈利能力
        ws.cell(row=row, column=1, value="（一）盈利能力").font = Font(name='微软雅黑', size=11, bold=True)
        row += 1

        profit_headers = ['指标', '数值', '单位', '说明']
        self._create_header(ws, row, profit_headers)
        row += 1

        profitability = financial.get('profitability', {})

        # ROE
        roe = profitability.get('roe', 0)
        ws.cell(row=row, column=1, value="ROE（净资产收益率）").font = self.body_font
        ws.cell(row=row, column=2, value=f"{roe:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="%").font = self.body_font
        ws.cell(row=row, column=4, value="净利润/净资产×100%").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 1

        # ROA
        roa = profitability.get('roa', 0)
        ws.cell(row=row, column=1, value="ROA（总资产收益率）").font = self.body_font
        ws.cell(row=row, column=2, value=f"{roa:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="%").font = self.body_font
        ws.cell(row=row, column=4, value="净利润/总资产×100%").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 1

        # 毛利率
        gross_margin = profitability.get('gross_profit_margin', 0)
        ws.cell(row=row, column=1, value="毛利率").font = self.body_font
        ws.cell(row=row, column=2, value=f"{gross_margin:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="%").font = self.body_font
        ws.cell(row=row, column=4, value="毛利/营业收入×100%").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 1

        # 净利率
        net_margin = profitability.get('net_margin', 0)
        ws.cell(row=row, column=1, value="净利率").font = self.body_font
        ws.cell(row=row, column=2, value=f"{net_margin:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="%").font = self.body_font
        ws.cell(row=row, column=4, value="净利润/营业收入×100%").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 2

        # 成长性
        ws.cell(row=row, column=1, value="（二）成长性").font = Font(name='微软雅黑', size=11, bold=True)
        row += 1

        growth_headers = ['指标', '数值', '单位', '说明']
        self._create_header(ws, row, growth_headers)
        row += 1

        growth = financial.get('growth', {})

        revenue_growth = growth.get('revenue_growth', 0)
        ws.cell(row=row, column=1, value="营收增长率").font = self.body_font
        ws.cell(row=row, column=2, value=f"{revenue_growth:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="%").font = self.body_font
        ws.cell(row=row, column=4, value="本期营收/上期营收-1").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 1

        profit_growth = growth.get('profit_growth', 0)
        ws.cell(row=row, column=1, value="净利润增长率").font = self.body_font
        ws.cell(row=row, column=2, value=f"{profit_growth:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="%").font = self.body_font
        ws.cell(row=row, column=4, value="本期净利润/上期净利润-1").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 2

        # 偿债能力
        ws.cell(row=row, column=1, value="（三）偿债能力").font = Font(name='微软雅黑', size=11, bold=True)
        row += 1

        solvency_headers = ['指标', '数值', '单位', '说明']
        self._create_header(ws, row, solvency_headers)
        row += 1

        solvency = financial.get('solvency', {})

        debt_ratio = solvency.get('debt_ratio', 0)
        ws.cell(row=row, column=1, value="资产负债率").font = self.body_font
        ws.cell(row=row, column=2, value=f"{debt_ratio:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="%").font = self.body_font
        ws.cell(row=row, column=4, value="总负债/总资产×100%").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 1

        current_ratio = solvency.get('current_ratio', 0)
        ws.cell(row=row, column=1, value="流动比率").font = self.body_font
        ws.cell(row=row, column=2, value=f"{current_ratio:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="").font = self.body_font
        ws.cell(row=row, column=4, value="流动资产/流动负债").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 1

        equity_ratio = solvency.get('equity_ratio', 0)
        ws.cell(row=row, column=1, value="权益比率").font = self.body_font
        ws.cell(row=row, column=2, value=f"{equity_ratio:.2f}").font = self.body_font
        ws.cell(row=row, column=2).number_format = '0.00'
        ws.cell(row=row, column=3, value="%").font = self.body_font
        ws.cell(row=row, column=4, value="股东权益/总资产×100%").font = self.body_font
        self._apply_border(ws, row, 1, 4)
        row += 2

        # 三、风险评估
        ws.cell(row=row, column=1, value="三、风险评估").font = Font(name='微软雅黑', size=12, bold=True)
        row += 1

        risk_count = risk.get('risk_count', 0)
        ws.cell(row=row, column=1, value=f"发现风险项：{risk_count} 项").font = self.body_font
        row += 1

        risks = risk.get('risks', [])
        if risks:
            risk_headers = ['风险类型', '风险等级', '风险描述', '应对建议']
            self._create_header(ws, row, risk_headers)
            row += 1

            for r in risks[:20]:  # 最多20个风险
                ws.cell(row=row, column=1, value=r.get('type', '')).font = self.body_font
                ws.cell(row=row, column=2, value=self._get_risk_level_text(r.get('level', ''))).font = self.body_font
                ws.cell(row=row, column=3, value=r.get('description', '')).font = self.body_font
                ws.cell(row=row, column=4, value=r.get('suggestion', '')).font = self.body_font
                self._apply_border(ws, row, 1, 4)
                row += 1
        else:
            ws.cell(row=row, column=1, value="未发现明显风险项").font = self.body_font
            row += 2

        # 四、数据来源
        ws.cell(row=row, column=1, value="四、数据来源与说明").font = Font(name='微软雅黑', size=12, bold=True)
        row += 1

        data_sources = [
            "• 公司年度报告、季度报告",
            "• 上海证券交易所、深圳证券交易所公开数据",
            "• 生态环境部环保处罚记录",
            "• 人社部社保缴纳数据",
            "• 企业社会责任报告（CSR报告）"
        ]

        for source in data_sources:
            ws.cell(row=row, column=1, value=source).font = self.body_font
            row += 1

        row += 1

        # 免责声明
        disclaimer = """免责声明：
本报告由文旅财报智能体自动生成，仅供参考，不构成投资建议。
报告中数据来源于公开信息，系统力求准确但不保证完全无误。
使用本报告所产生的任何后果，本系统不承担任何责任。"""

        ws.cell(row=row, column=1, value=disclaimer).font = Font(name='微软雅黑', size=9, italic=True, color='666666')
        ws.cell(row=row, column=1).alignment = Alignment(wrap_text=True, vertical='top')

        # 自动调整列宽
        self._auto_adjust_column_width(ws)

        # 保存到字节流
        from io import BytesIO
        output = BytesIO()
        wb.save(output)
        excel_data = output.getvalue()
        output.close()

        return excel_data

    def generate_esg_report(self, stock_code: str, data: Dict[str, Any],
                           company_name: str = None) -> bytes:
        """
        生成ESG分析报告Excel

        Args:
            stock_code: 股票代码
            data: ESG分析数据
            company_name: 公司名称（可选）

        Returns:
            bytes: Excel文件的字节数据
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "ESG分析报告"

        company = company_name or data.get('company_name', stock_code)

        row = 1

        # 标题
        self._create_title(ws, f"{company} ESG分析报告", 'A1:D1')
        row += 2

        # 报告信息
        ws.cell(row=row, column=1, value="股票代码：").font = self.body_font
        ws.cell(row=row, column=2, value=stock_code.upper()).font = self.body_font
        row += 1

        ws.cell(row=row, column=1, value="生成时间：").font = self.body_font
        ws.cell(row=row, column=2, value=datetime.now().strftime('%Y-%m-%d %H:%M:%S')).font = self.body_font
        row += 2

        # ESG评级概要
        ws.cell(row=row, column=1, value="ESG评级概要").font = Font(name='微软雅黑', size=12, bold=True)
        row += 1

        esg_score = data.get('esg_score', 0)
        esg_rating = data.get('esg_rating', 'N/A')
        esg_level = data.get('esg_level', '未知')

        ws.cell(row=row, column=1, value="ESG总分：").font = self.body_font
        ws.cell(row=row, column=2, value=f"{esg_score:.1f}").font = Font(name='微软雅黑', size=10, bold=True)
        row += 1

        ws.cell(row=row, column=1, value="ESG评级：").font = self.body_font
        ws.cell(row=row, column=2, value=esg_rating).font = Font(name='微软雅黑', size=10, bold=True)
        row += 1

        ws.cell(row=row, column=1, value="等级说明：").font = self.body_font
        ws.cell(row=row, column=2, value=esg_level).font = self.body_font
        row += 2

        # 三维度得分
        ws.cell(row=row, column=1, value="三维度得分").font = Font(name='微软雅黑', size=12, bold=True)
        row += 1

        dimension_headers = ['维度', '得分', '评级', '说明']
        self._create_header(ws, row, dimension_headers)
        row += 1

        dimensions = [
            ('环境(E)', data.get('environmental_score', 0), '环境保护'),
            ('社会(S)', data.get('social_score', 0), '社会责任'),
            ('治理(G)', data.get('governance_score', 0), '公司治理')
        ]

        for name, score, desc in dimensions:
            ws.cell(row=row, column=1, value=name).font = self.body_font
            ws.cell(row=row, column=2, value=f"{score:.1f}").font = self.body_font
            ws.cell(row=row, column=3, value=self._get_esg_rating(score)).font = self.body_font
            ws.cell(row=row, column=4, value=desc).font = self.body_font
            self._apply_border(ws, row, 1, 4)
            row += 1

        row += 1

        # 详细指标
        ws.cell(row=row, column=1, value="详细指标").font = Font(name='微软雅黑', size=12, bold=True)
        row += 2

        # 环境指标
        ws.cell(row=row, column=1, value="环境维度指标").font = Font(name='微软雅黑', size=11, bold=True)
        row += 1

        env_metrics = data.get('environmental_metrics', {})
        if env_metrics:
            for name, metric in env_metrics.items():
                if hasattr(metric, '__dict__'):
                    ws.cell(row=row, column=1, value=getattr(metric, 'name', name)).font = self.body_font
                    ws.cell(row=row, column=2, value=getattr(metric, 'value', 0)).font = self.body_font
                    unit = getattr(metric, 'unit', '')
                    if unit:
                        ws.cell(row=row, column=3, value=unit).font = self.body_font
                    row += 1

        row += 1

        # 社会指标
        ws.cell(row=row, column=1, value="社会维度指标").font = Font(name='微软雅黑', size=11, bold=True)
        row += 1

        social_metrics = data.get('social_metrics', {})
        if social_metrics:
            for name, metric in social_metrics.items():
                if hasattr(metric, '__dict__'):
                    ws.cell(row=row, column=1, value=getattr(metric, 'name', name)).font = self.body_font
                    ws.cell(row=row, column=2, value=getattr(metric, 'value', 0)).font = self.body_font
                    unit = getattr(metric, 'unit', '')
                    if unit:
                        ws.cell(row=row, column=3, value=unit).font = self.body_font
                    row += 1

        row += 1

        # 治理指标
        ws.cell(row=row, column=1, value="治理维度指标").font = Font(name='微软雅黑', size=11, bold=True)
        row += 1

        gov_metrics = data.get('governance_metrics', {})
        if gov_metrics:
            for name, metric in gov_metrics.items():
                if hasattr(metric, '__dict__'):
                    ws.cell(row=row, column=1, value=getattr(metric, 'name', name)).font = self.body_font
                    ws.cell(row=row, column=2, value=getattr(metric, 'value', 0)).font = self.body_font
                    unit = getattr(metric, 'unit', '')
                    if unit:
                        ws.cell(row=row, column=3, value=unit).font = self.body_font
                    row += 1

        row += 2

        # 风险与建议
        ws.cell(row=row, column=1, value="风险识别与建议").font = Font(name='微软雅黑', size=12, bold=True)
        row += 1

        risks = data.get('risks', [])
        if risks:
            for r in risks:
                ws.cell(row=row, column=1, value=f"• {r.get('type', '')}（{r.get('level', '')}）").font = self.body_font
                ws.cell(row=row, column=2, value=r.get('description', '')).font = self.body_font
                row += 1
                ws.cell(row=row, column=1, value="  建议：").font = Font(name='微软雅黑', size=9, italic=True)
                ws.cell(row=row, column=2, value=r.get('suggestion', '')).font = Font(name='微软雅黑', size=9)
                row += 1
        else:
            ws.cell(row=row, column=1, value="未发现明显风险").font = self.body_font
            row += 2

        # 数据来源
        ws.cell(row=row, column=1, value="数据来源").font = Font(name='微软雅黑', size=12, bold=True)
        row += 1

        data_sources = [
            "• 生态环境部：环保处罚记录",
            "• 人社部：社保缴纳数据",
            "• 交易所：董监高信息",
            "• 企业社会责任报告（CSR报告）",
            "• 年度报告"
        ]

        for source in data_sources:
            ws.cell(row=row, column=1, value=source).font = self.body_font
            row += 1

        # 自动调整列宽
        self._auto_adjust_column_width(ws)

        # 保存到字节流
        from io import BytesIO
        output = BytesIO()
        wb.save(output)
        excel_data = output.getvalue()
        output.close()

        return excel_data

    def _apply_border(self, ws, row: int, start_col: int, end_col: int):
        """应用边框"""
        for col in range(start_col, end_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.border = self.border

    def _get_risk_level_text(self, level: str) -> str:
        """获取风险等级文本"""
        level_map = {
            'low': '低风险',
            'medium': '中等风险',
            'high': '高风险',
            'unknown': '未知'
        }
        return level_map.get(level, '未知')

    def _get_esg_rating(self, score: float) -> str:
        """获取ESG评级"""
        if score >= 80:
            return "优秀"
        elif score >= 60:
            return "良好"
        elif score >= 40:
            return "一般"
        else:
            return "较差"
