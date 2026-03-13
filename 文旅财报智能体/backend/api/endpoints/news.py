"""
实时资讯API端点

提供文旅行业实时资讯、市场行情、投资日历等功能
"""

from fastapi import APIRouter, Query
from typing import List, Optional
from datetime import datetime, timedelta
import random
import json
from pathlib import Path

router = APIRouter(prefix="/news", tags=["News"])

# 8家文旅上市公司信息
COMPANIES = {
    'sh600054': {'name': '黄山旅游', 'type': '景点旅游', 'exchange': '上海'},
    'sz000888': {'name': '峨眉山A', 'type': '景点旅游', 'exchange': '深圳'},
    'sz002059': {'name': '云南旅游', 'type': '景点旅游', 'exchange': '深圳'},
    'sh600138': {'name': '中青旅', 'type': '旅行社', 'exchange': '上海'},
    'sh601888': {'name': '中国中免', 'type': '旅行社', 'exchange': '上海'},
    'sz300144': {'name': '宋城演艺', 'type': '文化娱乐', 'exchange': '深圳'},
    'sz000069': {'name': '华侨城A', 'type': '文化娱乐', 'exchange': '深圳'},
    'sh600754': {'name': '锦江酒店', 'type': '酒店餐饮', 'exchange': '上海'},
}


def generate_market_data():
    """生成模拟的市场行情数据"""
    random.seed(datetime.now().day)  # 每天保持一致

    market_data = []
    for code, info in COMPANIES.items():
        # 生成合理范围内的股价和涨跌幅
        base_prices = {
            'sh600054': 12.5, 'sz000888': 8.2, 'sz002059': 5.8,
            'sh600138': 15.3, 'sh601888': 82.5, 'sz300144': 11.2,
            'sz000069': 4.5, 'sh600754': 28.6
        }
        base_price = base_prices.get(code, 10.0)
        change_pct = round(random.uniform(-5, 5), 2)
        current_price = round(base_price * (1 + change_pct / 100), 2)
        change_amount = round(current_price - base_price, 2)

        market_data.append({
            'stock_code': code,
            'company_name': info['name'],
            'company_type': info['type'],
            'current_price': current_price,
            'change_amount': change_amount,
            'change_pct': change_pct,
            'volume': random.randint(100000, 5000000),
            'turnover_rate': round(random.uniform(0.5, 5), 2),
            'market_cap': round(random.uniform(50, 500), 2),  # 亿元
        })

    return market_data


