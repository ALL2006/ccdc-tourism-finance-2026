"""
LLM API 诊断脚本
用于测试智谱AI连接状态
"""
import os
import sys
from pathlib import Path

# 设置标准输出编码为UTF-8（Windows兼容）
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from core.llm.config import LLMConfig

def main():
    load_dotenv()
    api_key = os.getenv("ZHIPUAI_API_KEY")

    print("=" * 50)
    print("LLM API 诊断工具")
    print("=" * 50)
    print(f"API Key 存在: {'是' if api_key else '否'}")
    if api_key:
        print(f"API Key 长度: {len(api_key)}")
        print(f"API Key 格式: {api_key[:8]}...{api_key[-4:]}")

    print("\n测试 API 连接...")
    try:
        config = LLMConfig()
        # 简单测试请求
        messages = [{"role": "user", "content": "测试"}]
        response = config.chat_with_tools(messages=messages, tools=[])

        # 处理响应（可能是字符串或对象）
        response_str = str(response)
        if hasattr(response, 'content'):
            response_str = response.content

        print("[OK] API 连接成功")
        print(f"[OK] 响应: {response_str[:100] if len(response_str) > 100 else response_str}...")
        return True

    except Exception as e:
        print(f"[ERROR] API 连接失败")
        print(f"[ERROR] 错误类型: {type(e).__name__}")
        print(f"[ERROR] 错误信息: {str(e)}")

        # 分析错误类型
        error_str = str(e).lower()
        if "api key" in error_str or "unauthorized" in error_str or "invalid" in error_str:
            print("\n建议: 请检查 ZHIPUAI_API_KEY 环境变量是否正确")
        elif "timeout" in error_str:
            print("\n建议: 网络连接超时，请检查网络设置")
        elif "quota" in error_str or "limit" in error_str:
            print("\n建议: API 配额已用完，请充值或等待重置")
        else:
            print(f"\n建议: 请检查网络连接和 API 配置")

        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
