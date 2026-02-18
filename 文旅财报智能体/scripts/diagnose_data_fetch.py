"""
数据获取诊断脚本

测试AKShare接口可用性，识别问题接口
使用方法：
    python scripts/diagnose_data_fetch.py
    python scripts/diagnose_data_fetch.py --code sh600054  # 指定股票代码
"""

import sys
import io
import argparse
from pathlib import Path

# 设置stdout编码为UTF-8
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

try:
    import akshare as ak
except ImportError:
    print("[ERROR] 请先安装 akshare: pip install akshare")
    sys.exit(1)


def test_financial_abstract(stock_code: str) -> bool:
    """测试stock_financial_abstract接口（已知可用）"""
    print(f"\n{'='*60}")
    print(f"测试1: stock_financial_abstract")
    print(f"  股票代码: {stock_code}")
    try:
        code = stock_code.replace("sh", "").replace("sz", "")
        df = ak.stock_financial_abstract(symbol=code)
        if df is not None and not df.empty:
            print(f"  ✅ 成功 - 获取到 {len(df)} 行数据")
            print(f"  列名示例: {list(df.columns)[:5]}")
            # 显示部分数据
            print(f"  数据预览:")
            print(df.head(2).to_string())
            return True
        else:
            print(f"  ❌ 返回空数据")
            return False
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False


def test_balance_sheet_by_report(stock_code: str) -> bool:
    """测试stock_balance_sheet_by_report_em接口"""
    print(f"\n{'='*60}")
    print(f"测试2: stock_balance_sheet_by_report_em")
    print(f"  股票代码: {stock_code}")
    try:
        code = stock_code.replace("sh", "").replace("sz", "")
        df = ak.stock_balance_sheet_by_report_em(symbol=code)
        if df is not None and not df.empty:
            print(f"  ✅ 成功 - 获取到 {len(df)} 条数据")
            print(f"  列名: {list(df.columns)}")
            return True
        else:
            print(f"  ❌ 返回空数据")
            return False
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False


def test_profit_sheet_by_report(stock_code: str) -> bool:
    """测试stock_profit_sheet_by_report_em接口"""
    print(f"\n{'='*60}")
    print(f"测试3: stock_profit_sheet_by_report_em")
    print(f"  股票代码: {stock_code}")
    try:
        code = stock_code.replace("sh", "").replace("sz", "")
        df = ak.stock_profit_sheet_by_report_em(symbol=code)
        if df is not None and not df.empty:
            print(f"  ✅ 成功 - 获取到 {len(df)} 条数据")
            print(f"  列名: {list(df.columns)}")
            return True
        else:
            print(f"  ❌ 返回空数据")
            return False
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False


def test_cash_flow_sheet_by_report(stock_code: str) -> bool:
    """测试stock_cash_flow_sheet_by_report_em接口"""
    print(f"\n{'='*60}")
    print(f"测试4: stock_cash_flow_sheet_by_report_em")
    print(f"  股票代码: {stock_code}")
    try:
        code = stock_code.replace("sh", "").replace("sz", "")
        df = ak.stock_cash_flow_sheet_by_report_em(symbol=code)
        if df is not None and not df.empty:
            print(f"  ✅ 成功 - 获取到 {len(df)} 条数据")
            print(f"  列名: {list(df.columns)}")
            return True
        else:
            print(f"  ❌ 返回空数据")
            return False
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False


def test_financial_analysis_indicator(stock_code: str) -> bool:
    """测试stock_financial_analysis_indicator接口"""
    print(f"\n{'='*60}")
    print(f"测试5: stock_financial_analysis_indicator")
    print(f"  股票代码: {stock_code}")
    try:
        code = stock_code.replace("sh", "").replace("sz", "")
        df = ak.stock_financial_analysis_indicator(symbol=code)
        if df is not None and not df.empty:
            print(f"  ✅ 成功 - 获取到 {len(df)} 条数据")
            print(f"  列名示例: {list(df.columns)[:5]}")
            return True
        else:
            print(f"  ❌ 返回空数据")
            return False
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False


def test_stock_zh_a_hist(stock_code: str) -> bool:
    """测试stock_zh_a_hist接口（历史行情）"""
    print(f"\n{'='*60}")
    print(f"测试6: stock_zh_a_hist (历史行情)")
    print(f"  股票代码: {stock_code}")
    try:
        code = stock_code.replace("sh", "").replace("sz", "")
        df = ak.stock_zh_a_hist(
            symbol=code,
            period="daily",
            start_date="20240101",
            end_date="20241231",
            adjust="qfq"
        )
        if df is not None and not df.empty:
            print(f"  ✅ 成功 - 获取到 {len(df)} 条行情数据")
            return True
        else:
            print(f"  ❌ 返回空数据")
            return False
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="AKShare接口诊断工具")
    parser.add_argument("--code", default="sh600054", help="股票代码（默认：sh600054）")
    args = parser.parse_args()

    stock_code = args.code

    print("\n" + "="*60)
    print("  AKShare接口诊断工具")
    print("="*60)
    print(f"\n测试股票: {stock_code}")

    results = {}

    # 运行所有测试
    results["financial_abstract"] = test_financial_abstract(stock_code)
    results["balance_sheet_by_report"] = test_balance_sheet_by_report(stock_code)
    results["profit_sheet_by_report"] = test_profit_sheet_by_report(stock_code)
    results["cash_flow_sheet_by_report"] = test_cash_flow_sheet_by_report(stock_code)
    results["financial_analysis_indicator"] = test_financial_analysis_indicator(stock_code)
    results["stock_zh_a_hist"] = test_stock_zh_a_hist(stock_code)

    # 汇总结果
    print("\n" + "="*60)
    print("  诊断结果汇总")
    print("="*60)

    for name, success in results.items():
        status = "✅ 可用" if success else "❌ 不可用"
        print(f"  {name}: {status}")

    # 统计
    success_count = sum(results.values())
    total_count = len(results)
    print(f"\n总计: {success_count}/{total_count} 个接口可用")

    # 建议
    print("\n" + "="*60)
    print("  建议")
    print("="*60)

    if results.get("financial_abstract"):
        print("  ✅ stock_financial_abstract 可用")
        print("     建议使用此接口获取扩展数据（推荐方案）")

    if results.get("balance_sheet_by_report") and results.get("profit_sheet_by_report"):
        print("  ✅ 报表接口可用")
        print("     可以使用原方案获取扩展数据")

    if not results.get("financial_abstract"):
        print("  ⚠️  stock_financial_abstract 不可用")
        print("     建议: 1) 更新akshare版本  2) 使用Tushare备用方案")


if __name__ == "__main__":
    main()
