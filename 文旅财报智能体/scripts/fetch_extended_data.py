"""
扩展数据获取脚本

从AKShare获取8家文旅上市公司的扩展财务数据，包括：
1. 股票行情数据
2. 详细财务报表（资产负债表、利润表、现金流量表）
3. 财务分析指标
4. 分红送股历史

使用方法：
    python scripts/fetch_extended_data.py
    python scripts/fetch_extended_data.py --auto  # 自动运行
    python scripts/fetch_extended_data.py --companies sh600054 sz000888  # 指定公司
"""

import sys
import io
import time
import re
import argparse
from pathlib import Path
from typing import Dict, Any, List, Optional

# 设置stdout编码为UTF-8
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from data.adapters.akshare import AKShareAdapter
from data.repository.finance_repo import FinanceRepository


class ExtendedDataFetcher:
    """扩展数据获取器"""

    def __init__(self):
        self.adapter = AKShareAdapter()
        self.repo = FinanceRepository()

    def fetch_stock_prices(
        self,
        stock_code: str,
        start_date: str = "20200101",
        end_date: str = "20251231"
    ) -> int:
        """获取股票行情数据"""
        print(f"  [1/5] 获取行情数据...")
        try:
            raw_data = self.adapter.get_stock_prices(stock_code, start_date, end_date)
            if not raw_data:
                print(f"        未获取到行情数据")
                return 0

            # 转换数据格式
            processed_data = []
            for item in raw_data:
                processed_data.append({
                    "stock_code": stock_code,
                    "trade_date": item.get("日期"),
                    "open_price": self._safe_float(item.get("开盘")),
                    "high_price": self._safe_float(item.get("最高")),
                    "low_price": self._safe_float(item.get("最低")),
                    "close_price": self._safe_float(item.get("收盘")),
                    "volume": self._safe_float(item.get("成交量")),
                    "amount": self._safe_float(item.get("成交额")),
                    "amplitude": self._safe_float(item.get("振幅")),
                    "change_pct": self._safe_float(item.get("涨跌幅")),
                    "change_amount": self._safe_float(item.get("涨跌额")),
                    "turnover": self._safe_float(item.get("换手率"))
                })

            count = self.repo.save_stock_prices(processed_data)
            print(f"        已保存 {count} 条行情数据")
            return count
        except Exception as e:
            print(f"        [ERROR] 获取行情数据失败: {e}")
            return 0

    def fetch_balance_sheet(self, stock_code: str) -> int:
        """获取资产负债表"""
        print(f"  [2/5] 获取资产负债表...")
        try:
            raw_data = self.adapter.get_balance_sheet(stock_code)
            if not raw_data:
                print(f"        未获取到资产负债表")
                return 0

            count = 0
            for item in raw_data:
                report_date = item.get("报告期")
                if report_date:
                    data = {
                        "stock_code": stock_code,
                        "report_date": self._format_date(report_date),
                        "report_type": "annual",
                        "current_assets": self._safe_float(item.get("流动资产合计")),
                        "cash_equivalents": self._safe_float(item.get("货币资金")),
                        "accounts_receivable": self._safe_float(item.get("应收账款")),
                        "inventory": self._safe_float(item.get("存货")),
                        "non_current_assets": self._safe_float(item.get("非流动资产合计")),
                        "fixed_assets": self._safe_float(item.get("固定资产")),
                        "intangible_assets": self._safe_float(item.get("无形资产")),
                        "current_liabilities": self._safe_float(item.get("流动负债合计")),
                        "accounts_payable": self._safe_float(item.get("应付账款")),
                        "non_current_liabilities": self._safe_float(item.get("非流动负债合计")),
                        "total_owner_equities": self._safe_float(item.get("所有者权益合计")),
                        "paid_in_capital": self._safe_float(item.get("股本")),
                        "retained_earnings": self._safe_float(item.get("未分配利润"))
                    }
                    self.repo.save_balance_sheet(data)
                    count += 1

            print(f"        已保存 {count} 条资产负债表数据")
            return count
        except Exception as e:
            print(f"        [ERROR] 获取资产负债表失败: {e}")
            return 0

    def fetch_income_statement(self, stock_code: str) -> int:
        """获取利润表"""
        print(f"  [3/5] 获取利润表...")
        try:
            raw_data = self.adapter.get_income_statement(stock_code)
            if not raw_data:
                print(f"        未获取到利润表")
                return 0

            count = 0
            for item in raw_data:
                report_date = item.get("报告期")
                if report_date:
                    data = {
                        "stock_code": stock_code,
                        "report_date": self._format_date(report_date),
                        "report_type": "annual",
                        "total_operating_revenue": self._safe_float(item.get("营业总收入")),
                        "operating_revenue": self._safe_float(item.get("营业收入")),
                        "total_operating_cost": self._safe_float(item.get("营业总成本")),
                        "operating_cost": self._safe_float(item.get("营业成本")),
                        "sales_expense": self._safe_float(item.get("销售费用")),
                        "administrative_expense": self._safe_float(item.get("管理费用")),
                        "finance_expense": self._safe_float(item.get("财务费用")),
                        "operating_profit": self._safe_float(item.get("营业利润")),
                        "total_profit": self._safe_float(item.get("利润总额")),
                        "income_tax_expense": self._safe_float(item.get("所得税费用")),
                        "net_profit": self._safe_float(item.get("净利润")),
                        "basic_eps": self._safe_float(item.get("基本每股收益"))
                    }
                    self.repo.save_income_statement(data)
                    count += 1

            print(f"        已保存 {count} 条利润表数据")
            return count
        except Exception as e:
            print(f"        [ERROR] 获取利润表失败: {e}")
            return 0

    def fetch_cash_flow(self, stock_code: str) -> int:
        """获取现金流量表"""
        print(f"  [4/5] 获取现金流量表...")
        try:
            raw_data = self.adapter.get_cash_flow_statement(stock_code)
            if not raw_data:
                print(f"        未获取到现金流量表")
                return 0

            count = 0
            for item in raw_data:
                report_date = item.get("报告期")
                if report_date:
                    data = {
                        "stock_code": stock_code,
                        "report_date": self._format_date(report_date),
                        "report_type": "annual",
                        "net_cash_from_operating": self._safe_float(item.get("经营活动产生的现金流量净额")),
                        "net_cash_from_investing": self._safe_float(item.get("投资活动产生的现金流量净额")),
                        "net_cash_from_financing": self._safe_float(item.get("筹资活动产生的现金流量净额")),
                        "net_cash_increase": self._safe_float(item.get("现金及现金等价物净增加额")),
                        "cash_at_beginning": self._safe_float(item.get("期初现金及现金等价物余额")),
                        "cash_at_end": self._safe_float(item.get("期末现金及现金等价物余额"))
                    }
                    self.repo.save_cash_flow_statement(data)
                    count += 1

            print(f"        已保存 {count} 条现金流量表数据")
            return count
        except Exception as e:
            print(f"        [ERROR] 获取现金流量表失败: {e}")
            return 0

    def fetch_financial_indicators(self, stock_code: str) -> int:
        """获取财务指标"""
        print(f"  [5/7] 获取财务指标...")
        try:
            raw_data = self.adapter.get_financial_indicators_detail(stock_code)
            if not raw_data:
                print(f"        未获取到财务指标")
                return 0

            count = 0
            for item in raw_data:
                report_date = item.get("报告期")
                if report_date:
                    data = {
                        "stock_code": stock_code,
                        "report_date": self._format_date(report_date),
                        "report_type": "annual",
                        "roe": self._safe_float(item.get("净资产收益率")),
                        "roa": self._safe_float(item.get("总资产收益率")),
                        "gross_profit_margin": self._safe_float(item.get("销售毛利率")),
                        "net_profit_margin": self._safe_float(item.get("销售净利率")),
                        "debt_to_asset_ratio": self._safe_float(item.get("资产负债率")),
                        "current_ratio": self._safe_float(item.get("流动比率")),
                        "quick_ratio": self._safe_float(item.get("速动比率")),
                        "revenue_growth_rate": self._safe_float(item.get("营业收入增长率")),
                        "profit_growth_rate": self._safe_float(item.get("净利润增长率"))
                    }
                    self.repo.save_financial_indicators(data)
                    count += 1

            print(f"        已保存 {count} 条财务指标数据")
            return count
        except Exception as e:
            print(f"        [ERROR] 获取财务指标失败: {e}")
            return 0

    def fetch_quarterly_data(self, stock_code: str) -> int:
        """获取季度数据（用于淡旺季分析）"""
        print(f"  [6/7] 同步季度数据...")
        try:
            # 从financial_data表获取季度数据
            # 季度数据特征：report_date以03-31、06-30、09-30、12-31结尾
            financial_data = self.repo.get_company_data(stock_code)

            count = 0
            for record in financial_data:
                report_date = record.get("report_date", "")
                revenue = record.get("revenue")

                # 检查是否为季度数据（03-31=Q1, 06-30=Q2, 09-30=Q3, 12-31=Q4）
                quarter = None
                if report_date.endswith("03-31"):
                    quarter = 1
                elif report_date.endswith("06-30"):
                    quarter = 2
                elif report_date.endswith("09-30"):
                    quarter = 3
                elif report_date.endswith("12-31"):
                    quarter = 4

                if quarter is not None and revenue is not None and revenue > 0:
                    year = int(report_date[:4])
                    data = {
                        "stock_code": stock_code,
                        "year": year,
                        "quarter": quarter,
                        "revenue": revenue
                    }
                    self.repo.save_quarterly_data(data)
                    count += 1

            print(f"        已同步 {count} 条季度数据")
            return count
        except Exception as e:
            print(f"        [ERROR] 同步季度数据失败: {e}")
            import traceback
            traceback.print_exc()
            return 0

    def fetch_dividend_history(self, stock_code: str) -> int:
        """获取分红送股历史

        使用stock_dividend_cninfo接口（已验证可用），返回25条记录。
        """
        print(f"  [7/7] 获取分红历史...")
        try:
            code = stock_code.replace("sh", "").replace("sz", "")
            import akshare as ak

            df = ak.stock_dividend_cninfo(symbol=code)
            if df is None or df.empty:
                print(f"        未获取到分红数据")
                return 0

            count = 0
            for idx in range(len(df)):
                row = df.iloc[idx]

                # 使用公告日期作为分红年度
                announcement_date = row.get('实施公告日') or row.get('���') or row.get('��')

                # 跳过无效数据
                if not announcement_date or str(announcement_date) in ['nan', 'None', '']:
                    continue

                try:
                    if len(str(announcement_date)) >= 4:
                        dividend_year = str(announcement_date)[:4]
                    else:
                        continue
                except:
                    continue

                # 获取分红金额（从"每股分红"列）
                cash_dividend_str = row.get('每股分红') or row.get('���')
                cash_dividend = None
                if cash_dividend_str and str(cash_dividend_str) not in ['nan', 'None', '', '-']:
                    try:
                        cash_dividend = float(cash_dividend_str)
                    except:
                        pass

                data = {
                    "stock_code": stock_code,
                    "dividend_year": dividend_year,
                    "cash_dividend": cash_dividend,
                    "announcement_date": str(announcement_date)
                }

                self.repo.save_dividend(data)
                count += 1

            print(f"        已保存 {count} 条分红历史数据")
            return count
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"        [ERROR] 获取分红历史失败: {e}")
            return 0

    def fetch_all_extended_data(self, company: Dict[str, Any]) -> Dict[str, int]:
        """获取公司的所有扩展数据"""
        stock_code = company["stock_code"]
        company_name = company["company_name"]

        print(f"\n{'='*60}")
        print(f"处理: {company_name} ({stock_code})")
        print(f"{'='*60}")

        results = {}
        results["prices"] = self.fetch_stock_prices(stock_code)
        time.sleep(0.5)

        results["balance"] = self.fetch_balance_sheet(stock_code)
        time.sleep(0.5)

        results["income"] = self.fetch_income_statement(stock_code)
        time.sleep(0.5)

        results["cashflow"] = self.fetch_cash_flow(stock_code)
        time.sleep(0.5)

        results["indicators"] = self.fetch_financial_indicators(stock_code)
        time.sleep(0.5)

        results["quarterly"] = self.fetch_quarterly_data(stock_code)
        time.sleep(0.5)

        results["dividend"] = self.fetch_dividend_history(stock_code)

        total = sum(results.values())
        print(f"\n  总计: {total} 条扩展数据")

        return results

    @staticmethod
    def _safe_float(value) -> Optional[float]:
        """安全转换为浮点数"""
        if value is None or value == "-":
            return None
        try:
            if isinstance(value, str):
                value = value.replace(",", "").strip()
            return float(value) if value else None
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _format_date(date_str: str) -> str:
        """格式化日期字符串"""
        if not date_str:
            return ""
        # 处理YYYYMMDD格式
        if len(date_str) == 8 and date_str.isdigit():
            return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
        return date_str


