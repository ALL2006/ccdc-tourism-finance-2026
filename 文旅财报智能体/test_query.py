import sqlite3
import pandas as pd

conn = sqlite3.connect("data/database/tourism_finance.db")

# 测试智能查询的SQL逻辑
sql = """
WITH company_2024 AS (
    SELECT DISTINCT
        c.stock_code,
        c.company_name,
        f.revenue as value_2024
    FROM financial_data f
    JOIN companies c ON f.stock_code = c.stock_code
    WHERE f.report_date LIKE '2024%'
    AND f.revenue IS NOT NULL
    AND f.revenue > 0
),
company_2023 AS (
    SELECT DISTINCT
        c.stock_code,
        f.revenue as value_2023
    FROM financial_data f
    JOIN companies c ON f.stock_code = c.stock_code
    WHERE f.report_date LIKE '2023%'
    AND f.revenue IS NOT NULL
    AND f.revenue > 0
)
SELECT
    c2024.company_name,
    c2024.stock_code,
    c2023.value_2023,
    c2024.value_2024,
    ((c2024.value_2024 - c2023.value_2023) / ABS(c2023.value_2023)) * 100 as growth_rate
FROM company_2024 c2024
JOIN company_2023 c2023 ON c2024.stock_code = c2023.stock_code
WHERE c2023.value_2023 IS NOT NULL AND c2024.value_2024 IS NOT NULL
ORDER BY growth_rate DESC
LIMIT 10
"""

df = pd.read_sql_query(sql, conn)
print("=== 营收增长率查询结果 ===")
print(df.to_string())
print(f"\n总记录数: {len(df)}")

conn.close()
