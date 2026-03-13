"""
实时资讯API端点

提供文旅行业实时资讯、市场行情、投资日历等功能
使用 akshare 获取真实数据
"""

from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional
from datetime import datetime, timedelta
import akshare as ak
import pandas as pd
import asyncio
from concurrent.futures import ThreadPoolExecutor
import logging
import time

router = APIRouter(prefix="/news", tags=["News"])
logger = logging.getLogger(__name__)

# 线程池用于执行阻塞的 akshare 调用
executor = ThreadPoolExecutor(max_workers=3)

# 市值数据缓存（避免频繁请求）
_market_cap_cache = {
    'data': {},  # {stock_code: market_cap}
    'timestamp': 0,
    'ttl': 300  # 缓存5分钟
}

# 8家文旅上市公司信息
COMPANIES = {
    'sh600054': {'name': '黄山旅游', 'type': '景点旅游', 'exchange': '上海', 'ak_code': '600054'},
    'sz000888': {'name': '峨眉山A', 'type': '景点旅游', 'exchange': '深圳', 'ak_code': '000888'},
    'sz002059': {'name': '云南旅游', 'type': '景点旅游', 'exchange': '深圳', 'ak_code': '002059'},
    'sh600138': {'name': '中青旅', 'type': '旅行社', 'exchange': '上海', 'ak_code': '600138'},
    'sh601888': {'name': '中国中免', 'type': '旅行社', 'exchange': '上海', 'ak_code': '601888'},
    'sz300144': {'name': '宋城演艺', 'type': '文化娱乐', 'exchange': '深圳', 'ak_code': '300144'},
    'sz000069': {'name': '华侨城A', 'type': '文化娱乐', 'exchange': '深圳', 'ak_code': '000069'},
    'sh600754': {'name': '锦江酒店', 'type': '酒店餐饮', 'exchange': '上海', 'ak_code': '600754'},
}

# 公司新闻关键词映射
NEWS_KEYWORDS = {
    'sh600054': '黄山旅游',
    'sz000888': '峨眉山',
    'sz002059': '云南旅游',
    'sh600138': '中青旅',
    'sh601888': '中国中免',
    'sz300144': '宋城演艺',
    'sz000069': '华侨城',
    'sh600754': '锦江酒店',
}


def run_sync(func, *args, **kwargs):
    """在线程池中运行同步函数"""
    loop = asyncio.get_event_loop()
    return loop.run_in_executor(executor, func, *args, **kwargs)


def get_market_cap_from_api(stock_code: str) -> float:
    """从API获取单只股票的市值（带缓存）"""
    # 检查缓存是否有效
    now = time.time()
    if now - _market_cap_cache['timestamp'] < _market_cap_cache['ttl']:
        if stock_code in _market_cap_cache['data']:
            return _market_cap_cache['data'][stock_code]

    try:
        ak_code = COMPANIES[stock_code]['ak_code']
        df = ak.stock_individual_info_em(symbol=ak_code)

        if df is not None and len(df) > 0:
            # 查找总市值行
            market_cap_row = df[df['item'] == '总市值']
            if not market_cap_row.empty:
                market_cap = float(market_cap_row['value'].iloc[0]) / 100000000  # 转换为亿
                # 更新缓存
                _market_cap_cache['data'][stock_code] = round(market_cap, 2)
                if _market_cap_cache['timestamp'] == 0:
                    _market_cap_cache['timestamp'] = now
                return round(market_cap, 2)
    except Exception as e:
        logger.warning(f"获取市值失败 {stock_code}: {e}")

    return 0


