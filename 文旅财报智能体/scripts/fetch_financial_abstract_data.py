"""
财务摘要数据获取脚本（使用已验证可用的API）

使用stock_financial_abstract接口获取8家文旅公司的完整财务数据。
该接口已验证可用，返回80+财务指标，涵盖30+年数据。

使用方法：
    python scripts/fetch_financial_abstract_data.py
    python scripts/fetch_financial_abstract_data.py --auto  # 自动运行
    python scripts/fetch_financial_abstract_data.py --companies sh600054 sz000888  # 指定公司

作者：AI助手
日期：2026-02-03
"""

import sys
import io
import time
import argparse
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

# 设置UTF-8编码（Windows环境）
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_fetch.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from data.adapters.akshare import AKShareAdapter
from data.repository.finance_repo import FinanceRepository


class FinancialAbstractFetcher:
    """
    基于stock_financial_abstract的数据获取器

    使用已验证可用的stock_financial_abstract API获取财务数据，
    并将其转换为数据库所需的格式进行保存。
    """

    def __init__(self):
        """初始化数据获取器"""
        self.adapter = AKShareAdapter()
        self.repo = FinanceRepository()
        self.companies = self.adapter.get_stock_list()

    def fetch_company_data(self, company: Dict[str, Any]) -> Dict[str, int]:
        """
        获取单个公司的所有财务数据

        Args:
            company: 公司信息字典，包含stock_code和company_name

        Returns:
            Dict[str, int]: 各表保存的记录数统计
        """
        stock_code = company["stock_code"]
        company_name = company["company_name"]

        logger.info(f"\n{'='*60}")
        logger.info(f"开始处理: {company_name} ({stock_code})")
        logger.info(f"{'='*60}")

        results = {
            "balance_sheet": 0,
            "income_statement": 0,
            "cash_flow_statement": 0,
            "financial_indicators": 0,
            "errors": []
        }

        try:
            # Step 1: 获取宽格式数据
            logger.info(f"[1/3] 获取财务摘要数据...")
            wide_df = self.adapter.get_financial_abstract_wide(stock_code)
            logger.info(f"      成功获取 {wide_df.shape[0]} 个指标，{wide_df.shape[1]-2} 个报告期")

            # Step 2: 转换为标准化格式
            logger.info(f"[2/3] 转换数据格式...")
            normalized_data = self.adapter.transform_financial_abstract_to_normalized(
                wide_df, stock_code
            )

            # Step 3: 保存到数据库
            logger.info(f"[3/3] 保存到数据库...")

            if normalized_data["balance_sheet"]:
                results["balance_sheet"] = self.repo.batch_save_balance_sheet(
                    normalized_data["balance_sheet"]
                )
                logger.info(f"      资产负债表: {results['balance_sheet']} 条")

            if normalized_data["income_statement"]:
                results["income_statement"] = self.repo.batch_save_income_statement(
                    normalized_data["income_statement"]
                )
                logger.info(f"      利润表: {results['income_statement']} 条")

            if normalized_data["cash_flow_statement"]:
                results["cash_flow_statement"] = self.repo.batch_save_cash_flow_statement(
                    normalized_data["cash_flow_statement"]
                )
                logger.info(f"      现金流量表: {results['cash_flow_statement']} 条")

            if normalized_data["financial_indicators"]:
                results["financial_indicators"] = self.repo.batch_save_financial_indicators(
                    normalized_data["financial_indicators"]
                )
                logger.info(f"      财务指标: {results['financial_indicators']} 条")

            total_saved = sum([
                results["balance_sheet"],
                results["income_statement"],
                results["cash_flow_statement"],
                results["financial_indicators"]
            ])

            if total_saved > 0:
                logger.info(f"\n  {company_name} 数据获取完成: {total_saved} 条记录")
            else:
                logger.warning(f"\n  {company_name} 未获取到任何数据")

        except Exception as e:
            error_msg = f"处理 {company_name} 时出错: {str(e)}"
            logger.error(error_msg)
            results["errors"].append(error_msg)

        return results

    def fetch_all_companies(
        self,
        companies: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        获取所有公司的数据

        Args:
            companies: 要处理的公司列表，如果为None则处理所有公司

        Returns:
            Dict[str, Any]: 包含详细统计信息的字典
        """
        if companies is None:
            companies = self.companies

        logger.info(f"\n{'='*60}")
        logger.info(f"  开始获取 {len(companies)} 家文旅公司数据")
        logger.info(f"{'='*60}")

        all_results = {
            "companies": [],
            "total_records": 0,
            "total_errors": 0,
            "start_time": time.time()
        }

        for i, company in enumerate(companies, 1):
            logger.info(f"\n进度: [{i}/{len(companies)}]")

            result = self.fetch_company_data(company)

            all_results["companies"].append({
                "company": company["company_name"],
                "code": company["stock_code"],
                "results": result
            })

            all_results["total_records"] += sum([
                result["balance_sheet"],
                result["income_statement"],
                result["cash_flow_statement"],
                result["financial_indicators"]
            ])
            all_results["total_errors"] += len(result["errors"])

            # 避免请求过快
            time.sleep(0.5)

        all_results["elapsed_time"] = time.time() - all_results["start_time"]

        self._print_summary(all_results)

        return all_results

    def _print_summary(self, results: Dict[str, Any]):
        """
        打印数据获取汇总

        Args:
            results: 数据获取结果字典
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"  数据获取完成!")
        logger.info(f"{'='*60}")

        logger.info(f"\n各公司数据获取情况:")
        for item in results["companies"]:
            total = sum([
                item["results"]["balance_sheet"],
                item["results"]["income_statement"],
                item["results"]["cash_flow_statement"],
                item["results"]["financial_indicators"]
            ])
            status = "[OK]" if total > 0 else "[FAIL]"
            logger.info(f"  {status} {item['company']} ({item['code']}): {total} 条")

            if item["results"]["errors"]:
                for error in item["results"]["errors"]:
                    logger.error(f"      ERROR: {error}")

        logger.info(f"\n统计信息:")
        logger.info(f"  总记录数: {results['total_records']} 条")
        logger.info(f"  错误数: {results['total_errors']} 个")
        logger.info(f"  总耗时: {results['elapsed_time']:.1f} 秒")

        # 显示数据库概览
        logger.info(f"\n数据库概览:")
        summary = self.repo.get_data_summary()
        for table, count in summary.items():
            if count > 0:
                logger.info(f"  {table}: {count} 条")


