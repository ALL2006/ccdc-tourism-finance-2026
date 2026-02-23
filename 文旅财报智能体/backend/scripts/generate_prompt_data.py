"""
生成Prompt数据文件

从数据库提取数据，生成预处理好的JSON文件，供多Agent服务使用。
运行方式：python scripts/generate_prompt_data.py
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any

# 项目路径配置
SCRIPT_DIR = Path(__file__).parent
BACKEND_DIR = SCRIPT_DIR.parent
DATA_DIR = BACKEND_DIR / "data" / "database"
DB_PATH = DATA_DIR / "tourism_finance.db"
OUTPUT_DIR = BACKEND_DIR / "core" / "llm" / "prompt_data"


def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def generate_company_info(conn: sqlite3.Connection) -> Dict[str, Any]:
    """生成公司基本信息"""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT stock_code, company_name, company_type, industry
        FROM companies
        ORDER BY company_type, company_name
    """)
    rows = cursor.fetchall()

    companies = []
    for row in rows:
        companies.append({
            "stock_code": row["stock_code"],
            "company_name": row["company_name"],
            "company_type": row["company_type"],
            "industry": row["industry"] or "文旅行业"
        })

    return {"companies": companies}


def generate_finance_data(conn: sqlite3.Connection, years: int = 5) -> Dict[str, Any]:
    """生成财务数据（最近N年）"""
    cursor = conn.cursor()

    # 计算起始年份
    current_year = datetime.now().year
    start_year = current_year - years + 1

    # 获取公司信息用于关联
    cursor.execute("SELECT stock_code, company_name FROM companies")
    company_map = {row["stock_code"]: row["company_name"] for row in cursor.fetchall()}

    # 1. 财务核心指标
    financial_data = []
    cursor.execute("""
        SELECT
            fi.stock_code,
            fi.report_date,
            fi.roe,
            fi.roa,
            fi.gross_profit_margin,
            fi.net_profit_margin,
            fi.debt_to_asset_ratio,
            fi.current_ratio,
            fi.quick_ratio,
            fi.revenue_growth_rate,
            fi.profit_growth_rate,
            fd.revenue,
            fd.net_profit,
            fd.total_assets,
            fd.total_liabilities
        FROM financial_indicators fi
        LEFT JOIN financial_data fd
            ON fi.stock_code = fd.stock_code
            AND fi.report_date = fd.report_date
        WHERE fi.report_type = 'annual'
            AND CAST(substr(fi.report_date, 1, 4) AS INTEGER) >= ?
        ORDER BY fi.stock_code, fi.report_date DESC
    """, (start_year,))

    for row in cursor.fetchall():
        stock_code = row["stock_code"]
        financial_data.append({
            "stock_code": stock_code,
            "company_name": company_map.get(stock_code, "未知公司"),
            "report_date": row["report_date"],
            "revenue": row["revenue"],
            "net_profit": row["net_profit"],
            "total_assets": row["total_assets"],
            "total_liabilities": row["total_liabilities"],
            "roe": round(row["roe"], 2) if row["roe"] else None,
            "roa": round(row["roa"], 2) if row["roa"] else None,
            "gross_profit_margin": round(row["gross_profit_margin"], 2) if row["gross_profit_margin"] else None,
            "net_profit_margin": round(row["net_profit_margin"], 2) if row["net_profit_margin"] else None,
            "debt_to_asset_ratio": round(row["debt_to_asset_ratio"], 2) if row["debt_to_asset_ratio"] else None,
            "current_ratio": round(row["current_ratio"], 2) if row["current_ratio"] else None,
            "quick_ratio": round(row["quick_ratio"], 2) if row["quick_ratio"] else None,
            "revenue_growth_rate": round(row["revenue_growth_rate"], 2) if row["revenue_growth_rate"] else None,
            "profit_growth_rate": round(row["profit_growth_rate"], 2) if row["profit_growth_rate"] else None
        })

    # 2. ESG数据
    esg_data = []
    cursor.execute("""
        SELECT
            stock_code,
            year,
            e_score,
            s_score,
            g_score,
            esg_score,
            esg_rating
        FROM esg_data
        WHERE year >= ?
        ORDER BY stock_code, year DESC
    """, (start_year,))

    for row in cursor.fetchall():
        stock_code = row["stock_code"]
        esg_data.append({
            "stock_code": stock_code,
            "company_name": company_map.get(stock_code, "未知公司"),
            "year": row["year"],
            "e_score": round(row["e_score"], 2) if row["e_score"] else None,
            "s_score": round(row["s_score"], 2) if row["s_score"] else None,
            "g_score": round(row["g_score"], 2) if row["g_score"] else None,
            "total_score": round(row["esg_score"], 2) if row["esg_score"] else None,
            "grade": row["esg_rating"]
        })

    # 3. 行业基准值
    benchmarks = {
        "roe_baseline": 10.0,
        "gross_margin_baseline": 27.85,
        "debt_ratio_baseline": 61.0,
        "current_ratio_baseline": 1.5,
        "revenue_growth_baseline": 10.0,
        "esg_excellent_threshold": 80.0,
        "esg_good_threshold": 60.0,
        "data_source": "新世纪评级、联合资信2024年文旅行业报告"
    }

    return {
        "financial_data": financial_data,
        "esg_data": esg_data,
        "benchmarks": benchmarks,
        "data_time_range": f"{start_year}-{current_year}",
        "generated_at": datetime.now().isoformat()
    }