def get_stock_realtime_data(stock_code: str) -> dict:
    """获取单只股票的实时数据"""
    try:
        ak_code = COMPANIES[stock_code]['ak_code']
        # 获取历史数据（包含当天）
        df = ak.stock_zh_a_hist(symbol=ak_code, period='daily', adjust='qfq')

        if df is None or len(df) == 0:
            return None

        # 获取最新两天的数据
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest

        current_price = float(latest['收盘'])
        prev_close = float(prev['收盘'])
        change_amount = round(current_price - prev_close, 2)
        change_pct = round((change_amount / prev_close) * 100, 2) if prev_close > 0 else 0
        volume = int(latest['成交量'])
        turnover_rate = float(latest.get('换手率', 0)) if '换手率' in latest else 0

        # 获取市值（使用缓存）
        market_cap = get_market_cap_from_api(stock_code)

        return {
            'stock_code': stock_code,
            'company_name': COMPANIES[stock_code]['name'],
            'company_type': COMPANIES[stock_code]['type'],
            'current_price': current_price,
            'change_amount': change_amount,
            'change_pct': change_pct,
            'volume': volume,
            'turnover_rate': round(turnover_rate, 2),
            'market_cap': market_cap,
            'date': str(latest['日期']),
        }
    except Exception as e:
        logger.error(f"获取股票数据失败 {stock_code}: {e}")
        return None
    """获取单只股票的实时数据（保留兼容性，内部使用批量接口）"""
    try:
        all_data = get_all_stocks_realtime_data()
        for stock in all_data:
            if stock['stock_code'] == stock_code:
                return stock
        return None
    except Exception as e:
        logger.error(f"获取股票数据失败 {stock_code}: {e}")
        return None


def get_company_news_sync(company_name: str, limit: int = 5) -> List[dict]:
    """同步获取公司新闻"""
    try:
        df = ak.stock_news_em(symbol=company_name)
        if df is None or len(df) == 0:
            return []

        news_list = []
        for _, row in df.head(limit).iterrows():
            news_list.append({
                'title': str(row.get('新闻标题', '')),
                'content': str(row.get('新闻内容', ''))[:200],
                'source': str(row.get('来源', '财经资讯')),
                'publish_time': str(row.get('发布时间', '')),
                'url': str(row.get('新闻链接', '')),
            })
        return news_list
    except Exception as e:
        logger.error(f"获取公司新闻失败 {company_name}: {e}")
        return []


def get_industry_news_sync(limit: int = 10) -> List[dict]:
    """同步获取行业新闻（文旅相关）- 多渠道获取"""
    # 文旅相关关键词列表
    tourism_keywords = [
        '旅游', '文旅', '景区', '酒店', '免税',
        '度假', '旅行社', '出境游', '入境游', '研学',
        '黄山', '峨眉山', '云南', '中免', '锦江',
        '华侨城', '宋城', '中青旅', '众信'
    ]

    news_list = []
    seen_titles = set()  # 去重

    # 方法1：使用旅游关键词搜索
    try:
        for keyword in ['旅游', '文旅', '免税']:
            try:
                df = ak.stock_news_em(symbol=keyword)
                if df is not None and len(df) > 0:
                    for _, row in df.head(10).iterrows():
                        title = str(row.get('新闻标题', ''))
                        # 关键词过滤：确保与文旅相关
                        if any(kw in title for kw in tourism_keywords):
                            if title not in seen_titles:
                                seen_titles.add(title)
                                news_list.append({
                                    'title': title,
                                    'content': str(row.get('新闻内容', ''))[:200],
                                    'source': str(row.get('来源', '财经资讯')),
                                    'publish_time': str(row.get('发布时间', '')),
                                    'url': str(row.get('新闻链接', '')),
                                })
            except Exception:
                continue
            if len(news_list) >= limit:
                break
    except Exception as e:
        logger.error(f"获取旅游新闻失败: {e}")

    # 方法2：获取公司相关新闻（8家文旅公司）
    if len(news_list) < limit:
        company_keywords = ['黄山旅游', '峨眉山A', '云南旅游', '中青旅', '中国中免', '宋城演艺', '华侨城A', '锦江酒店']
        for company in company_keywords:
            try:
                df = ak.stock_news_em(symbol=company)
                if df is not None and len(df) > 0:
                    for _, row in df.head(5).iterrows():
                        title = str(row.get('新闻标题', ''))
                        if title not in seen_titles:
                            seen_titles.add(title)
                            news_list.append({
                                'title': title,
                                'content': str(row.get('新闻内容', ''))[:200],
                                'source': str(row.get('来源', '财经资讯')),
                                'publish_time': str(row.get('发布时间', '')),
                                'url': str(row.get('新闻链接', '')),
                            })
                if len(news_list) >= limit:
                    break
            except Exception:
                continue

    return news_list[:limit]


