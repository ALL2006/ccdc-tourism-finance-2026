-- 数据库性能优化索引
-- 文件: backend/data/database/migrations/add_indexes.sql
-- 用途: 优化常用查询性能

-- ============================================
-- 财务数据表索引
-- ============================================

-- 股票代码和报告日期复合索引（最常用）
CREATE INDEX IF NOT EXISTS idx_financial_stock_date
    ON financial_data(stock_code, report_date DESC);

-- 报告类型和日期索引（用于过滤年报/季报）
CREATE INDEX IF NOT EXISTS idx_financial_report_type_date
    ON financial_data(report_type, report_date DESC);

-- 营收降序索引（用于排名查询）
CREATE INDEX IF NOT EXISTS idx_financial_revenue
    ON financial_data(revenue DESC)
    WHERE revenue IS NOT NULL;

-- 净利润降序索引
CREATE INDEX IF NOT EXISTS idx_financial_net_profit
    ON financial_data(net_profit DESC)
    WHERE net_profit IS NOT NULL;

-- ============================================
-- 公司表索引
-- ============================================

-- 公司名称不区分大小写索引（用于模糊搜索）
CREATE INDEX IF NOT EXISTS idx_company_name_lower
    ON companies(company_name COLLATE NOCASE);

-- 公司类型索引
CREATE INDEX IF NOT EXISTS idx_company_type
    ON companies(company_type);

-- ============================================
-- 股价行情表索引
-- ============================================

CREATE INDEX IF NOT EXISTS idx_stock_price_date
    ON stock_prices(stock_code, date DESC);

CREATE INDEX IF NOT EXISTS idx_stock_price_date_close
    ON stock_prices(date DESC, close)
    WHERE close IS NOT NULL;

-- ============================================
-- 现金流量表索引
-- ============================================

CREATE INDEX IF NOT EXISTS idx_cash_flow_stock_date
    ON cash_flow_statement(stock_code, report_date DESC);

-- 经营现金流索引（用于现金流风险检测）
CREATE INDEX IF NOT EXISTS idx_cash_flow_operating
    ON cash_flow_statement(operating_cash_flow DESC)
    WHERE operating_cash_flow IS NOT NULL;

-- ============================================
-- ESG数据表索引
-- ============================================

CREATE INDEX IF NOT EXISTS idx_esg_stock_year
    ON esg_data(stock_code, year DESC);

CREATE INDEX IF NOT EXISTS idx_esg_rating
    ON esg_data(esg_rating DESC);

-- ============================================
-- 对话缓存表索引
-- ============================================

CREATE INDEX IF NOT EXISTS idx_conversation_session_time
    ON conversations(session_id, timestamp DESC);

-- ============================================
-- 分析性能优化
-- ============================================

-- 分析表
ANALYZE financial_data;
ANALYZE companies;
ANALYZE stock_prices;
ANALYZE esg_data;

-- ============================================
-- 覆盖索引优化
-- ============================================

-- 常用查询的覆盖索引：公司信息 + 财务指标
-- 用于：获取公司基本信息的同时获取核心财务指标
CREATE INDEX IF NOT EXISTS idx_financial_covering
    ON financial_data(stock_code, report_date, report_type, revenue, net_profit, roe)
    WHERE report_type = 'annual';

-- ============================================
-- 索引使用说明
-- ============================================

-- 验证索引是否创建成功
-- 语法: EXPLAIN QUERY PLAN <sql>
-- 示例: EXPLAIN QUERY PLAN SELECT * FROM financial_data WHERE stock_code = 'sh600054' ORDER BY report_date DESC;
