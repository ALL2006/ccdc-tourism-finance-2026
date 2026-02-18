"""
Tushare数据适配器

本模块实现了基于Tushare的数据源适配器，用于获取A股文旅上市公司的财务数据。

Tushare是一个专业的财经数据接口，提供更全面和准确的财务数据。
使用Tushare需要注册并获取API token。

注册地址：https://tushare.pro/register
Token获取：登录后 -> 个人中心 -> API Token

注意事项：
1. 免费用户有调用频率限制（每分钟120次）
2. 部分高级接口需要积分（可通过签到获取）
3. 建议将token配置在环境变量中
"""

import os
from typing import List, Dict, Any, Optional
from .base import DataAdapter


class TushareAdapter(DataAdapter):
    """
    Tushare数据适配器

    使用Tushare库获取A股文旅上市公司的专业财务数据。

    目标公司（8家）：
        - 景点旅游：黄山旅游、峨眉山A、云南旅游
        - 旅行社：中青旅、中国中免
        - 文化娱乐：宋城演艺、华侨城A
        - 酒店餐饮：锦江酒店

    Attributes:
        name: 适配器名称
        COMPANIES: 目标公司列表
        ts: Tushare API实例
        token: API token

    Example:
        >>> adapter = TushareAdapter(token="your_token_here")
        >>> companies = adapter.get_stock_list()
        >>> data = adapter.get_financial_data("600054.SH", "20200101", "20241231")
    """

    # 8家目标公司 - Tushare使用6位代码.SH/.SZ后缀格式
    COMPANIES = [
        {"stock_code": "600054.SH", "company_name": "黄山旅游", "type": "景点旅游", "ts_code": "600054.SH"},
        {"stock_code": "000888.SZ", "company_name": "峨眉山A", "type": "景点旅游", "ts_code": "000888.SZ"},
        {"stock_code": "002059.SZ", "company_name": "云南旅游", "type": "景点旅游", "ts_code": "002059.SZ"},
        {"stock_code": "600138.SH", "company_name": "中青旅", "type": "旅行社", "ts_code": "600138.SH"},
        {"stock_code": "601888.SH", "company_name": "中国中免", "type": "旅行社", "ts_code": "601888.SH"},
        {"stock_code": "300144.SZ", "company_name": "宋城演艺", "type": "文化娱乐", "ts_code": "300144.SZ"},
        {"stock_code": "000069.SZ", "company_name": "华侨城A", "type": "文化娱乐", "ts_code": "000069.SZ"},
        {"stock_code": "600754.SH", "company_name": "锦江酒店", "type": "酒店餐饮", "ts_code": "600754.SH"},
    ]

    def __init__(self, token: Optional[str] = None):
        """
        初始化Tushare适配器

        Args:
            token: Tushare API token，如果不提供则从环境变量TUSHARE_TOKEN读取
        """
        self.name = "Tushare"
        self.token = token or os.getenv("TUSHARE_TOKEN")
        self.ts = None

        if self.token:
            try:
                import tushare as ts
                self.ts = ts.pro_api(self.token)
            except ImportError:
                print("[WARN] tushare未安装，请运行: pip install tushare")
            except Exception as e:
                print(f"[WARN] Tushare初始化失败: {e}")
        else:
            print("[WARN] 未提供Tushare token，请设置环境变量TUSHARE_TOKEN或传入token参数")

    def _check_init(self) -> bool:
        """检查Tushare是否正确初始化"""
        if not self.ts:
            print("[ERROR] Tushare未初始化，请提供有效的token")
            return False
        return True

    def get_stock_list(self) -> List[Dict[str, Any]]:
        """
        获取文旅公司股票列表

        返回预定义的8家文旅上市公司列表。

        Returns:
            List[Dict[str, Any]]: 公司列表
        """
        return self.COMPANIES

    def get_financial_data(
        self,
        stock_code: str,
        start_date: str,
        end_date: str
    ) -> List[Dict[str, Any]]:
        """
        获取财务数据

        使用Tushare的income接口获取利润表数据。

        Args:
            stock_code: 股票代码（Tushare格式如 "600054.SH"）
            start_date: 开始日期（格式：YYYYMMDD）
            end_date: 结束日期（格式：YYYYMMDD）

        Returns:
            List[Dict[str, Any]]: 财务数据列表
        """
        if not self._check_init():
            return []

        ts_code = self._convert_to_ts_code(stock_code)

        try:
            df = self.ts.income(
                ts_code=ts_code,
                start_date=start_date,
                end_date=end_date
            )
            return df.to_dict('records') if df is not None else []
        except Exception as e:
            print(f"[WARN] 获取财务数据失败: {e}")
            return []

    def get_quarterly_data(
        self,
        stock_code: str,
        year: int,
        quarter: int
    ) -> List[Dict[str, Any]]:
        """
        获取季度财务数据

        Args:
            stock_code: 股票代码
            year: 年份
            quarter: 季度

        Returns:
            List[Dict[str, Any]]: 季度财务数据列表
        """
        if not self._check_init():
            return []

        ts_code = self._convert_to_ts_code(stock_code)

        try:
            # Tushare使用period字段，格式为YYYYQ1/Q2/Q3/Q4
            period = f"{year}Q{quarter}"
            df = self.ts.income(ts_code=ts_code, period=period)
            return df.to_dict('records') if df is not None else []
        except Exception as e:
            print(f"[WARN] 获取季度数据失败: {e}")
            return []

    def get_financial_indicator(self, stock_code: str) -> List[Dict[str, Any]]:
        """
        获取财务指标

        使用Tushare的fina_indicator接口获取财务分析指标。

        Args:
            stock_code: 股票代码

        Returns:
            List[Dict[str, Any]]: 财务指标列表
        """
        if not self._check_init():
            return []

        ts_code = self._convert_to_ts_code(stock_code)

        try:
            df = self.ts.fina_indicator(ts_code=ts_code)
            return df.to_dict('records') if df is not None else []
        except Exception as e:
            print(f"[WARN] 获取财务指标失败: {e}")
            return []

    # ========== 扩展数据获取方法 ==========

    def get_stock_prices(
        self,
        stock_code: str,
        start_date: str = "20200101",
        end_date: str = "20251231"
    ) -> List[Dict[str, Any]]:
        """
        获取股票历史行情数据

        Args:
            stock_code: 股票代码
            start_date: 开始日期（格式：YYYYMMDD）
            end_date: 结束日期（格式：YYYYMMDD）

        Returns:
            List[Dict[str, Any]]: 行情数据列表
        """
        if not self._check_init():
            return []

        ts_code = self._convert_to_ts_code(stock_code)

        try:
            df = self.ts.daily(
                ts_code=ts_code,
                start_date=start_date,
                end_date=end_date
            )
            return df.to_dict('records') if df is not None else []
        except Exception as e:
            print(f"[WARN] 获取行情数据失败: {e}")
            return []

    def get_balance_sheet(self, stock_code: str) -> List[Dict[str, Any]]:
        """
        获取资产负债表数据

        Args:
            stock_code: 股票代码

        Returns:
            List[Dict[str, Any]]: 资产负债表数据
        """
        if not self._check_init():
            return []

        ts_code = self._convert_to_ts_code(stock_code)

        try:
            df = self.ts.balancesheet(ts_code=ts_code)
            return df.to_dict('records') if df is not None else []
        except Exception as e:
            print(f"[WARN] 获取资产负债表失败: {e}")
            return []

    def get_cash_flow_statement(self, stock_code: str) -> List[Dict[str, Any]]:
        """
        获取现金流量表数据

        Args:
            stock_code: 股票代码

        Returns:
            List[Dict[str, Any]]: 现金流量表数据
        """
        if not self._check_init():
            return []

        ts_code = self._convert_to_ts_code(stock_code)

        try:
            df = self.ts.cashflow(ts_code=ts_code)
            return df.to_dict('records') if df is not None else []
        except Exception as e:
            print(f"[WARN] 获取现金流量表失败: {e}")
            return []

    def get_dividends(self, stock_code: str) -> List[Dict[str, Any]]:
        """
        获取分红送股数据

        Args:
            stock_code: 股票代码

        Returns:
            List[Dict[str, Any]]: 分红送股数据
        """
        if not self._check_init():
            return []

        ts_code = self._convert_to_ts_code(stock_code)

        try:
            df = self.ts.dividend(ts_code=ts_code)
            return df.to_dict('records') if df is not None else []
        except Exception as e:
            print(f"[WARN] 获取分红数据失败: {e}")
            return []

    def get_company_info(self, stock_code: str) -> Dict[str, Any]:
        """
        获取公司基本信息

        Args:
            stock_code: 股票代码

        Returns:
            Dict[str, Any]: 公司基本信息
        """
        if not self._check_init():
            return {}

        ts_code = self._convert_to_ts_code(stock_code)

        try:
            df = self.ts.stock_company(ts_code=ts_code)
            return df.to_dict('records')[0] if df is not None and not df.empty else {}
        except Exception as e:
            print(f"[WARN] 获取公司信息失败: {e}")
            return {}

    def _convert_to_ts_code(self, stock_code: str) -> str:
        """
        将股票代码转换为Tushare格式

        Tushare格式：6位代码.SH/.SZ后缀

        Args:
            stock_code: 股票代码（支持sh600054或600054.SH格式）

        Returns:
            str: Tushare格式的股票代码

        Example:
            >>> adapter = TushareAdapter()
            >>> adapter._convert_to_ts_code("sh600054")
            '600054.SH'
            >>> adapter._convert_to_ts_code("600054.SH")
            '600054.SH'
        """
        # 如果已经是Tushare格式
        if '.' in stock_code:
            return stock_code

        # 如果是sh/sz前缀格式
        if stock_code.startswith('sh'):
            return stock_code[2:] + '.SH'
        elif stock_code.startswith('sz'):
            return stock_code[2:] + '.SZ'

        # 如果是纯数字，根据前缀判断
        # 6开头是沪市，000/002/300开头是深市
        if stock_code.startswith('6'):
            return stock_code + '.SH'
        else:
            return stock_code + '.SZ'