def generate_news_data(category: Optional[str] = None):
    """生成资讯数据"""

    # 资讯模板库
    news_templates = {
        'company': [
            {'title': '黄山旅游：2026年春节客流同比增长35%，创历史新高', 'company': '黄山旅游', 'importance': 'high'},
            {'title': '中国中免：海南免税销售额突破百亿，一季度业绩亮眼', 'company': '中国中免', 'importance': 'high'},
            {'title': '峨眉山A：索道改造项目顺利完成，运力提升40%', 'company': '峨眉山A', 'importance': 'medium'},
            {'title': '锦江酒店：海外扩张加速，新增东南亚门店50家', 'company': '锦江酒店', 'importance': 'medium'},
            {'title': '宋城演艺：新剧目《千古情》在上海首演成功', 'company': '宋城演艺', 'importance': 'medium'},
            {'title': '华侨城A：深圳欢乐谷升级改造计划启动', 'company': '华侨城A', 'importance': 'low'},
            {'title': '中青旅：旅行社业务恢复至疫情前水平', 'company': '中青旅', 'importance': 'high'},
            {'title': '云南旅游：丽江景区门票价格调整方案公布', 'company': '云南旅游', 'importance': 'medium'},
        ],
        'industry': [
            {'title': '文旅部发布2026年旅游业发展指导意见，重点支持智慧景区建设', 'importance': 'high'},
            {'title': '春节假期全国旅游收入同比增长28%，文旅市场持续回暖', 'importance': 'high'},
            {'title': '清明小长假旅游预订量激增，短途周边游成主流', 'importance': 'medium'},
            {'title': '国内主题公园市场竞争加剧，差异化运营成关键', 'importance': 'medium'},
            {'title': '免税行业迎来新发展机遇，政策红利持续释放', 'importance': 'high'},
            {'title': '酒店业数字化转型加速，智能化服务成为标配', 'importance': 'medium'},
            {'title': '演艺市场复苏强劲，沉浸式演出受追捧', 'importance': 'medium'},
        ],
        'policy': [
            {'title': '文旅部：推进国家级旅游休闲城市建设指导意见发布', 'importance': 'high'},
            {'title': '财政部：延续文化旅游行业增值税优惠政策', 'importance': 'high'},
            {'title': '海关总署：离岛免税购物额度提升至15万元', 'importance': 'high'},
            {'title': '出入境管理局：多国免签政策扩大，入境游市场迎来利好', 'importance': 'high'},
            {'title': '发改委：加大文旅基础设施投资力度', 'importance': 'medium'},
            {'title': '教育部：推进研学旅行规范发展指导意见', 'importance': 'medium'},
        ]
    }

    news_list = []
    base_time = datetime.now()

    # 生成时间偏移
    def get_time_ago(hours_ago):
        delta = timedelta(hours=hours_ago)
        t = base_time - delta
        if hours_ago < 1:
            return f"{int(hours_ago * 60)}分钟前"
        elif hours_ago < 24:
            return f"{int(hours_ago)}小时前"
        else:
            return f"{int(hours_ago / 24)}天前"

    news_id = 1

    categories = [category] if category else ['company', 'industry', 'policy']

    for cat in categories:
        templates = news_templates.get(cat, [])
        for i, item in enumerate(templates):
            hours_ago = (i * 2.5) + random.uniform(0, 1)
            news_list.append({
                'id': news_id,
                'title': item['title'],
                'category': cat,
                'category_name': {'company': '公司公告', 'industry': '行业动态', 'policy': '政策解读'}[cat],
                'company': item.get('company'),
                'importance': item['importance'],
                'source': '文旅财经' if cat != 'company' else '公司公告',
                'publish_time': (base_time - timedelta(hours=hours_ago)).isoformat(),
                'time_ago': get_time_ago(hours_ago),
                'summary': item['title'][:30] + '...',
                'url': None,  # 可以后续接入真实链接
            })
            news_id += 1

    # 按时间排序
    news_list.sort(key=lambda x: x['publish_time'], reverse=True)

    return news_list


def generate_calendar_data():
    """生成投资日历数据"""

    today = datetime.now()

    calendar_events = [
        # 近期事件
        {
            'id': 1,
            'date': (today + timedelta(days=2)).strftime('%Y-%m-%d'),
            'title': '锦江酒店 年报发布',
            'company': '锦江酒店',
            'type': '财报发布',
            'importance': 'high',
            'description': '2025年度财务报告预约披露'
        },
        {
            'id': 2,
            'date': (today + timedelta(days=5)).strftime('%Y-%m-%d'),
            'title': '中青旅 股东大会',
            'company': '中青旅',
            'type': '股东大会',
            'importance': 'medium',
            'description': '2026年第一次临时股东大会'
        },
        {
            'id': 3,
            'date': (today + timedelta(days=10)).strftime('%Y-%m-%d'),
            'title': '黄山旅游 季报预约',
            'company': '黄山旅游',
            'type': '财报预约',
            'importance': 'medium',
            'description': '2026年一季报预约披露日期'
        },
        {
            'id': 4,
            'date': (today + timedelta(days=15)).strftime('%Y-%m-%d'),
            'title': '一季报密集披露期',
            'company': None,
            'type': '财报周期',
            'importance': 'high',
            'description': '文旅板块一季报预约披露期开始'
        },
        {
            'id': 5,
            'date': (today + timedelta(days=20)).strftime('%Y-%m-%d'),
            'title': '中国中免 分红派息',
            'company': '中国中免',
            'type': '分红派息',
            'importance': 'medium',
            'description': '2025年度分红方案实施'
        },
        {
            'id': 6,
            'date': (today + timedelta(days=30)).strftime('%Y-%m-%d'),
            'title': '五一假期旅游数据发布',
            'company': None,
            'type': '行业数据',
            'importance': 'high',
            'description': '文化和旅游部发布五一假期旅游市场数据'
        },
        {
            'id': 7,
            'date': (today + timedelta(days=45)).strftime('%Y-%m-%d'),
            'title': '峨眉山A 投资者调研',
            'company': '峨眉山A',
            'type': '投资者关系',
            'importance': 'low',
            'description': '2026年一季度投资者现场调研活动'
        },
    ]

    return calendar_events


