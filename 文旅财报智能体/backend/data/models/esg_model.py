"""
ESG数据模型和数据库初始化

定义ESG数据结构和创建数据库表。
包含ESG数据和行业基准表。
"""

import sqlite3
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field


class ESGDataModel(BaseModel):
    """
    ESG数据模型

    表示一家公司在特定年份的ESG（环境、社会、治理）数据。
    """
    id: Optional[int] = Field(default=None, description="数据库主键ID")
    stock_code: str = Field(..., description="股票代码，如sh600054")
    year: int = Field(..., description="年份，如2024")
    report_date: str = Field(..., description="报告日期，如2024-12-31")

    # 数据版本和质量字段
    created_at: Optional[str] = Field(default=None, description="数据创建时间")
    updated_at: Optional[str] = Field(default=None, description="数据更新时间")
    data_quality_score: Optional[float] = Field(default=0, description="数据质量评分")
    data_source_version: Optional[str] = Field(default="1.0", description="数据来源版本")

    # 环境维度数据
    carbon_emissions: Optional[float] = Field(default=None, description="碳排放量（吨）")
    environmental_investment: Optional[float] = Field(default=None, description="环保投资额（万元）")
    penalty_count: Optional[int] = Field(default=0, description="环保处罚次数")
    green_patents: Optional[int] = Field(default=0, description="绿色专利数")
    energy_consumption: Optional[float] = Field(default=None, description="能源消耗（吨标准煤）")
    renewable_energy_ratio: Optional[float] = Field(default=None, description="可再生能源占比（%）")

    # 社会维度数据
    employee_count: Optional[int] = Field(default=None, description="员工人数（人）")
    social_security_ratio: Optional[float] = Field(default=None, description="社保缴纳率（%）")
    customer_satisfaction: Optional[float] = Field(default=None, description="客户满意度（分）")
    community_investment: Optional[float] = Field(default=None, description="社区投资额（万元）")
    employee_training_hours: Optional[float] = Field(default=None, description="员工培训时长（小时/年）")
    gender_diversity: Optional[float] = Field(default=None, description="性别多样性（%）")

    # 治理维度数据
    independent_directors: Optional[int] = Field(default=None, description="独立董事数（人）")
    board_size: Optional[int] = Field(default=None, description="董事会规模（人）")
    board_diversity: Optional[float] = Field(default=None, description="董事会多样性（%）")
    related_transactions: Optional[float] = Field(default=None, description="关联交易额（万元）")
    audit_opinion: Optional[str] = Field(default=None, description="审计意见")
    executive_turnover: Optional[float] = Field(default=None, description="高管离职率（%）")

    # 评分字段（分析后填充）
    e_score: Optional[float] = Field(default=None, description="环境维度评分")
    s_score: Optional[float] = Field(default=None, description="社会维度评分")
    g_score: Optional[float] = Field(default=None, description="治理维度评分")
    esg_total: Optional[float] = Field(default=None, description="ESG总分")

    class Config:
        """Pydantic配置"""
        json_schema_extra = {
            "example": {
                "stock_code": "sh600054",
                "year": 2024,
                "report_date": "2024-12-31",
                "carbon_emissions": 2000,
                "environmental_investment": 500,
                "penalty_count": 0,
                "green_patents": 5
            }
        }


class ESGBenchmarkModel(BaseModel):
    """
    ESG行业基准模型

    表示文旅行业在某年份的ESG基准数据。
    """
    id: Optional[int] = Field(default=None, description="数据库主键ID")
    industry: str = Field(..., description="行业名称")
    year: int = Field(..., description="年份")

    # 各维度平均值
    e_avg: Optional[float] = Field(default=None, description="环境维度平均分")
    s_avg: Optional[float] = Field(default=None, description="社会维度平均分")
    g_avg: Optional[float] = Field(default=None, description="治理维度平均分")
    esg_avg: Optional[float] = Field(default=None, description="ESG总分平均")

    # 统计信息
    sample_size: Optional[int] = Field(default=None, description="样本公司数")
    data_source: Optional[str] = Field(default=None, description="数据来源")
    updated_at: Optional[str] = Field(default=None, description="更新时间")


def create_esg_tables(db_path: str = "data/database/tourism_finance.db"):
    """
    创建ESG相关数据库表

    Args:
        db_path: 数据库文件路径
    """
    # 确保目录存在
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 创建ESG数据表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS esg_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            year INTEGER NOT NULL,
            report_date TEXT,

            -- 数据版本和质量字段
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            data_quality_score REAL DEFAULT 0,
            data_source_version TEXT DEFAULT '1.0',

            -- 环境维度
            carbon_emissions REAL,
            environmental_investment REAL,
            penalty_count INTEGER DEFAULT 0,
            green_patents INTEGER DEFAULT 0,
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

            -- 评分字段
            e_score REAL,
            s_score REAL,
            g_score REAL,
            esg_total REAL,

            UNIQUE(stock_code, year)
        )
    """)

    # 创建ESG行业基准表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS esg_benchmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            industry TEXT NOT NULL,
            year INTEGER NOT NULL,
            e_avg REAL,
            s_avg REAL,
            g_avg REAL,
            esg_avg REAL,
            sample_size INTEGER,
            data_source TEXT,
            updated_at TEXT DEFAULT (datetime('now')),
            UNIQUE(industry, year)
        )
    """)

    # 创建索引
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_esg_stock_year
        ON esg_data(stock_code, year)
    """)

    conn.commit()
    conn.close()

    print(f"ESG数据表创建完成: {db_path}")


def main():
    """主函数 - 创建ESG数据表"""
    import sys

    db_path = "data/database/tourism_finance.db"

    if len(sys.argv) > 1:
        db_path = sys.argv[1]

    create_esg_tables(db_path)


if __name__ == "__main__":
    main()
