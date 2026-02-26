"""
PDF报告生成器

使用ReportLab生成专业的PDF格式分析报告，支持：
- 公司财务分析报告
- ESG分析报告
- 公司对比报告

使用方法：
    generator = PDFReportGenerator()
    pdf_bytes = generator.generate_financial_report("sh600054", data)
    # 或直接保存文件
    generator.save_financial_report("sh600054", data, "output.pdf")
"""

from reportlab.lib.pagesizes import A4, letter
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from io import BytesIO
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# 注册中文字体（如果系统有）
try:
    # Windows系统字体
    pdfmetrics.registerFont(TTFont('SimSun', 'C:/Windows/Fonts/simsun.ttc', subfontIndex=0))
    pdfmetrics.registerFont(TTFont('SimHei', 'C:/Windows/Fonts/simhei.ttf'))
    FONT_CHINESE = 'SimSun'
    FONT_BOLD = 'SimHei'
except:
    # 如果没有中文字体，使用默认字体
    FONT_CHINESE = 'Helvetica'
    FONT_BOLD = 'Helvetica-Bold'


class PDFReportGenerator:
    """
    PDF报告生成器

    生成专业的PDF格式分析报告，支持中文字体和丰富的格式。
    """

    def __init__(self, font_chinese: str = None, font_bold: str = None):
        """
        初始化PDF生成器

        Args:
            font_chinese: 中文字体名称
            font_bold: 粗体字体名称
        """
        self.font_chinese = font_chinese or FONT_CHINESE
        self.font_bold = font_bold or FONT_BOLD
        self._setup_styles()

    def _setup_styles(self):
        """设置报告样式"""
        self.styles = getSampleStyleSheet()

        # 标题样式
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontName=self.font_bold,
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12*mm,
            alignment=TA_CENTER,
            leading=28
        ))

        # 副标题样式
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontName=self.font_chinese,
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=6*mm,
            spaceBefore=6*mm,
            leading=20
        ))

        # 正文样式
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontName=self.font_chinese,
            fontSize=11,
            textColor=colors.HexColor('#2c3e50'),
            leading=18,
            alignment=TA_LEFT,
            spaceAfter=3*mm
        ))

        # 强调文本样式
        self.styles.add(ParagraphStyle(
            name='Emphasis',
            parent=self.styles['BodyText'],
            fontName=self.font_bold,
            fontSize=11,
            textColor=colors.HexColor('#e74c3c'),
            leading=18
        ))

        # 表头样式
        self.styles.add(ParagraphStyle(
            name='TableHeader',
            parent=self.styles['BodyText'],
            fontName=self.font_bold,
            fontSize=10,
            textColor=colors.white,
            leading=14
        ))

        # 页脚样式
        self.styles.add(ParagraphStyle(
            name='Footer',
            parent=self.styles['BodyText'],
            fontName=self.font_chinese,
            fontSize=9,
            textColor=colors.gray,
            alignment=TA_CENTER
        ))

        # 三级标题样式（用于子章节）
        for level in range(2, 5):  # CustomSub2, CustomSub3, CustomSub4
            self.styles.add(ParagraphStyle(
                name=f'CustomSub{level}',
                parent=self.styles['Heading2'],
                fontName=self.font_bold,
                fontSize=(18 - level * 2),
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=8*mm,
                spaceBefore=8*mm,
                leading=22
            ))

    def _create_header(self, doc, company_name: str, stock_code: str, report_type: str = "财务分析"):
        """创建页眉"""
        return [
            Paragraph(f"<b>{company_name}</b>", self.styles['CustomTitle']),
            Paragraph(f"{report_type}报告", self.styles['CustomSubtitle']),
            Paragraph(f"股票代码：{stock_code.upper()}", self.styles['CustomBody']),
            Paragraph(f"生成时间：{datetime.now().strftime('%Y年%m月%d日')}", self.styles['CustomBody']),
        ]

    def _create_section_title(self, title: str, level: int = 2):
        """创建章节标题"""
        style_name = f'CustomSub{level}' if level > 1 else 'CustomSubtitle'
        if not self.styles.get(style_name):
            self.styles.add(ParagraphStyle(
                name=style_name,
                parent=self.styles['Heading2'],
                fontName=self.font_bold,
                fontSize=(18 - level * 2),
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=8*mm,
                spaceBefore=8*mm,
                leading=22
            ))
        return Paragraph(title, self.styles[style_name])

    def _create_metric_table(self, data: List[List[str]], headers: Optional[List[str]] = None) -> Table:
        """创建指标表格

        Args:
            data: 表格数据（如果headers为None，第一行应该是表头）
            headers: 可选的表头（如果提供，会添加到数据前面）
        """
        # 如果提供了headers，添加到数据前面
        if headers is not None:
            table_data = [headers] + data
        else:
            table_data = data

        # 创建表格
        table = Table(table_data, colWidths=[4*cm, 4*cm, 3*cm, 3*cm, 4*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), self.font_bold),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('FONTNAME', (0, 1), (-1, -1), self.font_chinese),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))

        return table

    def _create_score_card(self, title: str, score: float, level: str,
                          description: str = "") -> Table:
        """创建评分卡片"""
        # 根据分数选择颜色
        if score >= 80:
            score_color = colors.HexColor('#27ae60')
            level_text = "优秀"
        elif score >= 60:
            score_color = colors.HexColor('#3498db')
            level_text = "良好"
        elif score >= 40:
            score_color = colors.HexColor('#f39c12')
            level_text = "一般"
        else:
            score_color = colors.HexColor('#e74c3c')
            level_text = "较差"

        card_data = [
            [
                Paragraph(f"<b>{title}</b>", self.styles['CustomBody']),
                Paragraph(f"<b>{score:.1f}分</b>", self.styles['CustomBody']),
            ],
            [
                Paragraph(f"<b>评级：</b>{level}（{level_text}）", self.styles['CustomBody']),
                Paragraph(description, self.styles['CustomBody']) if description else "",
            ],
        ]

        card = Table(card_data, colWidths=[6*cm, 6*cm])
        card.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTNAME', (0, 0), (-1, -1), self.font_chinese),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))

        return card

    def generate_financial_report(self, stock_code: str, data: Dict[str, Any],
                                  company_name: str = None) -> bytes:
        """
        生成财务分析报告PDF

        Args:
            stock_code: 股票代码
            data: 分析数据
            company_name: 公司名称（可选）

        Returns:
            bytes: PDF文件的字节数据
        """
        # 创建输出流
        buffer = BytesIO()

        # 创建PDF文档
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )

        # 构建报告内容
        story = []

        # 页眉
        company = company_name or data.get('company', {}).get('company_name', stock_code)
        story.extend(self._create_header(doc, company, stock_code, "财务分析"))
        story.append(Spacer(1*cm, 1*cm))

        # 提取数据
        financial = data.get('financial', {})
        risk = data.get('risk', {})
        tourism = data.get('tourism', {})

        # 一、综合评价
        story.append(self._create_section_title("一、综合评价", 2))

        health_score = financial.get('health_score', 0)
        health_level = financial.get('health_level', '未知')
        risk_level = risk.get('risk_level', 'unknown')
        recovery_rate = tourism.get('recovery', {}).get('recovery_rate', 0)

        # 综合评价卡片
        story.append(self._create_score_card(
            "健康度评分",
            health_score,
            health_level,
            f"风险等级：{self._get_risk_level_text(risk_level)}"
        ))

        if recovery_rate > 0:
            recovery_card = self._create_score_card(
                "疫情恢复率",
                recovery_rate,
                "AA" if recovery_rate > 200 else "A",
                f"较疫情前恢复{recovery_rate:.1f}%"
            )
            story.append(Spacer(0.5*cm, 0.5*cm))
            story.append(recovery_card)

        story.append(Spacer(1*cm, 1*cm))

        # 二、财务分析详情
        story.append(self._create_section_title("二、财务分析", 2))

        # 盈利能力
        story.append(self._create_section_title("（一）盈利能力分析", 3))
        profitability = financial.get('profitability', {})

        profit_metrics = [
            ['指标', '数值', '单位', '状态', '说明']
        ]

        roe = profitability.get('roe', 0)
        profit_metrics.append(['ROE', f'{roe:.2f}', '%', self._get_score_status(roe), '净资产收益率'])

        roa = profitability.get('roa', 0)
        profit_metrics.append(['ROA', f'{roa:.2f}', '%', self._get_score_status(roa), '总资产收益率'])

        gross_margin = profitability.get('gross_profit_margin', 0)
        profit_metrics.append(['毛利率', f'{gross_margin:.2f}', '%', self._get_score_status(gross_margin, 30), '毛利占收入比例'])

        net_margin = profitability.get('net_margin', 0)
        profit_metrics.append(['净利率', f'{net_margin:.2f}', '%', self._get_score_status(net_margin, 10), '净利占收入比例'])

        story.append(self._create_metric_table(profit_metrics))

        # 成长性
        story.append(Spacer(0.8*cm, 0.8*cm))
        story.append(self._create_section_title("（二）成长性分析", 3))
        growth = financial.get('growth', {})

        growth_metrics = [
            ['指标', '数值', '单位', '状态', '说明']
        ]

        revenue_growth = growth.get('revenue_growth', 0)
        growth_metrics.append(['营收增长率', f'{revenue_growth:.2f}', '%', self._get_growth_status(revenue_growth), '营收同比变化'])

        profit_growth = growth.get('profit_growth', 0)
        growth_metrics.append(['净利润增长率', f'{profit_growth:.2f}', '%', self._get_growth_status(profit_growth), '利润同比变化'])

        story.append(self._create_metric_table(growth_metrics))

        # 偿债能力
        story.append(Spacer(0.8*cm, 0.8*cm))
        story.append(self._create_section_title("（三）偿债能力分析", 3))
        solvency = financial.get('solvency', {})

        solvency_metrics = [
            ['指标', '数值', '单位', '状态', '说明']
        ]

        debt_ratio = solvency.get('debt_ratio', 0)
        solvency_metrics.append(['资产负债率', f'{debt_ratio:.2f}', '%', self._get_debt_status(debt_ratio), '负债占总资产比例'])

        current_ratio = solvency.get('current_ratio', 0)
        solvency_metrics.append(['流动比率', f'{current_ratio:.2f}', '', self._get_ratio_status(current_ratio), '短期偿债能力'])

        equity_ratio = solvency.get('equity_ratio', 0)
        solvency_metrics.append(['权益比率', f'{equity_ratio:.2f}', '%', self._get_ratio_status(equity_ratio), '股东权益占比'])

        story.append(self._create_metric_table(solvency_metrics))

        story.append(PageBreak())

        # 三、风险评估
        story.append(self._create_section_title("三、风险评估", 2))

        risk_count = risk.get('risk_count', 0)
        risks = risk.get('risks', [])

        if risks:
            risk_data = [['风险类型', '风险等级', '风险描述', '应对建议']]
            for r in risks[:10]:  # 最多显示10个风险
                risk_data.append([
                    r.get('type', '未知'),
                    r.get('level', 'unknown'),
                    r.get('description', '-'),
                    r.get('suggestion', '-')
                ])

            risk_table = Table(risk_data, colWidths=[4*cm, 3*cm, 8*cm, 8*cm])
            risk_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), self.font_bold),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fef5f5')]),
                ('FONTNAME', (0, 1), (-1, -1), self.font_chinese),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(risk_table)
        else:
            story.append(Paragraph("未发现明显风险项", self.styles['CustomBody']))

        # 四、文旅特色分析
        if tourism:
            story.append(Spacer(1*cm, 1*cm))
            story.append(self._create_section_title("四、文旅特色分析", 2))

            recovery = tourism.get('recovery', {})
            if recovery:
                recovery_metrics = [
                    ['指标', '数值', '说明']
                ]
                recovery_rate = recovery.get('recovery_rate', 0)
                recovery_metrics.append(['疫情恢复率', f'{recovery_rate:.1f}%', '较疫情前营收恢复比例'])

                volatility = recovery.get('volatility', 0)
                if volatility:
                    recovery_metrics.append(['淡旺季波动', f'{volatility:.1f}%', '营收季节性波动幅度'])

                recovery_table = Table(recovery_metrics, colWidths=[6*cm, 4*cm, 8*cm])
                recovery_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#16a085')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('FONTNAME', (0, 0), (-1, 0), self.font_bold),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('FONTNAME', (0, 1), (-1, -1), self.font_chinese),
                    ('FONTSIZE', (0, 1), (-1, -1), 10),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('LEFTPADDING', (0, 0), (-1, -1), 8),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ]))
                story.append(recovery_table)

        # 五、AI智能洞察
        if data.get('ai_insights'):
            story.append(PageBreak())
            story.append(self._create_section_title("五、AI智能洞察", 2))
            ai_text = data.get('ai_insights', '')
            # 将AI分析文本分段显示
            for line in ai_text.split('\n'):
                if line.strip():
                    # 处理标题
                    if line.startswith('###'):
                        story.append(Spacer(0.5*cm, 0.5*cm))
                        story.append(Paragraph(line.replace('#', '').strip(), self.styles['CustomSubtitle']))
                    elif line.startswith('##'):
                        story.append(Spacer(0.3*cm, 0.3*cm))
                        story.append(Paragraph(f"<b>{line.replace('#', '').strip()}</b>", self.styles['CustomBody']))
                    elif line.startswith('**') and line.endswith('**'):
                        story.append(Paragraph(f"<b>{line.replace('**', '')}</b>", self.styles['CustomBody']))
                    else:
                        story.append(Paragraph(line, self.styles['CustomBody']))

        # 六、战略发展建议
        story.append(PageBreak())
        story.append(self._create_section_title("六、战略发展建议", 2))

        suggestions = self._generate_suggestions(financial, risk)
        for i, suggestion in enumerate(suggestions, 1):
            story.append(Paragraph(f"<b>{i}. {suggestion['title']}</b>", self.styles['CustomBody']))
            story.append(Paragraph(suggestion['desc'], self.styles['CustomBody']))
            story.append(Spacer(0.3*cm, 0.3*cm))

        # 七、数据来源
        story.append(PageBreak())
        story.append(self._create_section_title("七、数据来源与说明", 2))

        data_sources = [
            "• 公司年度报告、季度报告",
            "• 上海证券交易所、深圳证券交易所公开数据",
            "• 生态环境部环保处罚记录",
            "• 人社部社保缴纳数据",
            "• 企业社会责任报告（CSR报告）",
            "• 企业ESG报告、可持续发展报告"
        ]

        for source in data_sources:
            story.append(Paragraph(source, self.styles['CustomBody']))

        story.append(Spacer(1*cm, 1*cm))

        # 免责声明
        disclaimer = """本报告由文旅财报智能体自动生成，仅供参考，不构成投资建议。
报告中数据来源于公开信息，系统力求准确但不保证完全无误。
使用本报告所产生的任何后果，本系统不承担任何责任。"""

        story.append(Paragraph(disclaimer, self.styles['CustomBody']))

        # 生成PDF
        doc.build(story)

        # 获取PDF字节数据
        pdf_data = buffer.getvalue()
        buffer.close()

        return pdf_data

    def generate_esg_report(self, stock_code: str, data: Dict[str, Any],
                           company_name: str = None) -> bytes:
        """
        生成ESG分析报告PDF

        Args:
            stock_code: 股票代码
            data: ESG分析数据
            company_name: 公司名称（可选）

        Returns:
            bytes: PDF文件的字节数据
        """
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )

        story = []

        # 页眉
        company = company_name or data.get('company_name', stock_code)
        story.extend(self._create_header(doc, company, stock_code, "ESG分析"))
        story.append(Spacer(1*cm, 1*cm))

        # ESG评级概要
        story.append(self._create_section_title("ESG评级概要", 2))

        esg_score = data.get('esg_score', 0)
        esg_rating = data.get('esg_rating', 'N/A')
        esg_level = data.get('esg_level', '未知')

        story.append(self._create_score_card(
            "ESG综合评级",
            esg_score,
            esg_rating,
            f"等级说明：{esg_level}"
        ))

        story.append(Spacer(1*cm, 1*cm))

        # 三维度得分
        env_score = data.get('environmental_score', 0)
        social_score = data.get('social_score', 0)
        gov_score = data.get('governance_score', 0)

        dimension_metrics = [
            ['维度', '得分', '评级', '说明']
        ]
        dimension_metrics.append(['环境(E)', f'{env_score:.1f}', self._get_score_status(env_score), '环境保护表现'])
        dimension_metrics.append(['社会(S)', f'{social_score:.1f}', self._get_score_status(social_score), '社会责任表现'])
        dimension_metrics.append(['治理(G)', f'{gov_score:.1f}', self._get_score_status(gov_score), '公司治理表现'])

        story.append(self._create_metric_table(dimension_metrics))

        story.append(PageBreak())

        # 环境维度分析
        story.append(self._create_section_title("环境维度详细分析", 2))

        env_metrics = data.get('environmental_metrics', {})
        if env_metrics:
            env_data = [['指标', '数值', '单位', '得分', '说明']]
            for name, metric in env_metrics.items():
                if hasattr(metric, '__dict__'):
                    value = getattr(metric, 'value', 0)
                    unit = getattr(metric, 'unit', '')
                    score = getattr(metric, 'score', 0)
                    name_cn = getattr(metric, 'name', name)
                    env_data.append([
                        name_cn,
                        f"{value or 0}",
                        unit,
                        f"{score or 0}",
                        ''
                    ])

            if len(env_data) > 1:
                story.append(self._create_metric_table(env_data))

        # 社会维度分析
        story.append(Spacer(1*cm, 1*cm))
        story.append(self._create_section_title("社会维度详细分析", 2))

        social_metrics = data.get('social_metrics', {})
        if social_metrics:
            social_data = [['指标', '数值', '单位', '得分', '说明']]
            for name, metric in social_metrics.items():
                if hasattr(metric, '__dict__'):
                    value = getattr(metric, 'value', 0)
                    unit = getattr(metric, 'unit', '')
                    score = getattr(metric, 'score', 0)
                    name_cn = getattr(metric, 'name', name)
                    social_data.append([
                        name_cn,
                        f"{value or 0}",
                        unit,
                        f"{score or 0}",
                        ''
                    ])

            if len(social_data) > 1:
                story.append(self._create_metric_table(social_data))

        # 治理维度分析
        story.append(Spacer(1*cm, 1*cm))
        story.append(self._create_section_title("治理维度详细分析", 2))

        gov_metrics = data.get('governance_metrics', {})
        if gov_metrics:
            gov_data = [['指标', '数值', '单位', '得分', '说明']]
            for name, metric in gov_metrics.items():
                if hasattr(metric, '__dict__'):
                    value = getattr(metric, 'value', 0)
                    unit = getattr(metric, 'unit', '')
                    score = getattr(metric, 'score', 0)
                    name_cn = getattr(metric, 'name', name)
                    gov_data.append([
                        name_cn,
                        f"{value or 0}",
                        unit,
                        f"{score or 0}",
                        ''
                    ])

            if len(gov_data) > 1:
                story.append(self._create_metric_table(gov_data))

        # 风险与建议
        story.append(PageBreak())
        story.append(self._create_section_title("风险识别与改进建议", 2))

        risks = data.get('risks', [])
        if risks:
            risk_data = [['风险类型', '等级', '描述', '建议']]
            for r in risks:
                risk_data.append([
                    r.get('type', ''),
                    r.get('level', ''),
                    r.get('description', ''),
                    r.get('suggestion', '')
                ])

            risk_table = Table(risk_data, colWidths=[4*cm, 3*cm, 8*cm, 8*cm])
            risk_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e67e22')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), self.font_bold),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fef5e7')]),
                ('FONTNAME', (0, 1), (-1, -1), self.font_chinese),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(risk_table)

        # 生成PDF
        doc.build(story)

        pdf_data = buffer.getvalue()
        buffer.close()

        return pdf_data

    def _get_score_status(self, score: float, threshold: float = None) -> str:
        """获取得分状态文本"""
        if threshold is None:
            threshold = 50

        if score >= threshold:
            return "良好"
        elif score >= threshold * 0.7:
            return "一般"
        else:
            return "较差"

    def _get_growth_status(self, growth: float) -> str:
        """获取增长率状态"""
        if growth > 20:
            return "高速增长"
        elif growth > 0:
            return "正增长"
        elif growth > -10:
            return "小幅下降"
        else:
            return "大幅下降"

    def _get_debt_status(self, debt_ratio: float) -> str:
        """获取资产负债率状态"""
        if debt_ratio < 40:
            return "偏低"
        elif debt_ratio < 60:
            return "适中"
        elif debt_ratio < 80:
            return "偏高"
        else:
            return "过高"

    def _get_ratio_status(self, ratio: float) -> str:
        """获取比率状态"""
        if ratio >= 1.5:
            return "良好"
        elif ratio >= 1.0:
            return "一般"
        else:
            return "偏低"

    def _get_risk_level_text(self, level: str) -> str:
        """获取风险等级文本"""
        level_map = {
            'low': '低风险',
            'medium': '中等风险',
            'high': '高风险',
            'unknown': '未知'
        }
        return level_map.get(level, '未知')

    def _generate_suggestions(self, financial: Dict[str, Any], risk: Dict[str, Any]) -> List[Dict[str, str]]:
        """生成战略发展建议"""
        suggestions = []

        health_score = financial.get('health_score', 0)
        risk_level = risk.get('risk_level', 'unknown')
        growth = financial.get('growth', {})
        revenue_growth = growth.get('revenue_growth', 0)

        # 根据健康度评分给出建议
        if health_score >= 80:
            suggestions.append({
                'title': '维持优势，持续增长',
                'desc': '企业财务状况健康，建议保持现有战略方向，同时探索新的增长点，可以考虑适度扩张业务规模。'
            })
        elif health_score >= 60:
            suggestions.append({
                'title': '优化运营，提升效率',
                'desc': '企业财务状况一般，建议加强成本管控，优化运营流程，提升核心业务的盈利能力。'
            })
        else:
            suggestions.append({
                'title': '风险管控优先',
                'desc': '当前财务状况需要重点关注，建议优先进行风险评估和控制，优化债务结构，确保资金链安全。'
            })

        # 根据风险等级给出建议
        if risk_level == 'high':
            suggestions.append({
                'title': '加强风险管理',
                'desc': '识别到多项高风险指标，建议建立完善的风险预警机制，定期评估关键风险因素，制定应急预案。'
            })

        # 根据增长率给出建议
        if revenue_growth < 10:
            suggestions.append({
                'title': '寻求增长突破',
                'desc': '营收增长放缓，建议开拓新市场、优化产品结构、提升服务质量，或寻求战略合作机会。'
            })
        elif revenue_growth > 20:
            suggestions.append({
                'title': '把握增长机遇',
                'desc': '营收高速增长，建议合理配置资源，确保增长质量，避免盲目扩张带来的风险。'
            })

        # 文旅行业特有建议
        suggestions.append({
            'title': '把握文旅复苏机遇',
            'desc': '随着旅游市场复苏，建议关注消费趋势变化，提升游客体验，开发差异化旅游产品，增强品牌竞争力。'
        })

        suggestions.append({
            'title': '数字化转型',
            'desc': '建议推进数字化建设，利用数据分析优化运营决策，提升线上营销能力，改善客户服务体验。'
        })

        return suggestions

    def generate_full_diagnostic_report(self, stock_code: str, data: Dict[str, Any],
                                         company_name: str = None, ai_insights: str = None) -> bytes:
        """
        生成完整诊断报告PDF（包含AI洞察）

        Args:
            stock_code: 股票代码
            data: 分析数据
            company_name: 公司名称
            ai_insights: AI智能洞察内容

        Returns:
            bytes: PDF文件的字节数据
        """
        # 将AI洞察添加到data中
        if ai_insights:
            data['ai_insights'] = ai_insights

        return self.generate_financial_report(stock_code, data, company_name)