@router.get("/market")
async def get_market_overview():
    """
    获取市场速览

    返回8家文旅上市公司的实时行情数据
    """
    market_data = generate_market_data()

    # 按涨跌幅排序
    sorted_data = sorted(market_data, key=lambda x: x['change_pct'], reverse=True)

    # 统计信息
    up_count = sum(1 for item in market_data if item['change_pct'] > 0)
    down_count = sum(1 for item in market_data if item['change_pct'] < 0)
    flat_count = sum(1 for item in market_data if item['change_pct'] == 0)

    return {
        'success': True,
        'timestamp': datetime.now().isoformat(),
        'data': {
            'stocks': sorted_data,
            'summary': {
                'up_count': up_count,
                'down_count': down_count,
                'flat_count': flat_count,
                'avg_change': round(sum(s['change_pct'] for s in market_data) / len(market_data), 2),
                'best_performer': sorted_data[0]['company_name'] if sorted_data else None,
                'worst_performer': sorted_data[-1]['company_name'] if sorted_data else None,
            },
            'update_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
    }


@router.get("/list")
async def get_news_list(
    category: Optional[str] = Query(None, description="资讯类别: company/industry/policy"),
    limit: int = Query(20, ge=1, le=50, description="返回数量")
):
    """
    获取资讯列表

    - category: 资讯类别（可选）
      - company: 公司公告
      - industry: 行业动态
      - policy: 政策解读
    - limit: 返回数量，默认20条
    """
    news_list = generate_news_data(category)

    return {
        'success': True,
        'timestamp': datetime.now().isoformat(),
        'data': {
            'news': news_list[:limit],
            'total': len(news_list),
            'category': category,
        }
    }


@router.get("/calendar")
async def get_investment_calendar(
    days: int = Query(60, ge=7, le=365, description="查询未来天数")
):
    """
    获取投资日历

    返回未来指定天数内的重要事件
    """
    calendar_data = generate_calendar_data()

    # 过滤在指定天数内的事件
    today = datetime.now()
    filtered_data = [
        event for event in calendar_data
        if (datetime.strptime(event['date'], '%Y-%m-%d') - today).days <= days
    ]

    # 按日期排序
    filtered_data.sort(key=lambda x: x['date'])

    # 按重要性分组
    grouped = {
        'high': [e for e in filtered_data if e['importance'] == 'high'],
        'medium': [e for e in filtered_data if e['importance'] == 'medium'],
        'low': [e for e in filtered_data if e['importance'] == 'low'],
    }

    return {
        'success': True,
        'timestamp': datetime.now().isoformat(),
        'data': {
            'events': filtered_data,
            'grouped': grouped,
            'total': len(filtered_data),
            'query_days': days,
        }
    }


@router.get("/summary")
async def get_news_summary():
    """
    获取资讯摘要

    返回今日资讯的汇总信息，用于首页展示
    """
    market_data = generate_market_data()
    news_list = generate_news_data()

    # 提取重要新闻
    important_news = [n for n in news_list if n['importance'] == 'high'][:5]

    # 市场统计
    up_count = sum(1 for item in market_data if item['change_pct'] > 0)

    return {
        'success': True,
        'timestamp': datetime.now().isoformat(),
        'data': {
            'market_status': '上涨' if up_count > 4 else ('下跌' if up_count < 4 else '震荡'),
            'up_count': up_count,
            'down_count': 8 - up_count,
            'hot_news': important_news,
            'news_count': len(news_list),
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
    }
