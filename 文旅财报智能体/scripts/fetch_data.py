"""
数据获取脚本

从AKShare获取8家文旅上市公司的财务数据，并存储到SQLite数据库。

功能：
1. 获取公司基本信息
2. 获取财务数据摘要
3. 存储到数据库
4. 错误处理和日志记录

使用方法：
    python scripts/fetch_data.py
    python scripts/fetch_data.py --auto  # 自动运行
"""

import sys
import io
import time
from pathlib import Path
from typing import Dict, Any, List

# 设置stdout编码为UTF-8，避免Windows GBK编码问题
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from data.adapters.akshare import AKShareAdapter
from data.repository.finance_repo import FinanceRepository


def parse_financial_data(raw_data: List[Dict[str, Any]], stock_code: str) -> List[Dict[str, Any]]:
    """
    解析AKShare返回的财务数据

    AKShare的stock_financial_abstract接口返回的是"宽格式"数据：
    - '选项'列：指标类别（如'主要指标'）
    - '指标'列：指标名称（如'营业总收入', '净利润'）
    - 其他列：各报告期的值（如'20250930', '20250630'等）

    需要转换为"长格式"，即每行代表一个报告期的数据。

    Args:
        raw_data: AKShare返回的原始数据
        stock_code: 股票代码

    Returns:
        List[Dict[str, Any]]: 解析后的财务数据列表，每行一个报告期
    """
    # 字段映射表：AKShare指标名 -> 数据库字段名
    field_mapping = {
        "营业总收入": "revenue",
        "净利润": "net_profit",
        "资产总计": "total_assets",
        "负债合计": "total_liabilities",
        "股东权益合计": "equity",
        "销售毛利率": "gross_profit_margin",
        "经营活动产生的现金流量净额": "operating_cash_flow",
    }

    # 按报告期组织数据
    period_data = {}  # {period_str: {field: value}}

    for item in raw_data:
        indicator = item.get("指标", "")
        if indicator not in field_mapping:
            continue

        db_field = field_mapping[indicator]

        # 遍历所有报告期列（格式：YYYYMMDD）
        for key, value in item.items():
            if key in ["选项", "指标"]:
                continue

            # 检查是否是日期格式（8位数字）
            if key.isdigit() and len(key) == 8:
                # 格式化日期：YYYYMMDD -> YYYY-MM-DD
                period = f"{key[:4]}-{key[4:6]}-{key[6:8]}"

                if period not in period_data:
                    period_data[period] = {
                        "stock_code": stock_code,
                        "report_date": period,
                        "report_type": "annual"
                    }

                # 转换数值
                try:
                    if value is not None and value != "-":
                        if isinstance(value, str):
                            value = value.replace(",", "").strip()
                            period_data[period][db_field] = float(value) if value else None
                        else:
                            period_data[period][db_field] = float(value)
                except (ValueError, TypeError):
                    period_data[period][db_field] = None

    # 转换为列表并按日期降序排序
    parsed_data = list(period_data.values())
    parsed_data.sort(key=lambda x: x["report_date"], reverse=True)

    return parsed_data


def fetch_company_data(
    adapter: AKShareAdapter,
    repo: FinanceRepository,
    company: Dict[str, Any]
) -> bool:
    """
    获取并保存单家公司的数据

    Args:
        adapter: AKShare适配器
        repo: 数据仓库
        company: 公司信息字典

    Returns:
        bool: 成功返回True，失败返回False
    """
    stock_code = company["stock_code"]
    company_name = company["company_name"]

    print(f"\n{'='*60}")
    print(f"处理: {company_name} ({stock_code})")
    print(f"{'='*60}")

    try:
        # 1. 保存公司信息
        repo.save_company(company)
        print(f"  ✅ 公司信息已保存")

        # 2. 获取财务数据
        print(f"  📡 正在获取财务数据...")
        raw_data = adapter.get_financial_data(stock_code, "2019-01-01", "2024-12-31")

        if not raw_data:
            print(f"  ⚠️  未获取到财务数据")
            return False

        print(f"  📊 获取到 {len(raw_data)} 条财务数据")

        # 3. 解析财务数据
        parsed_data = parse_financial_data(raw_data, stock_code)

        # 4. 保存财务数据
        saved_count = 0
        for item in parsed_data:
            repo.save_financial_data(item)
            saved_count += 1

        print(f"  💾 已保存 {saved_count} 条财务数据")

        # 5. 显示最新数据概览
        if parsed_data:
            latest = parsed_data[0]
            print(f"\n  📈 最新数据概览:")
            print(f"     报告期: {latest.get('report_date', 'N/A')}")
            if latest.get('revenue'):
                print(f"     营业收入: {latest['revenue']:,.0f} 元")
            if latest.get('net_profit'):
                print(f"     净利润: {latest['net_profit']:,.0f} 元")

        return True

    except Exception as e:
        print(f"  ❌ 错误: {e}")
        return False


def main():
    """
    主函数

    获取所有8家公司的数据并存储到数据库。
    """
    print("\n" + "="*60)
    print("  文旅企业财务数据获取工具")
    print("="*60)

    # 初始化适配器和仓库
    adapter = AKShareAdapter()
    repo = FinanceRepository()

    # 获取公司列表
    companies = adapter.get_stock_list()
    print(f"\n目标公司数量: {len(companies)} 家")

    # 显示公司列表
    print("\n公司列表:")
    for i, company in enumerate(companies, 1):
        print(f"  {i}. {company['company_name']} ({company['stock_code']}) - {company['type']}")

    # 确认是否继续（支持自动运行）
    print(f"\n{'='*60}")
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        print("自动运行模式：开始获取数据...")
    else:
        confirm = input("是否开始获取数据？(y/n): ").strip().lower()
        if confirm != 'y':
            print("操作已取消")
            return

    # 统计信息
    success_count = 0
    fail_count = 0
    total_data_count = 0

    start_time = time.time()

    # 逐个获取公司数据
    for company in companies:
        if fetch_company_data(adapter, repo, company):
            success_count += 1
            # 获取保存的数据量
            data = repo.get_company_data(company["stock_code"])
            total_data_count += len(data)
        else:
            fail_count += 1

        # 避免请求过快
        time.sleep(1)

    # 显示统计结果
    elapsed_time = time.time() - start_time

    print(f"\n{'='*60}")
    print("  数据获取完成!")
    print(f"{'='*60}")
    print(f"\n统计结果:")
    print(f"  ✅ 成功: {success_count} 家")
    print(f"  ❌ 失败: {fail_count} 家")
    print(f"  📊 总数据量: {total_data_count} 条")
    print(f"  ⏱️  耗时: {elapsed_time:.1f} 秒")

    # 显示数据库统计
    all_companies = repo.get_all_companies()
    print(f"\n数据库中的公司: {len(all_companies)} 家")


if __name__ == "__main__":
    main()
