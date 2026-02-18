"""
财务指标映射配置模块（修复版）

本模块定义了从AKShare API返回的指标名称到数据库字段名的映射关系。

修复说明：
1. 修复了原文件中的字符编码问题
2. 添加了ROE、毛利率等盈利能力指标映射
3. 整理了映射结构，便于维护
"""

# ==================== 资产负债表指标映射 ====================

BALANCE_SHEET_MAPPING = {
    # 股东权益
    "股东权益合计(净资产)": "total_owner_equities",
    "归属于母公司所有者权益合计": "total_owner_equities",
    "股本": "paid_in_capital",
    "未分配利润": "retained_earnings",

    # 流动资产
    "流动资产合计": "current_assets",
    "非流动资产合计": "non_current_assets",
    "货币资金": "cash_equivalents",
    "应收账款": "accounts_receivable",
    "存货": "inventory",

    # 固定资产
    "固定资产合计": "fixed_assets",
    "无形资产": "intangible_assets",

    # 流动负债
    "流动负债合计": "current_liabilities",
    "应付账款": "accounts_payable",

    # 非流动负债
    "非流动负债合计": "non_current_liabilities",
}

# ==================== 利润表指标映射 ====================

INCOME_STATEMENT_MAPPING = {
    # 收入
    "营业总收入": "total_operating_revenue",
    "营业收入": "operating_revenue",

    # 成本费用
    "营业总成本": "total_operating_cost",
    "营业成本": "operating_cost",
    "销售费用": "sales_expense",
    "管理费用": "administrative_expense",
    "财务费用": "finance_expense",

    # 利润
    "营业利润": "operating_profit",
    "利润总额": "total_profit",
    "净利润": "net_profit",
    "归属于母公司所有者的净利润": "net_profit",
    "基本每股收益": "basic_eps",
    "稀释每股收益": "diluted_eps",
}

# ==================== 盈利能力指标映射 ====================

# 新增：ROE、毛利率、净利率等
PROFITABILITY_INDICATORS = {
    # 使用AKShare字段名
    "净资产收益率(ROE)": "roe",
    "总资产报酬率(ROA)": "roa",
    "销售毛利率": "gross_profit_margin",
    "销售净利率": "net_profit_margin",

    # 如果数据库使用不同的字段名，可以在这里添加别名映射
}

# ==================== 成长性指标映射 ====================

GROWTH_INDICATORS = {
    "营业收入增长率": "revenue_growth_rate",
    "净利润增长率": "profit_growth_rate",
}

# ==================== 偿债能力指标映射 ====================

SOLVENCY_INDICATORS = {
    "资产负债率": "debt_to_asset_ratio",
    "权益比率": "equity_ratio",
    "流动比率": "current_ratio",
    "速动比率": "quick_ratio",
}

# ==================== 辅助函数 ====================

def get_all_indicators():
    """获取所有指标映射"""
    return {
        "balance_sheet": BALANCE_SHEET_MAPPING,
        "income_statement": INCOME_STATEMENT_MAPPING,
        "profitability": PROFITABILITY_INDICATORS,
        "growth": GROWTH_INDICATORS,
        "solvency": SOLVENCY_INDICATORS,
    }


def get_indicator_mapping(table_name: str, field_name: str) -> str:
    """
    获取指标映射

    Args:
        table_name: 表名（balance_sheet, income_statement等）
        field_name: AKShare返回的字段名

    Returns:
        str: 数据库字段名
    """
    mappings = get_all_indicators()

    if table_name in mappings:
        if field_name in mappings[table_name]:
            return mappings[table_name][field_name]

    # 如果没有找到，尝试直接匹配（处理可能的特殊字符）
    # 例如："總" -> "total"
    simplified = field_name.replace("總", "total").replace("爾", "growth")
    if simplified in ["total", "growth", "net", "cash"]:
        return simplified

    return field_name


def map_akshare_field_to_db(stock_code: str, field_name: str, value) -> str:
    """
    将AKShare字段映射到数据库字段名

    Args:
        stock_code: 股票代码
        field_name: AKShare返回的字段名
        value: 字段值

    Returns:
        tuple: (数据库字段名, 处理后的值)
    """
    db_field = get_indicator_mapping("financial_data", field_name)

    # 尝试处理特殊值
    if value is None or value == "" or value == "-":
        return db_field, None

    # 尝试转换为数字
    try:
        if isinstance(value, str):
            # 移除可能的特殊字符
            value = value.replace("總", "total").replace("爾", "growth")
            # 移除百分号和逗号
            value = value.replace("%", "").replace(",", "")
            float_value = float(value)
        else:
            float_value = float(value)
    except (ValueError, TypeError):
        float_value = None

    return db_field, float_value


# ==================== 综合指标映射（用于数据转换） ====================
# 说明：这个变量用于 akshare.py 和 fetch_financial_abstract_data.py 脚本
# 将各个子表的映射整合到一个字典中

INDICATOR_MAPPING = {
    "balance_sheet": BALANCE_SHEET_MAPPING,
    "income_statement": INCOME_STATEMENT_MAPPING,
    "financial_indicators": {**PROFITABILITY_INDICATORS, **GROWTH_INDICATORS, **SOLVENCY_INDICATORS}
}
