"""
ESG分析功能测试脚本

验证ESG分析引擎是否正常工作。
"""

import sys
from pathlib import Path

# 添加backend到路径
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# 使用绝对导入
from core.analysis.esg import ESGAnalyzer

def test_esg_analysis():
    """测试ESG分析功能"""
    print("=" * 60)
    print("ESG分析功能验证测试")
    print("=" * 60)

    # 创建分析器（从数据库读取数据）
    analyzer = ESGAnalyzer(use_real_collector=False)

    # 测试分析黄山旅游
    stock_code = "sh600054"
    print(f"\n正在分析: {stock_code}...")

    try:
        result = analyzer.analyze(stock_code)

        if result.success:
            print("\n[OK] 分析成功!")
            print(f"  公司: {result.company_name} ({result.stock_code})")
            print(f"  ESG总分: {result.esg_score}")
            print(f"  ESG等级: {result.esg_rating} - {result.esg_level}")
            print(f"  环境维度: {result.environmental_score}")
            print(f"  社会维度: {result.social_score}")
            print(f"  治理维度: {result.governance_score}")
            print(f"  行业分位: {result.industry_percentile}%")
            print(f"  风险识别: {len(result.risks)}个风险")

            if result.risks:
                print("\n  风险详情:")
                for risk in result.risks:
                    print(f"    - [{risk.get('type', 'N/A')}] {risk.get('description', 'N/A')}")

            print("\n" + "=" * 60)
            print("测试通过！ESG分析引擎正常工作。")
            print("=" * 60)
            return True
        else:
            print(f"\n[FAIL] 分析失败: {result.error}")
            return False

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_real_collector():
    """测试真实数据采集器"""
    print("\n" + "=" * 60)
    print("真实数据采集器测试")
    print("=" * 60)

    from data.collectors.esg_real_collector import RealESGCollector

    collector = RealESGCollector()
    stock_code = "sz000888"  # 峨眉山A
    year = 2024

    print(f"\n采集 {stock_code} {year}年ESG数据...")

    try:
        data = collector.collect_all_dimensions(stock_code, year)
        print("\n[OK] 数据采集成功!")
        print(f"  碳排放: {data.get('carbon_emissions')}吨")
        print(f"  环保投资: {data.get('environmental_investment')}万元")
        print(f"  员工人数: {data.get('employee_count')}人")
        print(f"  董事会规模: {data.get('board_size')}人")
        print("\n" + "=" * 60)
        print("测试通过！真实数据采集器正常工作。")
        print("=" * 60)
        return True
    except Exception as e:
        print(f"\n[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='ESG分析功能测试')
    parser.add_argument('--real-collector', action='store_true',
                       help='测试真实数据采集器')
    parser.add_argument('--all', action='store_true',
                       help='运行所有测试')

    args = parser.parse_args()

    results = []

    if args.real_collector or args.all:
        results.append(test_with_real_collector())

    if not args.real_collector or args.all:
        results.append(test_esg_analysis())

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    if all(results):
        print("[OK] 所有测试通过！")
        sys.exit(0)
    else:
        print("[FAIL] 部分测试失败")
        sys.exit(1)