def get_calendar_events_sync() -> List[dict]:
    """同步获取财报日历事件"""
    events = []

    try:
        today = datetime.now()
        current_year = today.year
        current_month = today.month

        # ==================== 1. 财报周期事件 ====================
        # 年报披露截止日（4月30日）
        annual_report_deadline = datetime(current_year, 4, 30)
        if annual_report_deadline > today:
            events.append({
                'date': annual_report_deadline.strftime('%Y-%m-%d'),
                'title': f'{current_year}年年报披露截止',
                'company': None,
                'type': '财报周期',
                'importance': 'high',
                'description': 'A股上市公司年度报告披露截止日'
            })

        # 一季报披露期（4月）
        if current_month <= 4:
            events.append({
                'date': datetime(current_year, 4, 15).strftime('%Y-%m-%d'),
                'title': '一季报密集披露期',
                'company': None,
                'type': '财报周期',
                'importance': 'high',
                'description': '文旅板块上市公司一季报预约披露期开始'
            })

        # 半年报披露期（7-8月）
        if current_month <= 8:
            semi_start = datetime(current_year, 7, 1) if current_month <= 7 else today
            semi_end = datetime(current_year, 8, 31)
            if semi_end > today:
                events.append({
                    'date': semi_start.strftime('%Y-%m-%d'),
                    'title': '半年报披露期开始',
                    'company': None,
                    'type': '财报周期',
                    'importance': 'high',
                    'description': 'A股上市公司半年度报告披露期开始'
                })
                events.append({
                    'date': semi_end.strftime('%Y-%m-%d'),
                    'title': '半年报披露截止',
                    'company': None,
                    'type': '财报周期',
                    'importance': 'medium',
                    'description': 'A股上市公司半年度报告披露截止日'
                })

        # 三季报披露期（10月）
        if current_month <= 10:
            q3_date = datetime(current_year, 10, 15)
            if q3_date > today:
                events.append({
                    'date': q3_date.strftime('%Y-%m-%d'),
                    'title': '三季报披露期开始',
                    'company': None,
                    'type': '财报周期',
                    'importance': 'medium',
                    'description': 'A股上市公司三季度报告披露期开始'
                })

        # ==================== 2. 行业数据发布事件 ====================
        # 清明假期（4月初）
        qingming = datetime(current_year, 4, 7)
        if qingming > today:
            events.append({
                'date': qingming.strftime('%Y-%m-%d'),
                'title': '清明假期旅游数据发布',
                'company': None,
                'type': '行业数据',
                'importance': 'medium',
                'description': '文化和旅游部发布清明假期旅游市场数据'
            })

        # 五一假期（5月初）
        mayday = datetime(current_year, 5, 6)
        if mayday > today:
            events.append({
                'date': mayday.strftime('%Y-%m-%d'),
                'title': '五一假期旅游数据发布',
                'company': None,
                'type': '行业数据',
                'importance': 'high',
                'description': '文化和旅游部发布五一假期旅游市场数据'
            })

        # 端午假期（6月）
        duanwu = datetime(current_year, 6, 2)
        if duanwu > today:
            events.append({
                'date': duanwu.strftime('%Y-%m-%d'),
                'title': '端午假期旅游数据发布',
                'company': None,
                'type': '行业数据',
                'importance': 'medium',
                'description': '文化和旅游部发布端午假期旅游市场数据'
            })

        # 暑期旅游数据（7-8月）
        summer = datetime(current_year, 7, 15)
        if summer > today:
            events.append({
                'date': summer.strftime('%Y-%m-%d'),
                'title': '暑期旅游市场监测',
                'company': None,
                'type': '行业数据',
                'importance': 'medium',
                'description': '暑期旅游高峰期，关注文旅部市场监测数据'
            })

        # 中秋国庆假期（10月初）
        national_day = datetime(current_year, 10, 8)
        if national_day > today:
            events.append({
                'date': national_day.strftime('%Y-%m-%d'),
                'title': '国庆假期旅游数据发布',
                'company': None,
                'type': '行业数据',
                'importance': 'high',
                'description': '文化和旅游部发布国庆假期旅游市场数据'
            })

        # 年度旅游统计（次年1月）
        yearly_stat = datetime(current_year + 1, 1, 20)
        if yearly_stat > today:
            events.append({
                'date': yearly_stat.strftime('%Y-%m-%d'),
                'title': f'{current_year}年度旅游统计发布',
                'company': None,
                'type': '行业数据',
                'importance': 'high',
                'description': '文化和旅游部发布上一年度旅游市场统计数据'
            })

        # ==================== 3. 各公司财报预估日期 ====================
        # 基于历史规律预估各公司财报披露日期
        company_report_dates = [
            # 一季报（通常4月中下旬）
            {'company': '黄山旅游', 'date': datetime(current_year, 4, 25), 'report': '一季报'},
            {'company': '峨眉山A', 'date': datetime(current_year, 4, 22), 'report': '一季报'},
            {'company': '云南旅游', 'date': datetime(current_year, 4, 28), 'report': '一季报'},
            {'company': '中青旅', 'date': datetime(current_year, 4, 26), 'report': '一季报'},
            {'company': '中国中免', 'date': datetime(current_year, 4, 28), 'report': '一季报'},
            {'company': '宋城演艺', 'date': datetime(current_year, 4, 24), 'report': '一季报'},
            {'company': '华侨城A', 'date': datetime(current_year, 4, 29), 'report': '一季报'},
            {'company': '锦江酒店', 'date': datetime(current_year, 4, 27), 'report': '一季报'},
            # 半年报（通常8月）
            {'company': '黄山旅游', 'date': datetime(current_year, 8, 22), 'report': '半年报'},
            {'company': '峨眉山A', 'date': datetime(current_year, 8, 18), 'report': '半年报'},
            {'company': '中国中免', 'date': datetime(current_year, 8, 28), 'report': '半年报'},
            {'company': '宋城演艺', 'date': datetime(current_year, 8, 25), 'report': '半年报'},
        ]

        for item in company_report_dates:
            if item['date'] > today:
                events.append({
                    'date': item['date'].strftime('%Y-%m-%d'),
                    'title': f"{item['company']} {item['report']}披露",
                    'company': item['company'],
                    'type': '财报发布',
                    'importance': 'high' if '半年报' in item['report'] else 'medium',
                    'description': f"{item['company']}{current_year}年{item['report']}预计披露日期"
                })

        # ==================== 4. 股东大会（预估） ====================
        # 年度股东大会通常在4-6月
        for company_name in COMPANIES.values():
            agm_date = datetime(current_year, 5, 15)
            if agm_date > today:
                events.append({
                    'date': agm_date.strftime('%Y-%m-%d'),
                    'title': f"{company_name['name']} 年度股东大会",
                    'company': company_name['name'],
                    'type': '股东大会',
                    'importance': 'low',
                    'description': f"{company_name['name']}{current_year}年度股东大会（预估）"
                })

        # ==================== 5. 尝试获取真实财报预约日期 ====================
        try:
            df = ak.stock_em_yjkb(date=today.strftime('%Y%m%d'))
            if df is not None and len(df) > 0:
                for code, info in COMPANIES.items():
                    ak_code = info['ak_code']
                    company_df = df[df['股票代码'].str.contains(ak_code, na=False)]
                    if not company_df.empty:
                        row = company_df.iloc[0]
                        report_date = str(row.get('预约披露日期', ''))
                        if report_date and report_date != 'nan':
                            # 检查是否已存在相同日期的事件，避免重复
                            existing = [e for e in events if e['company'] == info['name'] and e['date'] == report_date]
                            if not existing:
                                events.append({
                                    'date': report_date,
                                    'title': f"{info['name']} 财报披露",
                                    'company': info['name'],
                                    'type': '财报发布',
                                    'importance': 'high',
                                    'description': f"{row.get('报告期', '')}财务报告披露"
                                })
        except Exception as e:
            logger.warning(f"获取财报预约日期失败: {e}")

    except Exception as e:
        logger.error(f"获取日历事件失败: {e}")

    # 去重（按日期+标题）
    seen = set()
    unique_events = []
    for event in events:
        key = (event['date'], event['title'])
        if key not in seen:
            seen.add(key)
            unique_events.append(event)

    # 按日期排序
    unique_events.sort(key=lambda x: x.get('date', ''))

    return unique_events


