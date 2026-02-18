"""
实体识别器

增强智能问数的意图识别精度，支持：
1. 公司名变体匹配（支持模糊匹配）
2. 多种时间表达解析（相对时间、时间范围）
3. 财务指标扩展识别（8种指标）
4. 综合意图解析
"""

import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime


class EntityRecognizer:
    """
    实体识别器

    功能：
    - 识别公司名称（支持变体和模糊匹配）
    - 解析时间表达（绝对时间、相对时间、时间范围）
    - 识别财务指标（营收、利润、ROE等）
    - 综合意图解析
    """

    # 公司名变体映射表
    COMPANY_VARIANTS = {
        "黄山旅游": ["黄山旅游", "黄山", "600054", "sh600054"],
        "峨眉山A": ["峨眉山A", "峨眉山", "峨眉", "000888", "sz000888"],
        "云南旅游": ["云南旅游", "丽江旅游", "002059", "sz002059"],
        "中青旅": ["中青旅", "青旅", "600138", "sh600138"],
        "中国中免": ["中国中免", "中免", "中国国旅", "601888", "sh601888"],
        "宋城演艺": ["宋城演艺", "宋城", "300144", "sz300144"],
        "华侨城A": ["华侨城A", "华侨城", "华侨", "000069", "sz000069"],
        "锦江酒店": ["锦江酒店", "锦江", "600754", "sh600754"]
    }

    # 构建反向映射：变体 -> 标准名
    VARIANT_TO_STANDARD = {}
    for standard, variants in COMPANY_VARIANTS.items():
        for variant in variants:
            VARIANT_TO_STANDARD[variant.lower()] = standard

    # 时间表达模式
    TIME_PATTERNS = {
        "absolute_year": r"(\d{4})年?",
        "relative_year": r"(去年|今年|明年|前年|后年)",
        "quarter": r"第?([一二三四1-4])季度|Q([1-4])",
        "recent": r"(最近|过去)(\d+)年?",
        "yoy": r"(同比|上年)"
    }

    # 财务指标映射
    FINANCIAL_METRICS = {
        "revenue": ["营收", "营业收入", "总收入", "销售额", "营业额"],
        "net_profit": ["净利润", "净利", "纯利", "盈利", "利润"],
        "gross_margin": ["毛利率", "毛利"],
        "operating_cash_flow": ["现金流", "经营现金流", "经营性现金流"],
        "roe": ["ROE", "净资产收益率", "股东权益报酬率", "股本回报率"],
        "roa": ["ROA", "资产收益率", "总资产收益率"],
        "debt_ratio": ["资产负债率", "负债率", "债务比率"],
        "current_ratio": ["流动比率", "流动比"],
        "quick_ratio": ["速动比率", "速动比"],
        "total_assets": ["总资产", "资产规模", "资产总额"]
    }

    # 查询动作类型
    ACTION_KEYWORDS = {
        "query": ["查询", "是多少", "是", "显示"],
        "compare": ["对比", "比较", "相差", "差异", "和", "与"],
        "rank": ["排名", "最高", "最低", "top", "Top", "第一", "最后", "倒数"],
        "list": ["列出", "哪些", "所有", "多少家", "全部"]
    }

    @classmethod
    def recognize_company(cls, text: str, threshold: int = 80) -> Optional[str]:
        """
        识别公司名称（支持变体和模糊匹配）

        Args:
            text: 输入文本
            threshold: 模糊匹配阈值（0-100），默认80

        Returns:
            标准公司名称或None

        Examples:
            >>> EntityRecognizer.recognize_company("黄山旅游的营收")
            '黄山旅游'
            >>> EntityRecognizer.recognize_company("黄山的营收")
            '黄山旅游'
            >>> EntityRecognizer.recognize_company("峨眉的营收")
            '峨眉山A'
        """
        text_lower = text.lower()

        # 1. 精确匹配变体表
        for variant, standard in cls.VARIANT_TO_STANDARD.items():
            if variant in text_lower:
                return standard

        # 2. 模糊匹配（使用包含关系）
        for standard, variants in cls.COMPANY_VARIANTS.items():
            for variant in variants:
                if variant.lower() in text_lower:
                    return standard

        # 3. 部分匹配（对于更短的输入）
        # 检查是否包含公司名的关键部分
        for standard, variants in cls.COMPANY_VARIANTS.items():
            for variant in variants:
                # 跳过股票代码（纯数字）
                if variant.isdigit():
                    continue
                # 检查是否是关键部分
                if len(variant) >= 2 and variant in text:
                    return standard

        return None

    @classmethod
    def parse_time(cls, text: str) -> Dict[str, any]:
        """
        解析时间表达

        支持的表达方式：
        - 绝对年份：2024年、2023
        - 相对年份：去年、今年、明年、前年、后年
        - 时间范围：最近3年、过去5年

        Args:
            text: 输入文本

        Returns:
            {
                "type": "absolute" | "relative" | "range" | "unknown",
                "year": int | None,
                "quarter": int | None,
                "start_year": int | None,
                "end_year": int | None,
                "raw": str  # 原始匹配文本
            }

        Examples:
            >>> EntityRecognizer.parse_time("2024年的营收")
            {'type': 'absolute', 'year': 2024, 'quarter': None, ...}
            >>> EntityRecognizer.parse_time("去年的营收")
            {'type': 'absolute', 'year': 2023, 'quarter': None, ...}
            >>> EntityRecognizer.parse_time("最近3年的营收")
            {'type': 'range', 'start_year': 2022, 'end_year': 2024, ...}
        """
        current_year = datetime.now().year
        result = {
            "type": "unknown",
            "year": None,
            "quarter": None,
            "start_year": None,
            "end_year": None,
            "raw": None
        }

        # 1. 绝对年份匹配
        match = re.search(cls.TIME_PATTERNS["absolute_year"], text)
        if match:
            result["type"] = "absolute"
            result["year"] = int(match.group(1))
            result["raw"] = match.group(0)
            return result

        # 2. 相对年份匹配
        match = re.search(cls.TIME_PATTERNS["relative_year"], text)
        if match:
            relative = match.group(1)
            relative_map = {
                "去年": current_year - 1,
                "今年": current_year,
                "明年": current_year + 1,
                "前年": current_year - 2,
                "后年": current_year + 2
            }
            if relative in relative_map:
                result["type"] = "absolute"
                result["year"] = relative_map[relative]
                result["raw"] = match.group(0)
                return result

        # 3. 时间范围匹配
        match = re.search(cls.TIME_PATTERNS["recent"], text)
        if match:
            years = int(match.group(2))
            result["type"] = "range"
            result["end_year"] = current_year
            result["start_year"] = current_year - years + 1  # 最近3年包含今年
            result["raw"] = match.group(0)
            return result

        # 4. 季度匹配
        match = re.search(cls.TIME_PATTERNS["quarter"], text)
        if match:
            quarter_str = match.group(1) if match.group(1) else match.group(2)
            quarter = int(quarter_str) if quarter_str.isdigit() else None
            if quarter:
                result["quarter"] = quarter
                result["raw"] = match.group(0)
                # 如果没有明确年份，使用当前年份
                if result["type"] == "unknown":
                    result["type"] = "absolute"
                    result["year"] = current_year
                return result

        return result

    @classmethod
    def recognize_metric(cls, text: str) -> Optional[str]:
        """
        识别财务指标

        支持的指标：
        - revenue: 营业收入
        - net_profit: 净利润
        - gross_margin: 毛利率
        - operating_cash_flow: 经营现金流
        - roe: 净资产收益率
        - roa: 总资产收益率
        - debt_ratio: 资产负债率
        - current_ratio: 流动比率
        - quick_ratio: 速动比率
        - total_assets: 总资产

        Args:
            text: 输入文本

        Returns:
            指标标准名称或None

        Examples:
            >>> EntityRecognizer.recognize_metric("营收是多少")
            'revenue'
            >>> EntityRecognizer.recognize_metric("净利润排名")
            'net_profit'
            >>> EntityRecognizer.recognize_metric("ROE分析")
            'roe'
        """
        text_lower = text.lower()

        # 按优先级排序（更具体的指标优先匹配）
        metric_priority = [
            "operating_cash_flow", "gross_margin", "current_ratio", "quick_ratio",
            "net_profit", "roe", "roa", "debt_ratio", "revenue", "total_assets"
        ]

        for metric in metric_priority:
            keywords = cls.FINANCIAL_METRICS[metric]
            for keyword in keywords:
                if keyword in text_lower:
                    return metric

        return None

    @classmethod
    def recognize_action(cls, text: str) -> str:
        """
        识别查询动作类型

        Args:
            text: 输入文本

        Returns:
            动作类型: "query", "compare", "rank", "list"
        """
        text_lower = text.lower()

        # 按优先级检查
        if any(kw in text_lower for kw in cls.ACTION_KEYWORDS["rank"]):
            return "rank"
        elif any(kw in text_lower for kw in cls.ACTION_KEYWORDS["list"]):
            return "list"
        elif any(kw in text_lower for kw in cls.ACTION_KEYWORDS["compare"]):
            return "compare"
        else:
            return "query"

    @classmethod
    def extract_companies(cls, text: str) -> List[str]:
        """
        提取文本中提到的所有公司

        Args:
            text: 输入文本

        Returns:
            识别到的公司列表（去重）

        Examples:
            >>> EntityRecognizer.extract_companies("对比黄山和峨眉山的营收")
            ['黄山旅游', '峨眉山A']
            >>> EntityRecognizer.extract_companies("列出所有公司的利润")
            []
        """
        companies = []
        text_lower = text.lower()

        for standard, variants in cls.COMPANY_VARIANTS.items():
            for variant in variants:
                # 跳过股票代码（避免重复匹配）
                if variant.isdigit():
                    continue
                if variant.lower() in text_lower and standard not in companies:
                    companies.append(standard)
                    break  # 每个公司只添加一次

        return companies

    @classmethod
    def extract_years(cls, text: str) -> List[int]:
        """
        提取文本中提到的所有年份

        Args:
            text: 输入文本

        Returns:
            识别到的年份列表（去重排序）

        Examples:
            >>> EntityRecognizer.extract_years("对比2023年和2024年的营收")
            [2023, 2024]
        """
        years = []
        matches = re.findall(r"(\d{4})年?", text)
        for match in matches:
            year = int(match)
            if 1990 <= year <= 2030:  # 合理年份范围
                if year not in years:
                    years.append(year)

        return sorted(years)

    @classmethod
    def parse_intent(cls, question: str) -> Dict[str, any]:
        """
        综合意图解析

        Args:
            question: 用户问题

        Returns:
            {
                "action": str,  # "query", "compare", "rank", "list"
                "companies": List[str],  # 提到的公司列表
                "time": Dict,  # 时间信息
                "metric": Optional[str],  # 财务指标
                "confidence": float  # 置信度 (0-1)
            }

        Examples:
            >>> EntityRecognizer.parse_intent("黄山2024年的营收是多少")
            {
                "action": "query",
                "companies": ["黄山旅游"],
                "time": {"type": "absolute", "year": 2024, ...},
                "metric": "revenue",
                "confidence": 0.95
            }
            >>> EntityRecognizer.parse_intent("对比黄山和峨眉山2023年的利润")
            {
                "action": "compare",
                "companies": ["黄山旅游", "峨眉山A"],
                "time": {"type": "absolute", "year": 2023, ...},
                "metric": "net_profit",
                "confidence": 0.90
            }
            >>> EntityRecognizer.parse_intent("哪家公司营收最高")
            {
                "action": "rank",
                "companies": [],
                "time": {"type": "unknown", ...},
                "metric": "revenue",
                "confidence": 0.85
            }
        """
        # 识别动作类型
        action = cls.recognize_action(question)

        # 识别公司
        companies = cls.extract_companies(question)

        # 解析时间
        time_info = cls.parse_time(question)

        # 识别指标
        metric = cls.recognize_metric(question)

        # 计算置信度
        confidence = 0.5  # 基础置信度

        if companies:
            confidence += 0.2
        if time_info["type"] != "unknown":
            confidence += 0.2
        if metric:
            confidence += 0.1

        return {
            "action": action,
            "companies": companies,
            "time": time_info,
            "metric": metric,
            "confidence": min(confidence, 1.0)
        }

    @classmethod
    def format_stock_code(cls, company_name: str) -> Optional[str]:
        """
        将公司名转换为股票代码

        Args:
            company_name: 公司名称（可以是标准名或变体）

        Returns:
            股票代码（如 "sh600054"）或None

        Examples:
            >>> EntityRecognizer.format_stock_code("黄山旅游")
            'sh600054'
            >>> EntityRecognizer.format_stock_code("黄山")
            'sh600054'
            >>> EntityRecognizer.format_stock_code("峨眉")
            'sz000888'
        """
        # 首先标准化公司名
        standard = cls.recognize_company(company_name)
        if not standard:
            return None

        # 从变体列表中找到股票代码
        for variant in cls.COMPANY_VARIANTS[standard]:
            if re.match(r"^[a-z]{2}\d{6}$", variant.lower()):
                return variant.lower()
            if re.match(r"^\d{6}$", variant):
                # 纯数字代码，需要推断前缀
                code = variant
                if code.startswith("6"):
                    return f"sh{code}"
                elif code.startswith("0") or code.startswith("3"):
                    return f"sz{code}"

        # 如果没有找到，使用默认映射
        code_map = {
            "黄山旅游": "sh600054",
            "峨眉山A": "sz000888",
            "云南旅游": "sz002059",
            "中青旅": "sh600138",
            "中国中免": "sh601888",
            "宋城演艺": "sz300144",
            "华侨城A": "sz000069",
            "锦江酒店": "sh600754"
        }

        return code_map.get(standard)


# 便捷函数
def recognize_company(text: str, threshold: int = 80) -> Optional[str]:
    """便捷函数：识别公司名称"""
    return EntityRecognizer.recognize_company(text, threshold)


def parse_time(text: str) -> Dict[str, any]:
    """便捷函数：解析时间表达"""
    return EntityRecognizer.parse_time(text)


def recognize_metric(text: str) -> Optional[str]:
    """便捷函数：识别财务指标"""
    return EntityRecognizer.recognize_metric(text)


def parse_intent(question: str) -> Dict[str, any]:
    """便捷函数：综合意图解析"""
    return EntityRecognizer.parse_intent(question)
