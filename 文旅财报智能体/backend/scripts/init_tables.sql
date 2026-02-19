-- ============================================
-- 文旅财报智能体 - 数据库表结构初始化脚本
-- ============================================

-- 公司基本信息表
CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL UNIQUE,
    company_name TEXT NOT NULL,
    company_type TEXT,
    industry TEXT,
    listed_date TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- 财务数据表（简化版，用于快速查询）
CREATE TABLE IF NOT EXISTS financial_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,
    revenue REAL,
    net_profit REAL,
    total_assets REAL,
    total_liabilities REAL,
    owner_equities REAL,
    roe REAL,
    roa REAL,
    debt_to_asset_ratio REAL,
    current_ratio REAL,
    gross_profit_margin REAL,
    net_profit_margin REAL,
    revenue_growth_rate REAL,
    profit_growth_rate REAL,
    UNIQUE(stock_code, report_date, report_type)
);

-- 季度数据表
CREATE TABLE IF NOT EXISTS quarterly_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    quarter TEXT NOT NULL,
    revenue REAL,
    profit REAL,
    growth_rate REAL,
    UNIQUE(stock_code, quarter)
);

-- 资产负债表
CREATE TABLE IF NOT EXISTS balance_sheet (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,
    current_assets REAL,
    cash_equivalents REAL,
    accounts_receivable REAL,
    inventory REAL,
    non_current_assets REAL,
    fixed_assets REAL,
    intangible_assets REAL,
    current_liabilities REAL,
    accounts_payable REAL,
    short_term_borrowings REAL,
    non_current_liabilities REAL,
    long_term_borrowings REAL,
    total_owner_equities REAL,
    paid_in_capital REAL,
    retained_earnings REAL,
    UNIQUE(stock_code, report_date, report_type)
);

-- 利润表
CREATE TABLE IF NOT EXISTS income_statement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,
    total_operating_revenue REAL,
    operating_revenue REAL,
    total_operating_cost REAL,
    operating_cost REAL,
    sales_expense REAL,
    administrative_expense REAL,
    finance_expense REAL,
    operating_profit REAL,
    total_profit REAL,
    income_tax_expense REAL,
    net_profit REAL,
    basic_eps REAL,
    diluted_eps REAL,
    UNIQUE(stock_code, report_date, report_type)
);

-- 现金流量表
CREATE TABLE IF NOT EXISTS cash_flow_statement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,
    net_cash_from_operating REAL,
    net_cash_from_investing REAL,
    net_cash_from_financing REAL,
    net_cash_increase REAL,
    cash_at_beginning REAL,
    cash_at_end REAL,
    UNIQUE(stock_code, report_date, report_type)
);

-- 财务指标表
CREATE TABLE IF NOT EXISTS financial_indicators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,
    roe REAL,
    roa REAL,
    gross_profit_margin REAL,
    net_profit_margin REAL,
    debt_to_asset_ratio REAL,
    current_ratio REAL,
    quick_ratio REAL,
    equity_multiplier REAL,
    revenue_growth_rate REAL,
    profit_growth_rate REAL,
    UNIQUE(stock_code, report_date, report_type)
);

-- ESG数据表
CREATE TABLE IF NOT EXISTS esg_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    year INTEGER NOT NULL,
    report_date TEXT NOT NULL,
    -- 环境维度
    carbon_emissions REAL,
    environmental_investment REAL,
    penalty_count INTEGER,
    green_patents INTEGER,
    energy_consumption REAL,
    renewable_energy_ratio REAL,
    -- 社会维度
    employee_count INTEGER,
    social_security_ratio REAL,
    customer_satisfaction REAL,
    community_investment REAL,
    employee_training_hours REAL,
    gender_diversity REAL,
    -- 治理维度
    independent_directors INTEGER,
    board_size INTEGER,
    board_diversity REAL,
    related_transactions REAL,
    audit_opinion TEXT,
    executive_turnover REAL,
    -- ESG评分
    e_score REAL,
    s_score REAL,
    g_score REAL,
    esg_score REAL,
    esg_rating TEXT,
    esg_level TEXT,
    industry_percentile REAL,
    UNIQUE(stock_code, year)
);

-- 股价表
CREATE TABLE IF NOT EXISTS stock_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    trade_date TEXT NOT NULL,
    open_price REAL,
    high_price REAL,
    low_price REAL,
    close_price REAL,
    volume REAL,
    amount REAL,
    amplitude REAL,
    change_pct REAL,
    change_amount REAL,
    turnover REAL,
    UNIQUE(stock_code, trade_date)
);

-- 分红历史表
CREATE TABLE IF NOT EXISTS dividend_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    dividend_year INTEGER NOT NULL,
    cash_dividend REAL,
    bonus_share_ratio REAL,
    capital_reserve_ratio REAL,
    record_date TEXT,
    ex_dividend_date TEXT,
    payout_date TEXT,
    dividend_per_share REAL,
    announcement_date TEXT,
    UNIQUE(stock_code, dividend_year)
);

-- ESG基准表
CREATE TABLE IF NOT EXISTS esg_benchmarks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    industry TEXT NOT NULL,
    year INTEGER NOT NULL,
    e_avg REAL,
    s_avg REAL,
    g_avg REAL,
    sample_size INTEGER,
    data_source TEXT,
    UNIQUE(industry, year)
);

-- 对话缓存表
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    user_message TEXT NOT NULL,
    ai_response TEXT NOT NULL,
    metadata TEXT
);
