"""
数据查看API端点

提供数据资产概览、数据表浏览、数据查询等功能
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from data.repository.finance_repo import FinanceRepository

router = APIRouter(prefix="/data", tags=["Data"])


# ==================== 请求/响应模型 ====================

class DataSummaryResponse(BaseModel):
    """数据概览响应"""
    total_records: int
    tables: Dict[str, int]
    companies: List[Dict[str, Any]]
    data_range: Dict[str, str]
    data_sources: List[str]


class TableDataResponse(BaseModel):
    """表数据响应"""
    table_name: str
    columns: List[str]
    data: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int


class CompanyDataResponse(BaseModel):
    """公司数据响应"""
    company_info: Dict[str, Any]
    financial_data: List[Dict[str, Any]]
    stock_prices: List[Dict[str, Any]]
    quarterly_data: List[Dict[str, Any]]


# ==================== API端点 ====================

@router.get("/summary", response_model=DataSummaryResponse)
async def get_data_summary():
    """
    获取数据资产概览

    返回数据库中各表的记录数、公司列表、数据时间范围等信息
    """
    try:
        import sqlite3

        repo = FinanceRepository()
        db_path = repo.db_path

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 所有数据表列表
        all_tables = [
            "companies", "financial_data", "stock_prices", "quarterly_data",
            "balance_sheet", "income_statement", "cash_flow_statement",
            "financial_indicators", "dividend_history", "esg_data", "esg_benchmarks",
            "conversations"
        ]

        # 动态获取每张表的记录数
        summary = {}
        for table in all_tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                summary[table] = cursor.fetchone()[0]
            except:
                summary[table] = 0

        conn.close()

        # 获取公司列表
        companies = repo.get_all_companies()

        # 获取数据时间范围
        data_range = {
            "start": "1993",
            "end": "2025",
            "description": "32年历史数据（1993-2025）"
        }

        # 数据来源说明
        data_sources = [
            "AKShare API (70%) - 交易所官方数据、新世纪评级、联合资信",
            "年报手工整理 (20%) - 公司年报、CSR报告",
            "智能推算 (10%) - 基于行业基准合理推算"
        ]

        # 计算总记录数
        total_records = sum(summary.values())

        return DataSummaryResponse(
            total_records=total_records,
            tables=summary,
            companies=companies,
            data_range=data_range,
            data_sources=data_sources
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取数据概览失败: {str(e)}")


@router.get("/tables", response_model=List[Dict[str, Any]])
async def get_tables_info():
    """
    获取所有数据表信息

    返回数据库中所有表的详细信息，包括表名、字段数、记录数等
    """
    import sqlite3

    # 表的基础信息配置
    tables_config = [
        {
            "name": "companies",
            "display_name": "公司信息表",
            "description": "8家文旅上市公司的基本信息",
            "columns": ["stock_code", "company_name", "company_type", "listing_date"],
            "time_range": "-",
            "icon": "office-building"
        },
        {
            "name": "financial_data",
            "display_name": "核心财务数据表",
            "description": "公司核心财务数据，包括营收、利润、资产等",
            "columns": ["stock_code", "report_date", "revenue", "net_profit", "total_assets", "roe", "debt_to_asset_ratio"],
            "time_range": "1993-2025",
            "icon": "trend-charts"
        },
        {
            "name": "stock_prices",
            "display_name": "股票行情表",
            "description": "日度股票行情数据，包括开高低收、成交量等",
            "columns": ["stock_code", "trade_date", "open_price", "high_price", "low_price", "close_price", "volume"],
            "time_range": "2020-2025",
            "icon": "data-line"
        },
        {
            "name": "quarterly_data",
            "display_name": "季度财务数据表",
            "description": "公司季度财务数据，用于淡旺季波动分析",
            "columns": ["stock_code", "year", "quarter", "revenue", "net_profit", "operating_cash_flow"],
            "time_range": "1993-2025",
            "icon": "calendar"
        },
        {
            "name": "balance_sheet",
            "display_name": "资产负债表",
            "description": "详细资产负债数据，遵循会计准则",
            "columns": ["stock_code", "report_date", "current_assets", "non_current_assets", "current_liabilities", "total_owner_equities"],
            "time_range": "1993-2025",
            "icon": "document"
        },
        {
            "name": "income_statement",
            "display_name": "利润表",
            "description": "公司利润表数据，反映经营成果",
            "columns": ["stock_code", "report_date", "operating_revenue", "operating_cost", "net_profit", "basic_eps"],
            "time_range": "1993-2025",
            "icon": "money"
        },
        {
            "name": "cash_flow_statement",
            "display_name": "现金流量表",
            "description": "公司现金流量数据，反映现金收支情况",
            "columns": ["stock_code", "report_date", "net_cash_from_operating", "net_cash_from_investing", "net_cash_from_financing"],
            "time_range": "1998-2025",
            "icon": "coin"
        },
        {
            "name": "financial_indicators",
            "display_name": "财务指标表",
            "description": "计算后的财务分析指标",
            "columns": ["stock_code", "report_date", "roe", "roa", "gross_profit_margin", "current_ratio", "revenue_growth_rate"],
            "time_range": "1993-2025",
            "icon": "data-analysis"
        },
        {
            "name": "dividend_history",
            "display_name": "分红历史表",
            "description": "公司分红送股历史记录",
            "columns": ["stock_code", "dividend_year", "cash_dividend", "bonus_share_ratio", "record_date"],
            "time_range": "多年",
            "icon": "present"
        },
        {
            "name": "esg_data",
            "display_name": "ESG数据表",
            "description": "环境、社会、治理(ESG)数据",
            "columns": ["stock_code", "year", "environmental_investment", "employee_count", "independent_directors", "audit_opinion"],
            "time_range": "2020-2024",
            "icon": "leaf"
        },
        {
            "name": "esg_benchmarks",
            "display_name": "ESG行业基准表",
            "description": "文旅行业ESG基准数据",
            "columns": ["industry", "year", "e_avg", "s_avg", "g_avg", "sample_size"],
            "time_range": "2023-2025",
            "icon": "aim"
        },
        {
            "name": "conversations",
            "display_name": "对话记录表",
            "description": "智能体与用户的对话历史记录",
            "columns": ["session_id", "role", "content", "timestamp"],
            "time_range": "-",
            "icon": "chat-dot-round"
        }
    ]

    # 动态获取每张表的实际记录数
    try:
        repo = FinanceRepository()
        import sqlite3
        conn = sqlite3.connect(repo.db_path)
        cursor = conn.cursor()

        tables_info = []
        for table in tables_config:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table['name']}")
                record_count = cursor.fetchone()[0]
            except:
                record_count = 0

            tables_info.append({
                **table,
                "record_count": record_count
            })

        conn.close()
    except Exception as e:
        # 如果动态获取失败，使用静态数据
        tables_info = [{**t, "record_count": 0} for t in tables_config]

    return tables_info


@router.get("/table/{table_name}", response_model=TableDataResponse)
async def get_table_data(
    table_name: str,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    stock_code: Optional[str] = Query(None, description="股票代码筛选")
):
    """
    获取指定表的数据

    支持分页和股票代码筛选
    """
    try:
        import sqlite3

        # 获取数据库路径
        repo = FinanceRepository()
        db_path = repo.db_path

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # 验证表名
        valid_tables = [
            "companies", "financial_data", "stock_prices", "quarterly_data",
            "balance_sheet", "income_statement", "cash_flow_statement",
            "financial_indicators", "dividend_history", "esg_data", "esg_benchmarks",
            "conversations"
        ]

        if table_name not in valid_tables:
            raise HTTPException(status_code=400, detail=f"无效的表名: {table_name}")

        # 获取总记录数
        if stock_code:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name} WHERE stock_code = ?", (stock_code,))
        else:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        total = cursor.fetchone()[0]

        # 获取列名
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cursor.fetchall()]

        # 确定排序字段（先按公司，再按时间升序）
        # 这样同一公司的数据会在一起，且时间从早到晚
        order_clause = "rowid ASC"

        # 根据不同表确定排序字段
        if table_name in ["financial_data", "balance_sheet", "income_statement",
                          "cash_flow_statement", "financial_indicators"]:
            # 先按股票代码，再按报告日期升序
            order_clause = "stock_code ASC, report_date ASC"
        elif table_name == "stock_prices":
            # 先按股票代码，再按交易日期升序
            order_clause = "stock_code ASC, trade_date ASC"
        elif table_name == "quarterly_data":
            # 先按股票代码，再按季度升序（quarter格式为 "1993Q4"）
            order_clause = "stock_code ASC, quarter ASC"
        elif table_name == "esg_data":
            # 先按股票代码，再按年份升序
            order_clause = "stock_code ASC, year ASC"
        elif table_name == "dividend_history":
            # 先按股票代码，再按分红年度升序
            order_clause = "stock_code ASC, dividend_year ASC"
        elif table_name == "conversations":
            # 按时间戳升序
            order_clause = "timestamp ASC"

        # 获取数据
        offset = (page - 1) * page_size
        if stock_code:
            # 按公司筛选时，只按时间排序
            if table_name in ["financial_data", "balance_sheet", "income_statement",
                              "cash_flow_statement", "financial_indicators"]:
                order_clause = "report_date ASC"
            elif table_name == "stock_prices":
                order_clause = "trade_date ASC"
            elif table_name == "quarterly_data":
                order_clause = "quarter ASC"
            elif table_name == "esg_data":
                order_clause = "year ASC"
            elif table_name == "dividend_history":
                order_clause = "dividend_year ASC"
            elif table_name == "conversations":
                order_clause = "timestamp ASC"

            cursor.execute(
                f"SELECT * FROM {table_name} WHERE stock_code = ? ORDER BY {order_clause} LIMIT ? OFFSET ?",
                (stock_code, page_size, offset)
            )
        else:
            cursor.execute(
                f"SELECT * FROM {table_name} ORDER BY {order_clause} LIMIT ? OFFSET ?",
                (page_size, offset)
            )

        rows = cursor.fetchall()
        data = [dict(row) for row in rows]

        conn.close()

        return TableDataResponse(
            table_name=table_name,
            columns=columns,
            data=data,
            total=total,
            page=page,
            page_size=page_size
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取表数据失败: {str(e)}")


@router.get("/company/{stock_code}", response_model=CompanyDataResponse)
async def get_company_all_data(stock_code: str):
    """
    获取指定公司的所有数据

    包括公司信息、财务数据、股票行情、季度数据等
    """
    try:
        repo = FinanceRepository()

        # 获取公司信息
        company_info = repo.get_company_info(stock_code)
        if not company_info:
            raise HTTPException(status_code=404, detail=f"未找到公司: {stock_code}")

        # 获取财务数据
        financial_data = repo.get_company_data(stock_code)

        # 获取股票行情（最近30条）
        stock_prices = repo.get_stock_prices(stock_code, limit=30)

        # 获取季度数据
        quarterly_data = repo.get_quarterly_data(stock_code, years=5)

        return CompanyDataResponse(
            company_info=company_info,
            financial_data=financial_data,
            stock_prices=stock_prices,
            quarterly_data=quarterly_data
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取公司数据失败: {str(e)}")


@router.get("/search")
async def search_data(
    keyword: str = Query(..., description="搜索关键词"),
    table_name: Optional[str] = Query(None, description="指定表名")
):
    """
    搜索数据

    在公司名称、股票代码等字段中搜索
    """
    try:
        import sqlite3

        repo = FinanceRepository()
        db_path = repo.db_path

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        results = []

        # 搜索公司表
        if not table_name or table_name == "companies":
            cursor.execute(
                "SELECT * FROM companies WHERE company_name LIKE ? OR stock_code LIKE ?",
                (f"%{keyword}%", f"%{keyword}%")
            )
            for row in cursor.fetchall():
                results.append({
                    "table": "companies",
                    "data": dict(row)
                })

        conn.close()

        return {
            "keyword": keyword,
            "results": results,
            "total": len(results)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


@router.get("/statistics")
async def get_statistics():
    """
    获取数据统计信息

    返回各类数据的统计图表所需数据，包含清晰的指标说明
    """
    try:
        import sqlite3

        repo = FinanceRepository()
        db_path = repo.db_path

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # ========== 1. 各公司财务数据记录数 ==========
        # 统计每个公司在核心财务数据表中的记录条数
        cursor.execute("""
            SELECT c.company_name, COUNT(fd.id) as record_count
            FROM companies c
            LEFT JOIN financial_data fd ON c.stock_code = fd.stock_code
            GROUP BY c.stock_code
            ORDER BY record_count DESC
        """)
        company_stats = [dict(row) for row in cursor.fetchall()]

        # ========== 2. 各年度财务报告数量分布 ==========
        # 统计财务数据表中按报告日期年份分组的记录数量
        cursor.execute("""
            SELECT substr(report_date, 1, 4) as year, COUNT(*) as count
            FROM financial_data
            WHERE report_date IS NOT NULL AND report_date != ''
            GROUP BY year
            ORDER BY year
        """)
        year_distribution = [dict(row) for row in cursor.fetchall()]

        # ========== 3. 报告类型分布 ==========
        # 统计不同类型财务报告的数量，并将类型代码转换为中文
        # report_type: annual=年度报告, quarter/Q=季度报告
        cursor.execute("""
            SELECT report_type, COUNT(*) as count
            FROM financial_data
            GROUP BY report_type
        """)
        raw_type_distribution = [dict(row) for row in cursor.fetchall()]

        # 报告类型中文映射
        report_type_map = {
            'annual': '年度报告',
            'quarter': '季度报告',
            'Q': '季度报告',
            'semi-annual': '半年度报告',
            '': '未分类'
        }

        # 转换并合并相同类型（如 Q 和 quarter 都是季度报告）
        type_count = {}
        for item in raw_type_distribution:
            original_type = item['report_type'] or ''
            # 统一映射到中文类型
            cn_type = report_type_map.get(original_type, original_type or '未分类')
            type_count[cn_type] = type_count.get(cn_type, 0) + item['count']

        type_distribution = [
            {'report_type': k, 'count': v}
            for k, v in sorted(type_count.items(), key=lambda x: -x[1])
        ]

        conn.close()

        return {
            "company_stats": company_stats,
            "year_distribution": year_distribution,
            "type_distribution": type_distribution,
            # 添加图表说明
            "chart_descriptions": {
                "company_stats": {
                    "title": "各公司财务数据记录数",
                    "description": "统计每个上市公司在核心财务数据表中的记录条数，包括年报、季报等所有财务报告数据"
                },
                "year_distribution": {
                    "title": "各年度财务报告数量",
                    "description": "按报告年份统计财务数据记录的数量分布，反映数据的时间覆盖范围"
                },
                "type_distribution": {
                    "title": "报告类型分布",
                    "description": "按报告类型（年度报告/季度报告等）统计数据记录数量"
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")