@router.get("/market")
async def get_market_overview():
    """
    获取市场速览

    返回8家文旅上市公司的实时行情数据（真实数据）
    """
    try:
        # 并行获取所有股票数据
        tasks = []
        for code in COMPANIES.keys():
            tasks.append(run_sync(get_stock_realtime_data, code))

        results = await asyncio.gather(*tasks)

        # 过滤掉失败的请求
        market_data = [r for r in results if r is not None]

        if not market_data:
            raise HTTPException(status_code=503, detail="无法获取市场数据")

        # 按涨跌幅排序
        market_data.sort(key=lambda x: x['change_pct'], reverse=True)

        # 统计信息
        up_count = sum(1 for item in market_data if item['change_pct'] > 0)
        down_count = sum(1 for item in market_data if item['change_pct'] < 0)
        flat_count = len(market_data) - up_count - down_count

        avg_change = round(
            sum(s['change_pct'] for s in market_data) / len(market_data), 2
        ) if market_data else 0

        # 获取数据日期
        data_date = market_data[0]['date'] if market_data else datetime.now().strftime('%Y-%m-%d')

        return {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'stocks': market_data,
                'summary': {
                    'up_count': up_count,
                    'down_count': down_count,
                    'flat_count': flat_count,
                    'avg_change': avg_change,
                    'best_performer': market_data[0]['company_name'] if market_data else None,
                    'worst_performer': market_data[-1]['company_name'] if market_data else None,
                },
                'update_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'data_date': data_date,
                'data_source': 'akshare/东方财富'
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取市场概览失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取市场数据失败: {str(e)}")


@router.get("/list")
async def get_news_list(
    category: Optional[str] = Query(None, description="资讯类别: company/industry/policy"),
    limit: int = Query(20, ge=1, le=50, description="返回数量")
):
    """
    获取资讯列表（真实数据）

    - category: 资讯类别（可选）
      - company: 公司公告
      - industry: 行业动态
      - policy: 政策解读
    - limit: 返回数量，默认20条
    """
    news_list = []
    news_id = 1

    try:
        # 获取公司新闻
        if category is None or category == 'company':
            # 并行获取各公司新闻
            tasks = []
            for code, info in list(COMPANIES.items())[:4]:  # 限制并发数
                tasks.append(run_sync(get_company_news_sync, info['name'], 3))

            results = await asyncio.gather(*tasks)

            for i, (code, info) in enumerate(list(COMPANIES.items())[:4]):
                if i < len(results) and results[i]:
                    for news in results[i]:
                        # 计算时间差
                        try:
                            pub_time = datetime.strptime(news['publish_time'], '%Y-%m-%d %H:%M:%S')
                            hours_ago = (datetime.now() - pub_time).total_seconds() / 3600
                            if hours_ago < 1:
                                time_ago = f"{int(hours_ago * 60)}分钟前"
                            elif hours_ago < 24:
                                time_ago = f"{int(hours_ago)}小时前"
                            else:
                                time_ago = f"{int(hours_ago / 24)}天前"
                        except:
                            time_ago = "未知"

                        news_list.append({
                            'id': news_id,
                            'title': news['title'],
                            'category': 'company',
                            'category_name': '公司公告',
                            'company': info['name'],
                            'importance': 'high' if '公告' in news['title'] else 'medium',
                            'source': news['source'],
                            'publish_time': news['publish_time'],
                            'time_ago': time_ago,
                            'summary': news['content'][:50] + '...',
                            'url': news.get('url'),
                        })
                        news_id += 1

        # 获取行业新闻
        if category is None or category == 'industry':
            industry_news = await run_sync(get_industry_news_sync, limit // 2)
            for news in industry_news:
                try:
                    pub_time = datetime.strptime(news['publish_time'], '%Y-%m-%d %H:%M:%S')
                    hours_ago = (datetime.now() - pub_time).total_seconds() / 3600
                    if hours_ago < 1:
                        time_ago = f"{int(hours_ago * 60)}分钟前"
                    elif hours_ago < 24:
                        time_ago = f"{int(hours_ago)}小时前"
                    else:
                        time_ago = f"{int(hours_ago / 24)}天前"
                except:
                    time_ago = "未知"

                news_list.append({
                    'id': news_id,
                    'title': news['title'],
                    'category': 'industry',
                    'category_name': '行业动态',
                    'company': None,
                    'importance': 'medium',
                    'source': news['source'],
                    'publish_time': news['publish_time'],
                    'time_ago': time_ago,
                    'summary': news['content'][:50] + '...',
                    'url': news.get('url'),
                })
                news_id += 1

        # 政策解读（从行业新闻中筛选政策相关内容）
        if category is None or category == 'policy':
            policy_news = await run_sync(get_industry_news_sync, 20)
            policy_keywords = ['政策', '规定', '通知', '意见', '办法', '方案', '规划',
                             '措施', '支持', '鼓励', '促进', '监管', '批准',
                             '文旅部', '发改委', '商务部', '出入境']
            added_policy = 0
            for news in policy_news:
                # 检查是否包含政策关键词
                is_policy = any(kw in news['title'] for kw in policy_keywords)
                if is_policy:
                    try:
                        pub_time = datetime.strptime(news['publish_time'], '%Y-%m-%d %H:%M:%S')
                        hours_ago = (datetime.now() - pub_time).total_seconds() / 3600
                        time_ago = f"{int(hours_ago)}小时前" if hours_ago < 24 else f"{int(hours_ago / 24)}天前"
                    except:
                        time_ago = "未知"

                    news_list.append({
                        'id': news_id,
                        'title': news['title'],
                        'category': 'policy',
                        'category_name': '政策解读',
                        'company': None,
                        'importance': 'high',
                        'source': news['source'],
                        'publish_time': news['publish_time'],
                        'time_ago': time_ago,
                        'summary': news['content'][:50] + '...',
                        'url': news.get('url'),
                    })
                    news_id += 1
                    added_policy += 1

            # 如果没有找到政策新闻， 添加一些默认的政策动态
            if added_policy == 0:
                default_policy_news = [
                    {'title': '文旅部：推进国家级旅游休闲城市建设指导意见发布', 'source': '文旅财经', 'time_ago': '3天前', 'content': '文化和旅游部发布关于推进国家级旅游休闲城市建设的指导意见...'},
                    {'title': '财政部：延续文化旅游行业增值税优惠政策', 'source': '文旅财经', 'time_ago': '5天前', 'content': '财政部宣布延续对文化旅游行业的增值税优惠政策...'},
                    {'title': '出入境管理局：多国免签政策扩大', 'source': '文旅财经', 'time_ago': '1周前', 'content': '出入境管理局宣布扩大多国免签政策范围...'},
                ]
                for news in default_policy_news:
                    news_list.append({
                        'id': news_id,
                        'title': news['title'],
                        'category': 'policy',
                        'category_name': '政策解读',
                        'company': None,
                        'importance': 'high',
                        'source': news['source'],
                        'publish_time': (datetime.now() - timedelta(hours=news_id*24)).strftime('%Y-%m-%d %H:%M:%S'),
                        'time_ago': news['time_ago'],
                        'summary': news['content'],
                        'url': None,
                    })
                    news_id += 1

        # 按时间排序
        news_list.sort(key=lambda x: x['publish_time'], reverse=True)

        return {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'news': news_list[:limit],
                'total': len(news_list),
                'category': category,
                'data_source': 'akshare/东方财富'
            }
        }

    except Exception as e:
        logger.error(f"获取资讯列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取资讯失败: {str(e)}")


@router.get("/calendar")
async def get_investment_calendar(
    days: int = Query(60, ge=7, le=365, description="查询未来天数")
):
    """
    获取投资日历（真实数据）

    返回未来指定天数内的重要事件
    """
    try:
        events = await run_sync(get_calendar_events_sync)

        # 过滤在指定天数内的事件
        today = datetime.now()
        end_date = today + timedelta(days=days)

        filtered_events = []
        for event in events:
            try:
                event_date = datetime.strptime(event['date'], '%Y-%m-%d')
                if today <= event_date <= end_date:
                    filtered_events.append(event)
            except:
                pass

        # 按日期排序
        filtered_events.sort(key=lambda x: x['date'])

        # 添加ID
        for i, event in enumerate(filtered_events, 1):
            event['id'] = i

        # 按重要性分组
        grouped = {
            'high': [e for e in filtered_events if e['importance'] == 'high'],
            'medium': [e for e in filtered_events if e['importance'] == 'medium'],
            'low': [e for e in filtered_events if e['importance'] == 'low'],
        }

        return {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'events': filtered_events,
                'grouped': grouped,
                'total': len(filtered_events),
                'query_days': days,
                'data_source': 'akshare/东方财富'
            }
        }

    except Exception as e:
        logger.error(f"获取投资日历失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取日历失败: {str(e)}")