def generate_market_data(conn: sqlite3.Connection, months: int = 6) -> Dict[str, Any]:
    """生成行情数据（最近N个月）"""
    cursor = conn.cursor()

    # 计算起始日期
    end_date = datetime.now()
    start_date = end_date - timedelta(days=months * 30)
    start_date_str = start_date.strftime("%Y-%m-%d")

    # 获取公司信息
    cursor.execute("SELECT stock_code, company_name FROM companies")
    company_map = {row["stock_code"]: row["company_name"] for row in cursor.fetchall()}

    # 获取股价数据
    stock_prices = []
    cursor.execute("""
        SELECT
            stock_code,
            trade_date,
            open_price,
            high_price,
            low_price,
            close_price,
            volume,
            amount,
            change_pct,
            turnover
        FROM stock_prices
        WHERE trade_date >= ?
        ORDER BY stock_code, trade_date DESC
    """, (start_date_str,))

    for row in cursor.fetchall():
        stock_code = row["stock_code"]
        stock_prices.append({
            "stock_code": stock_code,
            "company_name": company_map.get(stock_code, "未知公司"),
            "trade_date": row["trade_date"],
            "open_price": round(row["open_price"], 2) if row["open_price"] else None,
            "high_price": round(row["high_price"], 2) if row["high_price"] else None,
            "low_price": round(row["low_price"], 2) if row["low_price"] else None,
            "close_price": round(row["close_price"], 2) if row["close_price"] else None,
            "volume": row["volume"],
            "amount": row["amount"],
            "change_pct": round(row["change_pct"], 2) if row["change_pct"] else None,
            "turnover": round(row["turnover"], 2) if row["turnover"] else None
        })

    return {
        "stock_prices": stock_prices,
        "data_time_range": f"{start_date_str} ~ {end_date.strftime('%Y-%m-%d')}",
        "generated_at": datetime.now().isoformat()
    }


def save_json_file(data: Dict[str, Any], filename: str):
    """保存JSON文件"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filepath = OUTPUT_DIR / filename
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  [OK] Generated: {filepath}")
    print(f"       File size: {filepath.stat().st_size / 1024:.1f} KB")


def main():
    print("=" * 50)
    print("Generating Prompt Data Files")
    print("=" * 50)

    # Check if database exists
    if not DB_PATH.exists():
        print(f"[ERROR] Database not found: {DB_PATH}")
        return

    print(f"\nDatabase path: {DB_PATH}")
    print(f"Output directory: {OUTPUT_DIR}")

    conn = get_db_connection()

    try:
        # 1. Generate company info
        print("\n[1/3] Generating company info...")
        company_info = generate_company_info(conn)
        save_json_file(company_info, "company_info.json")
        print(f"       Company count: {len(company_info['companies'])}")

        # 2. Generate finance data
        print("\n[2/3] Generating finance data...")
        finance_data = generate_finance_data(conn, years=5)
        save_json_file(finance_data, "finance_data.json")
        print(f"       Financial records: {len(finance_data['financial_data'])}")
        print(f"       ESG records: {len(finance_data['esg_data'])}")

        # 3. Generate market data
        print("\n[3/3] Generating market data...")
        market_data = generate_market_data(conn, months=6)
        save_json_file(market_data, "market_data.json")
        print(f"       Market records: {len(market_data['stock_prices'])}")

        print("\n" + "=" * 50)
        print("[SUCCESS] All data files generated!")
        print("=" * 50)

    finally:
        conn.close()


if __name__ == "__main__":
    main()
