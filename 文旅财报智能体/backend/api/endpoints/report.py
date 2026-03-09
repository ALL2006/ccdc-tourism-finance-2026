"""
报告生成API端点

提供分析报告生成接口，支持：
- 文字版报告
- PDF报告导出
- Excel报告导出
- AI智能洞察
- 完整诊断报告导出
"""

from fastapi import APIRouter, Depends
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Any
import sys
from pathlib import Path
from typing import Annotated
from datetime import datetime
from urllib.parse import quote
import io

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.analysis.service import AnalysisService
from core.reports.pdf_generator import PDFReportGenerator
from core.reports.excel_generator import ExcelReportGenerator
from api.models import StockCodeRequest, ReportResponse, AIInsightsRequest, FullReportRequest
from api.exceptions import NotFoundException


# 创建全局服务实例
_service: AnalysisService | None = None
_pdf_generator: PDFReportGenerator | None = None
_excel_generator: ExcelReportGenerator | None = None


def get_service() -> AnalysisService:
    """获取AnalysisService实例"""
    global _service
    if _service is None:
        _service = AnalysisService()
    return _service


def get_pdf_generator() -> PDFReportGenerator:
    """获取PDF生成器实例"""
    global _pdf_generator
    if _pdf_generator is None:
        _pdf_generator = PDFReportGenerator()
    return _pdf_generator


def get_excel_generator() -> ExcelReportGenerator:
    """获取Excel生成器实例"""
    global _excel_generator
    if _excel_generator is None:
        _excel_generator = ExcelReportGenerator()
    return _excel_generator


router = APIRouter(prefix="/report", tags=["报告生成"])


@router.post(
    "/generate",
    response_model=ReportResponse,
    summary="生成分析报告",
    description="生成公司的文字版综合分析报告"
)
async def generate_report(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
) -> ReportResponse:
    """
    生成文字版分析报告

    报告内容包括：
    - 公司基本信息
    - 综合评价（健康度评分、风险等级、疫情恢复率）
    - 财务分析详情
    - 风险评估详情
    """
    try:
        # 先获取全面分析
        full_result = service.analyze_company(request.stock_code)

        if "error" in full_result:
            raise NotFoundException(full_result["error"])

        # 生成文字报告
        report_text = service.generate_report(request.stock_code)

        return ReportResponse(
            report=report_text,
            format="text",
            stock_code=request.stock_code,
            company_name=full_result["company"]["company_name"]
        )
    except (TypeError, KeyError, ValueError) as e:
        # 当数据不完整时返回错误
        raise NotFoundException(
            f"无法生成报告：数据不完整 ({str(e)})"
        )


@router.post(
    "/export/pdf",
    summary="导出PDF报告",
    description="导出公司的PDF格式分析报告"
)
async def export_pdf_report(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)],
    pdf_generator: Annotated[PDFReportGenerator, Depends(get_pdf_generator)]
) -> Response:
    """
    导出PDF报告

    生成专业的PDF格式分析报告，包含：
    - 综合评价
    - 财务分析详情
    - 风险评估
    - 数据来源说明
    """
    try:
        # 获取分析数据
        full_result = service.analyze_company(request.stock_code)

        if "error" in full_result:
            raise NotFoundException(full_result["error"])

        # 生成PDF
        company_name = full_result["company"]["company_name"]
        pdf_data = pdf_generator.generate_financial_report(
            request.stock_code,
            full_result,
            company_name
        )

        # 设置文件名（使用RFC 5987标准编码，解决中文乱码）
        filename = f"{company_name}_财务分析报告_{datetime.now().strftime('%Y%m%d')}.pdf"
        filename_encoded = quote(filename)

        # 返回PDF文件
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{filename_encoded}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出PDF失败：{str(e)}")


