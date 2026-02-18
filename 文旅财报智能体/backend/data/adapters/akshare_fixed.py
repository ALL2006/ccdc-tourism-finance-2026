"""
AKShare数据适配器（修复版）

修复内容：
1. 使用修复版字段映射（indicator_mapping_fixed.py）
2. 优化字段映射，添加缺失的ROE、毛利率等指标
3. 简化数据处理逻辑

使用方式：
在main.py或初始化脚本中使用：
    from backend.data.adapters.akshare_fixed import AKShareAdapter as AKShareAdapter
"""

import akshare as ak
import pandas as pd
from typing import List, Dict, Any, Optional
from pathlib import Path
import sys

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from .base import DataAdapter


class AKShareAdapterFixed(DataAdapter):
    """
    AKShare数据适配器（修复版）

    主要改进：
    1. 使用修复版字段映射，解决ROE等字段显示N/A问题
    2. 添加更多字段映射，提高数据完整性
    3. 优化数据处理逻辑
    """

    name = "AKShare（修复版）"

    # 8家目标公司
    COMPANIES = [
        {"stock_code": "sh600054", "company_name": "黄山旅游", "type": "景点旅游"},
        {"stock_code": "sz000888", "company_name": "峨眉山A", "type": "景点旅游"},
        {"stock_code": "sz002059", "company_name": "云南旅游", "type": "景点旅游"},
        {"stock_code": "sh600138", "company_name": "中青旅", "type": "旅行社"},
        {"stock_code": "sh601888", "company_name": "中国中免", "type": "旅行社"},
        {"stock_code": "sz300144", "company_name": "宋城演艺", "type": "文化娱乐"},
        {"stock_code": "sz000069", "company_name": "华侨城A", "type": "文化娱乐"},
        {"stock_code": "sh600754", "company_name": "锦江酒店", "type": "酒店餐饮"},
    ]

    def __init__(self):
        """初始化适配器"""
        # 暂时显示加载提示
        print(f"[{self.name}] 正在加载，使用修复版字段映射...")

    def get_stock_list(self) -> List[Dict[str, Any]]:
        """
        获取文旅公司股票列表
        """
        return self.COMPANIES

    def get_financial_data(
        self,
        stock_code: str,
        start_date: str = None,
        end_date: str = None
    ) -> List[Dict[str, Any]]:
        """
        获取财务数据（使用stock_financial_abstract接口）

        优化：使用修复后的映射，提高字段匹配度
        """
        code = self._extract_code(stock_code)

        try:
            # 使用财务摘要接口
            df = ak.stock_finacial_abstract(
                symbol=code,
                start_date=start_date,
                end_date=end_date
            )

            if df.empty:
                return []

            # 优先使用修复版映射
            from backend.data.config.indicator_mapping_fixed import INDICATOR_MAPPING

            # 转换为数据库格式
            records = []
            for _, row in df.iterrows():
                record = {}

                # 映射每个指标
                for indicator_name, db_field in INDICATOR_MAPPING.get("financial_data", {}).items():
                    # 尝试从AKShare数据中获取值
                    if indicator_name in row:
                        value = row[indicator_name]
                        # 处理特殊值
                        if pd.notna(value) and str(value).strip():
                            # 尝试转换并清理
                            if isinstance(value, str):
                                # 移除可能的引号和百分号
                                value = value.replace("總", "总").replace("爾", "增").replace(",", "").replace("%", "")
                                # 尝试转为数字
                                try:
                                    value = float(value)
                                except:
                                    pass
                            # 如果有效数值，存入数据库字段
                            if value and value != "-":
                                record[db_field] = value

                record["stock_code"] = code
                record["report_date"] = row.get("报告期", "")
                records.append(record)

            return records

        except Exception as e:
            print(f"[{self.name}] 获取财务数据失败: {e}")
            return []

    def get_company_info(self, stock_code: str) -> Dict[str, Any]:
        """
        获取公司基本信息
        """
        code = self._extract_code(stock_code)

        try:
            # 使用个股信息接口
            df = ak.stock_individual_info_em(symbol=code)

            if df.empty:
                return None

            # 提取第一行数据
            row = df.iloc[0]

            return {
                "stock_code": code,
                "company_name": row.get("股票简称", ""),
                "company_type": row.get("行业", ""),
                "listing_date": row.get("上市日期", ""),
            }

        except Exception as e:
            print(f"[{self.name}] 获取公司信息失败: {e}")
            return None