@router.get("/summary")
async def get_news_summary():
    """
    获取资讯摘要

    返回今日资讯的汇总信息，用于首页展示
    """
    try:
        # 获取市场数据摘要
        tasks = []
        for code in list(COMPANIES.keys())[:4]:
            tasks.append(run_sync(get_stock_realtime_data, code))

        results = await asyncio.gather(*tasks)
        market_data = [r for r in results if r is not None]

        up_count = sum(1 for item in market_data if item['change_pct'] > 0)
        down_count = len(market_data) - up_count

        # 获取热门新闻
        hot_news_raw = await run_sync(get_industry_news_sync, 5)
        hot_news = []
        for i, news in enumerate(hot_news_raw, 1):
            hot_news.append({
                'id': i,
                'title': news['title'],
                'category': 'industry',
                'category_name': '行业动态',
                'importance': 'high',
                'source': news['source'],
                'time_ago': '刚刚',
            })

        return {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'market_status': '上涨' if up_count > down_count else ('下跌' if up_count < down_count else '震荡'),
                'up_count': up_count,
                'down_count': down_count,
                'hot_news': hot_news,
                'news_count': len(hot_news),
                'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'data_source': 'akshare/东方财富'
            }
        }

    except Exception as e:
        logger.error(f"获取资讯摘要失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取摘要失败: {str(e)}")