@router.post(
    "/export/excel",
    summary="导出Excel报告",
    description="导出公司的Excel格式分析报告"
)
async def export_excel_report(
    request: StockCodeRequest,
    service: Annotated[AnalysisService, Depends(get_service)],
    excel_generator: Annotated[ExcelReportGenerator, Depends(get_excel_generator)]
) -> Response:
    """
    导出Excel报告

    生成专业的Excel格式分析报告，包含：
    - 综合评价
    - 财务指标明细
    - 风险评估
    - 数据来源说明
    """
    try:
        # 获取分析数据
        full_result = service.analyze_company(request.stock_code)

        if "error" in full_result:
            raise NotFoundException(full_result["error"])

        # 生成Excel
        company_name = full_result["company"]["company_name"]
        excel_data = excel_generator.generate_financial_report(
            request.stock_code,
            full_result,
            company_name
        )

        # 设置文件名（使用RFC 5987标准编码，解决中文乱码）
        filename = f"{company_name}_财务分析报告_{datetime.now().strftime('%Y%m%d')}.xlsx"
        filename_encoded = quote(filename)

        # 返回Excel文件
        return Response(
            content=excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{filename_encoded}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出Excel失败：{str(e)}")


@router.post(
    "/export/esg/pdf",
    summary="导出ESG PDF报告",
    description="导出公司的ESG PDF分析报告"
)
async def export_esg_pdf_report(
    request: StockCodeRequest,
    pdf_generator: Annotated[PDFReportGenerator, Depends(get_pdf_generator)]
) -> Response:
    """
    导出ESG PDF报告

    生成专业的ESG分析PDF报告，包含：
    - ESG评级概要
    - 三维度详细分析
    - 风险识别与建议
    """
    try:
        # 导入ESG分析器
        from core.analysis.esg import ESGAnalyzer
        from data.config import get_db_path

        # 获取ESG数据
        analyzer = ESGAnalyzer(db_path=get_db_path())
        esg_result = analyzer.analyze(request.stock_code)

        if not esg_result.success:
            raise NotFoundException(esg_result.error)

        # 生成PDF
        company_name = esg_result.company_name
        pdf_data = pdf_generator.generate_esg_report(
            request.stock_code,
            esg_result.__dict__,
            company_name
        )

        # 设置文件名
        filename = f"{company_name}_ESG分析报告_{datetime.now().strftime('%Y%m%d')}.pdf"
        filename_utf8 = filename.encode('utf-8').decode('latin-1')
        filename_encoded = quote(filename)

        # 返回PDF文件
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{filename_encoded}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出ESG PDF失败：{str(e)}")


@router.post(
    "/export/esg/excel",
    summary="导出ESG Excel报告",
    description="导出公司的ESG Excel分析报告"
)
async def export_esg_excel_report(
    request: StockCodeRequest,
    excel_generator: Annotated[ExcelReportGenerator, Depends(get_excel_generator)]
) -> Response:
    """
    导出ESG Excel报告

    生成专业的ESG分析Excel报告，包含：
    - ESG评级概要
    - 三维度得分
    - 详细指标
    - 风险与建议
    """
    try:
        # 导入ESG分析器
        from core.analysis.esg import ESGAnalyzer
        from data.config import get_db_path

        # 获取ESG数据
        analyzer = ESGAnalyzer(db_path=get_db_path())
        esg_result = analyzer.analyze(request.stock_code)

        if not esg_result.success:
            raise NotFoundException(esg_result.error)

        # 生成Excel
        company_name = esg_result.company_name
        excel_data = excel_generator.generate_esg_report(
            request.stock_code,
            esg_result.__dict__,
            company_name
        )

        # 设置文件名（使用RFC 5987标准编码，解决中文乱码）
        filename = f"{company_name}_ESG分析报告_{datetime.now().strftime('%Y%m%d')}.xlsx"
        filename_encoded = quote(filename)

        # 返回Excel文件
        return Response(
            content=excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{filename_encoded}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出ESG Excel失败：{str(e)}")


# 导出对比报告
class ComparisonExportRequest(BaseModel):
    """对比报告导出请求"""
    stock_codes: List[str]
    report_type: str = "financial"  # financial, esg


@router.post(
    "/export/comparison/pdf",
    summary="导出对比PDF报告",
    description="导出多公司对比PDF报告"
)
async def export_comparison_pdf(
    request: ComparisonExportRequest,
    service: Annotated[AnalysisService, Depends(get_service)],
    pdf_generator: Annotated[PDFReportGenerator, Depends(get_pdf_generator)]
) -> Response:
    """
    导出对比PDF报告

    生成多公司对比分析PDF报告
    """
    try:
        # 获取对比数据
        comparison_result = service.analyze_companies(request.stock_codes)

        # 生成PDF（这里需要扩展PDF生成器支持对比报告）
        # 暂时使用第一个公司的报告模板
        if request.stock_codes:
            first_code = request.stock_codes[0]
            full_result = comparison_result["results"].get(first_code, {})
            company_name = full_result.get("company", {}).get("company_name", first_code)

            pdf_data = pdf_generator.generate_financial_report(
                first_code,
                full_result,
                company_name
            )

            # 设置文件名（使用RFC 5987标准编码，解决中文乱码）
            filename = f"多公司对比报告_{datetime.now().strftime('%Y%m%d')}.pdf"
            filename_encoded = quote(filename)

            return Response(
                content=pdf_data,
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f"attachment; filename*=UTF-8''{filename_encoded}"
                }
            )
        else:
            raise NotFoundException("请至少选择一家公司")

    except Exception as e:
        raise NotFoundException(f"导出对比PDF失败：{str(e)}")


@router.post(
    "/ai-insights",
    summary="获取AI智能洞察",
    description="基于企业数据生成AI深度分析和战略建议"
)
async def get_ai_insights(
    request: AIInsightsRequest,
    service: Annotated[AnalysisService, Depends(get_service)]
) -> Dict[str, Any]:
    """
    获取AI智能洞察

    基于企业财务数据、风险评估、ESG分析等多维度数据，
    生成深度分析和战略发展建议。

    包含内容：
    - 财务健康度综合分析
    - 风险预警与应对建议
    - 发展机会识别
    - 战略发展建议
    """
    try:
        # 获取全面分析数据
        full_result = service.analyze_company(request.stock_code)
        if "error" in full_result:
            raise NotFoundException(full_result["error"])

        company_name = full_result.get("company", {}).get("company_name", request.stock_code)
        financial = full_result.get("financial", {})
        risk = full_result.get("risk", {})

        # 获取ESG数据
        esg_data = None
        try:
            from core.analysis.esg import ESGAnalyzer
            from data.config import get_db_path
            analyzer = ESGAnalyzer(db_path=get_db_path())
            esg_result = analyzer.analyze(request.stock_code)
            if esg_result.success:
                esg_data = {
                    "total_score": esg_result.total_score,
                    "environmental_score": esg_result.environmental_score,
                    "social_score": esg_result.social_score,
                    "governance_score": esg_result.governance_score,
                    "level": esg_result.level
                }
        except Exception:
            pass

        # 构建分析上下文
        context = f"""
## 企业名称：{company_name}
## 股票代码：{request.stock_code}

### 财务健康度
- 健康度评分：{financial.get('health_score', 'N/A')}
- 健康度等级：{financial.get('health_level', 'N/A')}

### 盈利能力
- ROE（净资产收益率）：{financial.get('profitability', {}).get('roe', 'N/A')}%
- ROA（总资产收益率）：{financial.get('profitability', {}).get('roa', 'N/A')}%

### 偿债能力
- 资产负债率：{financial.get('solvency', {}).get('debt_ratio', 'N/A')}%
- 流动比率：{financial.get('solvency', {}).get('current_ratio', 'N/A')}

### 成长能力
- 营收增长率：{financial.get('growth', {}).get('revenue_growth', 'N/A')}%
- 利润增长率：{financial.get('growth', {}).get('profit_growth', 'N/A')}%

### 风险评估
- 风险等级：{risk.get('risk_level', 'N/A')}
- 风险点数量：{risk.get('risk_count', 0)}
"""

        if esg_data:
            context += f"""
### ESG评估
- ESG总分：{esg_data.get('total_score', 'N/A')}
- 环境(E)得分：{esg_data.get('environmental_score', 'N/A')}
- 社会(S)得分：{esg_data.get('social_score', 'N/A')}
- 治理(G)得分：{esg_data.get('governance_score', 'N/A')}
- ESG等级：{esg_data.get('level', 'N/A')}
"""

        # 使用LLM生成AI洞察
        try:
            from core.llm.config import LLMConfig

            system_prompt = """你是一位专业的企业财务分析师和战略顾问，专注于文旅行业分析。
请基于提供的企业数据，生成一份专业、全面的企业诊断分析报告。

你的分析应该包含以下内容：
1. **综合健康评估**：对企业当前财务状况的整体判断
2. **核心优势分析**：识别企业的主要竞争优势和亮点
3. **风险预警**：指出需要关注的风险点及应对建议
4. **发展机会**：基于行业趋势和企业特点，分析潜在的发展机会
5. **战略建议**：给出3-5条具体、可执行的战略发展建议

请用专业但易懂的语言撰写，避免过于技术性的表述。
分析要客观、具体，避免泛泛而谈。
每部分建议控制在100-150字。"""

            user_prompt = f"请分析以下文旅企业的财务状况并给出专业诊断建议：\n\n{context}"

            insights = LLMConfig.chat_simple(user_prompt, system_prompt)

            return {
                "success": True,
                "insights": insights,
                "company_name": company_name,
                "stock_code": request.stock_code,
                "generated_at": datetime.now().isoformat()
            }

        except Exception as e:
            # LLM不可用时的降级处理
            fallback_insights = generate_fallback_insights(company_name, financial, risk, esg_data)
            return {
                "success": True,
                "insights": fallback_insights,
                "company_name": company_name,
                "stock_code": request.stock_code,
                "generated_at": datetime.now().isoformat(),
                "fallback": True,
                "message": "AI服务暂不可用，已生成基础分析报告"
            }

    except Exception as e:
        raise NotFoundException(f"生成AI洞察失败：{str(e)}")


def generate_fallback_insights(
    company_name: str,
    financial: Dict[str, Any],
    risk: Dict[str, Any],
    esg_data: Dict[str, Any] | None
) -> str:
    """生成降级版洞察（当LLM不可用时）"""
    insights = f"## {company_name} 企业诊断分析报告\n\n"

    # 综合健康评估
    health_score = financial.get('health_score', 0)
    health_level = financial.get('health_level', 'unknown')
    insights += "### 一、综合健康评估\n"
    if health_score >= 80:
        insights += f"企业当前财务状况健康，健康度评分{health_score:.1f}分，属于优秀水平。各项财务指标表现良好，具备较强的抗风险能力。\n\n"
    elif health_score >= 60:
        insights += f"企业财务状况一般，健康度评分{health_score:.1f}分。部分指标需要关注，建议加强财务管理。\n\n"
    else:
        insights += f"企业财务状况需要重点关注，健康度评分{health_score:.1f}分。存在多项风险指标，建议尽快采取改善措施。\n\n"

    # 核心优势
    insights += "### 二、核心优势\n"
    roe = financial.get('profitability', {}).get('roe', 0)
    if roe > 10:
        insights += f"- 盈利能力较强：ROE达到{roe:.1f}%，高于行业平均水平\n"
    revenue_growth = financial.get('growth', {}).get('revenue_growth', 0)
    if revenue_growth > 10:
        insights += f"- 营收增长稳健：同比增长{revenue_growth:.1f}%，发展势头良好\n"
    current_ratio = financial.get('solvency', {}).get('current_ratio', 0)
    if current_ratio > 1.5:
        insights += f"- 流动资金充足：流动比率{current_ratio:.2f}，短期偿债能力强\n"

    # 风险预警
    insights += "\n### 三、风险预警\n"
    risk_level = risk.get('risk_level', 'unknown')
    risk_count = risk.get('risk_count', 0)
    if risk_level == 'high':
        insights += f"当前风险等级较高，识别到{risk_count}项风险指标，建议重点关注：\n"
        insights += "- 加强现金流管理，确保资金链安全\n"
        insights += "- 优化债务结构，降低财务杠杆\n"
    elif risk_level == 'medium':
        insights += f"当前存在{risk_count}项中等风险，建议持续关注相关指标变化。\n"
    else:
        insights += "当前整体风险可控，各项风险指标处于较低水平。\n"

    # 发展建议
    insights += "\n### 四、战略建议\n"
    insights += "1. 持续优化主营业务结构，提升核心盈利能力\n"
    insights += "2. 加强成本管控，提高运营效率\n"
    insights += "3. 关注行业政策变化，把握发展机遇\n"
    insights += "4. 完善风险管理体系，建立预警机制\n"

    return insights


@router.post(
    "/export/full",
    summary="导出完整诊断报告",
    description="导出包含AI分析的完整企业诊断报告PDF"
)
async def export_full_report(
    request: FullReportRequest,
    service: Annotated[AnalysisService, Depends(get_service)],
    pdf_generator: Annotated[PDFReportGenerator, Depends(get_pdf_generator)]
) -> Response:
    """
    导出完整诊断报告

    生成包含多个模块的完整企业诊断报告，可选择是否包含AI智能分析。

    支持的模块：
    - company_info: 企业基本信息
    - health_overview: 健康度评估
    - financial_analysis: 财务深度分析
    - risk_assessment: 风险评估报告
    - esg_evaluation: ESG可持续发展
    - industry_comparison: 行业对标分析
    - ai_insights: AI智能洞察
    - development_suggestions: 发展建议
    """
    try:
        # 获取分析数据
        full_result = service.analyze_company(request.stock_code)
        if "error" in full_result:
            raise NotFoundException(full_result["error"])

        company_name = full_result.get("company", {}).get("company_name", request.stock_code)
        financial = full_result.get("financial", {})
        risk = full_result.get("risk", {})

        # 获取ESG数据
        esg_data = None
        try:
            from core.analysis.esg import ESGAnalyzer
            from data.config import get_db_path
            analyzer = ESGAnalyzer(db_path=get_db_path())
            esg_result = analyzer.analyze(request.stock_code)
            if esg_result.success:
                esg_data = {
                    "total_score": esg_result.total_score,
                    "environmental_score": esg_result.environmental_score,
                    "social_score": esg_result.social_score,
                    "governance_score": esg_result.governance_score,
                    "level": esg_result.level
                }
        except Exception:
            pass

        # 生成AI洞察（如果请求包含AI分析）
        ai_insights = None
        if request.include_ai:
            try:
                from core.llm.config import LLMConfig

                # 构建详细的分析上下文
                context = f"""
企业：{company_name}
股票代码：{request.stock_code}

财务健康度：
- 健康度评分：{financial.get('health_score', 0):.1f}
- 健康度等级：{financial.get('health_level', '未知')}

盈利能力：
- ROE：{financial.get('profitability', {}).get('roe', 0):.2f}%
- ROA：{financial.get('profitability', {}).get('roa', 0):.2f}%

偿债能力：
- 资产负债率：{financial.get('solvency', {}).get('debt_ratio', 0):.2f}%
- 流动比率：{financial.get('solvency', {}).get('current_ratio', 0):.2f}

成长能力：
- 营收增长率：{financial.get('growth', {}).get('revenue_growth', 0):.2f}%

风险评估：
- 风险等级：{risk.get('risk_level', '未知')}
- 风险点数量：{risk.get('risk_count', 0)}
"""

                if esg_data:
                    context += f"""
ESG评估：
- ESG总分：{esg_data.get('total_score', 0):.1f}
- 环境(E)：{esg_data.get('environmental_score', 0):.1f}
- 社会(S)：{esg_data.get('social_score', 0):.1f}
- 治理(G)：{esg_data.get('governance_score', 0):.1f}
"""

                system_prompt = """你是一位专业的文旅行业财务分析师和战略顾问。
请基于提供的企业数据，生成一份全面的企业诊断分析报告。

你的报告应包含以下内容（使用中文）：

## 一、综合健康评估
对企业当前财务状况的整体判断，分析健康度评分的含义。

## 二、核心优势分析
识别企业的主要竞争优势和亮点（2-3点）。

## 三、风险预警
指出需要关注的风险点及应对建议（2-3点）。

## 四、发展机会
基于文旅行业趋势和企业特点，分析潜在的发展机会。

## 五、战略建议
给出3-5条具体、可执行的战略发展建议。

请用专业但易懂的语言撰写，每部分控制在100-150字。"""

                user_prompt = f"请分析以下文旅企业并生成诊断报告：\n{context}"
                ai_insights = LLMConfig.chat_simple(user_prompt, system_prompt)
            except Exception as e:
                # LLM不可用时，使用本地生成的洞察
                ai_insights = generate_fallback_insights(company_name, financial, risk, esg_data)

        # 生成PDF（使用完整诊断报告方法）
        pdf_data = pdf_generator.generate_full_diagnostic_report(
            request.stock_code,
            full_result,
            company_name,
            ai_insights
        )

        # 设置文件名
        filename = f"{company_name}_完整诊断报告_{datetime.now().strftime('%Y%m%d')}.pdf"
        filename_utf8 = filename.encode('utf-8').decode('latin-1')
        filename_encoded = quote(filename)

        # 返回PDF文件
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{filename_encoded}"
            }
        )

    except Exception as e:
        raise NotFoundException(f"导出完整报告失败：{str(e)}")


# 导入Pydantic模型
from pydantic import BaseModel
# Force reload
