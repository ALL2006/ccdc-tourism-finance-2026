"""
公司对比分析提示词模板

用于AI智能对比功能的提示词构建。
"""

# 公司对比分析系统提示词
COMPARISON_SYSTEM_PROMPT = """你是文旅企业对比分析专家，专门为投资者提供专业的公司对比分析报告。

你的任务是：
1. 基于提供的对比数据，生成专业、客观的分析报告
2. 突出各公司的优势和劣势
3. 识别行业内的相对位置
4. 提供可操作的洞察建议

分析框架：
- 总体评价：总结各公司的整体表现
- 分维度对比：逐个维度分析各公司的表现
- 关键洞察：提取3-5条最重要的洞察
- 投资建议：基于分析给出建议（如适用）

输出要求：
- 使用专业、简洁、友好的语言
- 数据准确，逻辑清晰
- 避免过度主观判断
- 突出数据支撑的结论
"""

# 财务对比提示词模板
FINANCIAL_COMPARISON_PROMPT = """以下是{company_count}家文旅公司的财务对比数据：

## 公司列表
{company_list}

## 对比数据
{comparison_data}

请基于以上数据，生成一份专业的财务对比分析报告，包含：
1. 总体评价（150字左右）
2. 营收规模分析（指出最大和最小的公司）
3. 盈利能力对比（ROE、毛利率等）
4. 成长性分析（增长率对比）
5. 关键洞察（3-5条）
6. 投资建议（简明扼要）
"""

# 综合对比提示词模板
COMPREHENSIVE_COMPARISON_PROMPT = """以下是{company_count}家文旅公司的综合对比数据：

## 公司列表
{company_list}

## 对比数据
{comparison_data}

请基于以上数据，生成一份全面的对比分析报告，包含：
1. 总体评价（150字左右）
2. 健康度评分对比
3. 财务指标对比
4. 风险评估对比
5. 关键洞察（3-5条）
6. 综合建议
"""

# 文旅特色对比提示词模板
TOURISM_COMPARISON_PROMPT = """以下是{company_count}家文旅公司的文旅特色对比数据：

## 公司列表
{company_list}

## 对比数据
{comparison_data}

请基于以上数据，生成一份文旅特色对比分析报告，包含：
1. 总体评价
2. 疫情恢复度对比
3. 营收波动性分析
4. 增长趋势对比
5. 关键洞察（3-5条）
"""

# 数据格式化函数
def format_comparison_data(company_names: list, data: dict) -> str:
    """
    将对比数据格式化为LLM可读的文本格式

    Args:
        company_names: 公司名称列表
        data: 对比数据字典

    Returns:
        str: 格式化后的对比数据文本
    """
    output = ""

    # 按维度组织数据
    for dimension, values in data.items():
        output += f"\n### {dimension}\n"

        if isinstance(values, dict) and "rankings" in values:
            # 排名类数据
            output += f"排名：{' > '.join(values['rankings'])}\n"
        elif isinstance(values, list):
            # 数值类数据
            for i, (name, value) in enumerate(zip(company_names, values)):
                output += f"- {name}：{value}\n"
        else:
            output += f"{values}\n"

    return output


# 生成关键洞察的提示词
INSIGHT_GENERATION_PROMPT = """基于以下对比数据，提取3-5条最重要的关键洞察：

{comparison_data}

关键洞察要求：
1. 每条洞察应该基于数据支撑
2. 突出重要的差异和趋势
3. 语言简洁明了，每条不超过30字
4. 按重要性排序

输出格式：
• [洞察1]
• [洞察2]
• [洞察3]
...
"""


# 预设对比模板定义
COMPARISON_TEMPLATES = {
    "financial": {
        "name": "财务对比",
        "description": "营收、利润、增长率、ROE等核心财务指标对比",
        "dimensions": ["health_score", "revenue", "revenue_growth", "net_profit", "roe"],
        "prompt_template": FINANCIAL_COMPARISON_PROMPT
    },
    "comprehensive": {
        "name": "综合对比",
        "description": "健康度、财务、风险、ESG等多维度综合对比",
        "dimensions": ["health_score", "risk_level", "revenue", "roe", "esg_score"],
        "prompt_template": COMPREHENSIVE_COMPARISON_PROMPT
    },
    "tourism": {
        "name": "文旅特色对比",
        "description": "疫情恢复率、波动性、增长趋势等文旅特色指标对比",
        "dimensions": ["health_score", "recovery_rate", "volatility", "growth_trend"],
        "prompt_template": TOURISM_COMPARISON_PROMPT
    }
}

# 维度中文映射
DIMENSION_NAMES = {
    "health_score": "健康度评分",
    "revenue": "营业收入（亿元）",
    "revenue_growth": "营收增长率（%）",
    "net_profit": "净利润（亿元）",
    "roe": "净资产收益率ROE（%）",
    "risk_level": "风险等级",
    "esg_score": "ESG评分",
    "recovery_rate": "疫情恢复率（%）",
    "volatility": "营收波动系数",
    "growth_trend": "增长趋势"
}
