"""
ESG数据导入脚本

将backend/data/cache/esg/目录下的ESG缓存数据导入到数据库。

数据格式：
- 文件名格式：{type}_{stock_code}_{year}.json
- 例如：carbon_sh600054_2024.json, employees_sh600054_2024.json
- 类型：carbon, environmental_investment, penalty, patents, employees

使用方法：
    python scripts/import_esg_data.py
"""

import sys
import os
import json
import sqlite3
from pathlib import Path
from typing import Dict, Any, List

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from data.repository.finance_repo import FinanceRepository


def parse_esg_filename(filename: str) -> tuple:
    """
    解析ESG文件名

    Args:
        filename: 文件名，如 carbon_sh600054_2024.json

    Returns:
        tuple: (type, stock_code, year)
    """
    # 移除.json后缀
    name_without_ext = filename.replace('.json', '')

    # 按下划线分割
    parts = name_without_ext.split('_')
    if len(parts) >= 3:
        data_type = parts[0]  # carbon, employees, etc.
        stock_code = parts[1]  # sh600054
        year = int(parts[2])  # 2024
        return data_type, stock_code, year
    return None, None, None


def load_esg_cache_data(cache_dir: str) -> Dict[str, Dict[str, Any]]:
    """
    加载所有ESG缓存数据

    Args:
        cache_dir: 缓存目录路径

    Returns:
        Dict: {(stock_code, year, type): data}
    """
    esg_data = {}
    cache_path = Path(cache_dir)

    if not cache_path.exists():
        print(f"缓存目录不存在: {cache_dir}")
        return esg_data

    # 遍历所有JSON文件
    json_files = list(cache_path.glob("*.json"))
    print(f"找到 {len(json_files)} 个ESG缓存文件")

    for json_file in json_files:
        try:
            # 解析文件名获取元数据
            data_type, stock_code, year = parse_esg_filename(json_file.name)
            if not data_type or not stock_code:
                continue

            # 读取JSON数据
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            key = (stock_code, year, data_type)
            esg_data[key] = data

        except Exception as e:
            print(f"读取文件失败 {json_file.name}: {e}")

    print(f"成功加载 {len(esg_data)} 条ESG数据")
    return esg_data


def import_esg_data(repo: FinanceRepository, esg_data: Dict[str, Dict[str, Any]]) -> int:
    """
    将ESG数据导入数据库

    Args:
        repo: 数据仓库
        esg_data: ESG数据字典

    Returns:
        int: 导入的记录数
    """
    imported = 0
    errors = 0

    for (stock_code, year, data_type), data in esg_data.items():
        try:
            # 检查是否已存在
            cursor = repo.conn.cursor()
            cursor.execute("""
                SELECT id FROM esg_data
                WHERE stock_code = ? AND year = ?
            """, (stock_code, year))

            if cursor.fetchone():
                # 记录已存在，更新
                cursor.execute("""
                    UPDATE esg_data
                    SET carbon_emissions = ?, environmental_investment = ?,
                        penalty_count = ?, green_patents = ?
                    WHERE stock_code = ? AND year = ?
                """, (
                    data.get("carbon_emissions", 0),
                    data.get("environmental_investment", 0),
                    data.get("penalty_count", 0),
                    data.get("green_patents", 0),
                    stock_code, year
                ))
            else:
                # 插入新记录
                cursor.execute("""
                    INSERT INTO esg_data
                    (stock_code, year, carbon_emissions, environmental_investment,
                     penalty_count, green_patents)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    stock_code, year,
                    data.get("carbon_emissions", 0),
                    data.get("environmental_investment", 0),
                    data.get("penalty_count", 0),
                    data.get("green_patents", 0)
                ))

            repo.conn.commit()
            imported += 1

        except Exception as e:
            errors += 1
            if errors <= 5:
                print(f"导入失败 ({stock_code}, {year}, {data_type}): {e}")

    print(f"ESG数据导入完成: 成功{imported}条，失败{errors}条")
    return imported


def main():
    """主函数"""
    print("\n" + "="*60)
    print("  ESG数据导入工具")
    print("="*60)

    # 初始化仓库
    repo = FinanceRepository()

    # 缓存目录
    cache_dir = Path(__file__).parent.parent / "backend" / "data" / "cache" / "esg"

    print(f"\n缓存目录: {cache_dir}")

    # 加载数据
    esg_data = load_esg_cache_data(str(cache_dir))

    if not esg_data:
        print("没有找到ESG缓存数据")
        return

    # 导入数据库
    print(f"\n开始导入...")
    imported = import_esg_data(repo, esg_data)

    # 验证结果
    cursor = repo.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM esg_data")
    total = cursor.fetchone()[0]

    print(f"\n数据库中ESG记录总数: {total}")
    print("\n导入完成！")


if __name__ == "__main__":
    main()