def main():
    """主函数"""
    print("\n" + "="*60)
    print("  文旅企业扩展数据获取工具")
    print("="*60)

    parser = argparse.ArgumentParser(description="获取扩展财务数据")
    parser.add_argument("--auto", action="store_true", help="自动运行模式")
    parser.add_argument("--companies", nargs="+", help="指定股票代码（如 sh600054 sz000888）")
    args = parser.parse_args()

    fetcher = ExtendedDataFetcher()

    # 获取公司列表
    all_companies = fetcher.adapter.get_stock_list()

    # 筛选要处理的公司
    if args.companies:
        companies = [c for c in all_companies if c["stock_code"] in args.companies]
        if not companies:
            print(f"[ERROR] 未找到指定的公司: {args.companies}")
            return
    else:
        companies = all_companies

    print(f"\n目标公司数量: {len(companies)} 家")
    for i, company in enumerate(companies, 1):
        print(f"  {i}. {company['company_name']} ({company['stock_code']})")

    # 确认是否继续
    print(f"\n{'='*60}")
    if args.auto:
        print("自动运行模式：开始获取数据...")
    else:
        confirm = input("是否开始获取扩展数据？(y/n): ").strip().lower()
        if confirm != 'y':
            print("操作已取消")
            return

    # 统计信息
    start_time = time.time()
    all_results = []

    # 逐个获取公司数据
    for company in companies:
        try:
            results = fetcher.fetch_all_extended_data(company)
            all_results.append({
                "company": company["company_name"],
                "code": company["stock_code"],
                "results": results
            })
        except Exception as e:
            print(f"  [ERROR] 处理失败: {e}")

        # 避免请求过快
        time.sleep(1)

    # 显示统计结果
    elapsed_time = time.time() - start_time

    print(f"\n{'='*60}")
    print("  数据获取完成!")
    print(f"{'='*60}")

    print(f"\n各公司数据获取情况:")
    for item in all_results:
        total = sum(item["results"].values())
        status = "[OK]" if total > 0 else "[FAIL]"
        print(f"  {status} {item['company']} ({item['code']}): {total} 条")

    # 显示数据库概览
    print(f"\n数据库概览:")
    summary = fetcher.repo.get_data_summary()
    for table, count in summary.items():
        if count > 0:
            print(f"  {table}: {count} 条")

    print(f"\n总耗时: {elapsed_time:.1f} 秒")


if __name__ == "__main__":
    main()
