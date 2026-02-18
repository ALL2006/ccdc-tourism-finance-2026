"""
财务指标映射配置模块

本模块定义了从AKShare API返回的指标名称到数据库字段名的映射关系。

注意：AKShare API返回的某些字段名可能是中文或有特殊格式，
需要在这里建立正确的映射关系。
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
}

# ==================== 现金流量表指标映射 ====================

CASH_FLOW_STATEMENT_MAPPING = {
    # 经营活动
    "经营活动产生的现金流量净额": "net_cash_from_operating",
    "经营现金流量净额": "net_cash_from_operating",
    "投资活动产生的现金流量净额": "net_cash_from_investing",
    "投资现金流量净额": "net_cash_from_investing",
    "筹资活动产生的现金流量净额": "net_cash_from_financing",
    "筹资现金流量净额": "net_cash_from_financing",

    # 现金及现金等价物净增加额
    "现金及现金等价物净增加额": "net_cash_increase",
    "期初现金及现金等价物余额": "cash_at_beginning",
    "期末现金及现金等价物余额": "cash_at_end",
}

# ==================== 财务指标表字段映射（优先使用AKShare字段） ====================
# 说明：优先使用AKShare stock_financial_abstract接口，因为它返回的数据更完整

# 盈利能力指标（优先级）
PROFITABILITY_INDICATORS = {
    # 使用AKShare字段名
    "roe": "roe",                      # 净资产收益率
    "roa": "roa",                      # 总资产报酬率
    "gross_profit_margin": "gross_profit_margin",  # 销售毛利率
    "net_profit_margin": "net_profit_margin",    # 销售净利率
    "basic_eps": "basic_eps",              # 基本每股收益
    "diluted_eps": "diluted_eps",           # 稀释每股收益
}

# 成长性指标
GROWTH_INDICATORS = {
    "revenue_growth_rate": "revenue_growth_rate",  # 营业收入增长率
    "profit_growth_rate": "profit_growth_rate",     # 净利润增长率
}

# 偿债能力指标
SOLVENCY_INDICATORS = {
    "debt_to_asset_ratio": "debt_to_asset_ratio",     # 资产负债率
    "equity_ratio": "equity_ratio",              # 权益比率
    "current_ratio": "current_ratio",           # 流动比率
    "quick_ratio": "quick_ratio",             # 速动比率
}

# ==================== 辅助函数 ====================

def get_all_indicators():
    """获取所有财务指标映射配置"""
    return {
        "profitability": list(PROFITABILITY_INDICATORS.keys()),
        "growth": list(GROWTH_INDICATORS.keys()),
        "solvency": list(SOLVENCY_INDICATORS.keys()),
    }

# ==================== 综合指标映射（用于fetch_financial_abstract_data.py） ====================
# 注意：这个变量用于fetch_financial_abstract_data.py脚本
# 将各个子表的映射整合到一个字典中

INDICATOR_MAPPING = {
    "balance_sheet": BALANCE_SHEET_MAPPING,
    "income_statement": INCOME_STATEMENT_MAPPING,
    "cash_flow_statement": CASH_FLOW_STATEMENT_MAPPING,
    "financial_indicators": {**PROFITABILITY_INDICATORS, **GROWTH_INDICATORS, **SOLVENCY_INDICATORS}
}
