"""
环境验证脚本
用于验证关键依赖是否可用

这是新AI接手项目后第一个应该运行的脚本
"""
import os
import sys
import io

# 设置stdout编码为UTF-8，避免Windows GBK编码问题
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from dotenv import load_dotenv

def print_section(title):
    """打印分节标题"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def verify_zhipuai():
    """验证1：智谱API"""
    print_section("验证1：测试智谱API")
    try:
        from zhipuai import ZhipuAI
        load_dotenv()
        api_key = os.getenv("ZHIPUAI_API_KEY")

        if not api_key or api_key == "your_zhipuai_api_key_here":
            print("❌ 智谱API密钥未配置")
            print("   请在.env文件中设置ZHIPUAI_API_KEY")
            return False

        client = ZhipuAI(api_key=api_key)
        response = client.chat.completions.create(
            model="glm-4-flash",
            messages=[{"role": "user", "content": "你好，请回复'验证成功'"}],
        )
        result = response.choices[0].message.content
        print(f"✅ 智谱API可用")
        print(f"   响应：{result}")
        return True
    except Exception as e:
        print(f"❌ 智谱API不可用")
        print(f"   错误信息：{e}")
        return False


def verify_akshare():
    """验证2：AKShare基础功能"""
    print_section("验证2：测试AKShare基础功能")
    try:
        import akshare as ak

        # 测试获取黄山旅游股票信息
        data = ak.stock_individual_info_em(symbol="600054")
        print(f"✅ AKShare可用")
        print(f"   获取到黄山旅游信息：{len(data)}条")
        return True
    except Exception as e:
        print(f"❌ AKShare不可用")
        print(f"   错误信息：{e}")
        return False


def verify_akshare_financial_data():
    """验证3：AKShare获取财务数据"""
    print_section("验证3：测试AKShare获取财务数据")
    try:
        import akshare as ak

        # 测试获取资产负债表
        data = ak.stock_balance_sheet_by_yearly_em(symbol="600054")
        print(f"✅ AKShare可以获取财务数据")
        print(f"   获取到{len(data)}行数据")
        print(f"   列名：{list(data.columns)[:5]}...")
        print(f"\n   示例数据（第一行）：")
        print(f"   报告期: {data.iloc[0]['报告期']}")
        print(f"   资产总计: {data.iloc[0]['资产总计']}")
        return True
    except Exception as e:
        print(f"❌ AKShare无法获取财务数据")
        print(f"   错误信息：{e}")
        return False


def verify_chromadb():
    """验证4：ChromaDB"""
    print_section("验证4：测试ChromaDB")
    try:
        import chromadb

        # 创建临时客户端
        client = chromadb.Client()
        print(f"✅ ChromaDB可用")
        return True
    except Exception as e:
        print(f"❌ ChromaDB不可用")
        print(f"   错误信息：{e}")
        return False


def verify_langchain():
    """验证5：LangChain"""
    print_section("验证5：测试LangChain")
    try:
        from langchain.agents import AgentExecutor, create_openai_tools_agent
        from langchain.tools import Tool
        from langchain_openai import ChatOpenAI

        print(f"✅ LangChain可用")
        print(f"   版本：{langchain.__version__}")
        return True
    except Exception as e:
        print(f"❌ LangChain不可用")
        print(f"   错误信息：{e}")
        return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("  文旅企业运营数据智能体 - 环境验证")
    print("="*60)

    results = {
        "智谱API": verify_zhipuai(),
        "AKShare基础": verify_akshare(),
        "AKShare财务数据": verify_akshare_financial_data(),
        "ChromaDB": verify_chromadb(),
        "LangChain": verify_langchain(),
    }

    # 总结
    print_section("验证总结")
    all_passed = all(results.values())
    passed_count = sum(results.values())
    total_count = len(results)

    for name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name}: {status}")

    print(f"\n总计: {passed_count}/{total_count} 项通过")

    if all_passed:
        print("\n🎉 所有验证通过！可以开始开发了。")
        return 0
    else:
        print("\n⚠️  部分验证失败，请先解决依赖问题。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