def main():
    """主函数"""
    logger.info("\n" + "="*60)
    logger.info("  文旅企业财务摘要数据获取工具")
    logger.info("  使用已验证可用的 stock_financial_abstract API")
    logger.info("="*60)

    parser = argparse.ArgumentParser(description="获取财务摘要数据")
    parser.add_argument("--auto", action="store_true", help="自动运行模式")
    parser.add_argument("--companies", nargs="+", help="指定股票代码（如 sh600054 sz000888）")
    args = parser.parse_args()

    fetcher = FinancialAbstractFetcher()

    # 获取公司列表
    all_companies = fetcher.adapter.get_stock_list()

    # 筛选要处理的公司
    if args.companies:
        companies = [c for c in all_companies if c["stock_code"] in args.companies]
        if not companies:
            logger.error(f"未找到指定的公司: {args.companies}")
            return
    else:
        companies = all_companies

    logger.info(f"\n目标公司数量: {len(companies)} 家")
    for i, company in enumerate(companies, 1):
        logger.info(f"  {i}. {company['company_name']} ({company['stock_code']})")

    # 确认是否继续
    logger.info(f"\n{'='*60}")
    if args.auto:
        logger.info("自动运行模式：开始获取数据...")
    else:
        confirm = input("是否开始获取财务摘要数据？(y/n): ").strip().lower()
        if confirm != 'y':
            logger.info("操作已取消")
            return

    # 获取数据
    results = fetcher.fetch_all_companies(companies)

    logger.info(f"\n{'='*60}")
    logger.info("  全部完成!")
    logger.info(f"{'='*60}")

    # 返回退出码
    if results["total_errors"] > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
