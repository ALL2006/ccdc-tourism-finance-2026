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
    面向管理员视角，展示完整的数据资产分布情况
    """
    try:
        import sqlite3

        repo = FinanceRepository()
        db_path = repo.db_path

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # 所有数据表列表（按记录数展示用）
        all_tables = [
            "financial_data", "stock_prices", "quarterly_data",
            "balance_sheet", "income_statement", "cash_flow_statement",
            "financial_indicators", "dividend_history", "esg_data", "esg_benchmarks",
            "conversations"
        ]

        # ========== 1. 各公司在所有表中的总记录数 ==========
        # 统计每个公司在所有数据表中的记录总数
        company_stats = []
        cursor.execute("SELECT stock_code, company_name FROM companies")
        companies = cursor.fetchall()

        for company in companies:
            total_count = 0
            for table in all_tables:
                if table in ["esg_benchmarks", "conversations"]:
                    # 这些表可能没有 stock_code 字段，跳过
                    continue
                try:
                    cursor.execute(
                        f"SELECT COUNT(*) FROM {table} WHERE stock_code = ?",
                        (company['stock_code'],)
                    )
                    total_count += cursor.fetchone()[0]
                except:
                    pass
            company_stats.append({
                'company_name': company['company_name'],
                'record_count': total_count
            })

        # 按记录数降序排列
        company_stats.sort(key=lambda x: x['record_count'], reverse=True)

        # ========== 2. 各数据表记录数分布 ==========
        # 统计每张表的记录数，让管理员了解数据资产构成
        table_distribution = []
        table_display_names = {
            "financial_data": "核心财务数据",
            "stock_prices": "股票行情",
            "quarterly_data": "季度财务数据",
            "balance_sheet": "资产负债表",
            "income_statement": "利润表",
            "cash_flow_statement": "现金流量表",
            "financial_indicators": "财务指标",
            "dividend_history": "分红历史",
            "esg_data": "ESG数据",
            "esg_benchmarks": "ESG基准",
            "conversations": "对话记录"
        }

        for table in all_tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                table_distribution.append({
                    'table_name': table_display_names.get(table, table),
                    'count': count
                })
            except:
                table_distribution.append({
                    'table_name': table_display_names.get(table, table),
                    'count': 0
                })

        # 按记录数降序排列
        table_distribution.sort(key=lambda x: x['count'], reverse=True)

        # ========== 3. 各年度财务报告数量分布 ==========
        # 统计财务数据表中按报告日期年份分组的记录数量
        cursor.execute("""
            SELECT substr(report_date, 1, 4) as year, COUNT(*) as count
            FROM financial_data
            WHERE report_date IS NOT NULL AND report_date != ''
            GROUP BY year
            ORDER BY year
        """)
        year_distribution = [dict(row) for row in cursor.fetchall()]

        conn.close()

        return {
            "company_stats": company_stats,
            "table_distribution": table_distribution,
            "year_distribution": year_distribution,
            # 添加图表说明
            "chart_descriptions": {
                "company_stats": {
                    "title": "各公司数据记录数",
                    "description": "统计每个公司在所有数据表中的记录总数，反映数据覆盖均衡度"
                },
                "table_distribution": {
                    "title": "数据表记录分布",
                    "description": "展示各数据表的记录数量，了解数据资产构成"
                },
                "year_distribution": {
                    "title": "财务报告年度分布",
                    "description": "按年份统计财务报告数量，反映数据的时间覆盖范围"
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")
