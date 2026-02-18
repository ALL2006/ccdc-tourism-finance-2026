"""
数据爬取脚本 - 智能体赋能的企业运营分析与决策支持系统
从各个数据源爬取财务报告、研报和宏观数据
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import os
from datetime import datetime
import random

# 配置
BASE_DIR = r"E:\工作区\中国大学生计算机设计大赛\数据主题赛\数据"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# 数据源配置
DATA_SOURCES = {
    "shanghai_exchange": {
        "name": "上海交易所",
        "url": "https://www.sse.com.cn/disclosure/listedinfo/regular/",
        "type": "financial_report"
    },
    "shenzhen_exchange": {
        "name": "深圳交易所",
        "url": "https://www.szse.cn/disclosure/listed/fixed/index.html",
        "type": "financial_report"
    },
    "beijing_exchange": {
        "name": "北京交易所",
        "url": "https://www.bse.cn/disclosure/announcement.html",
        "type": "financial_report"
    },
    "eastmoney_industry": {
        "name": "东方财富-行业研报",
        "url": "https://data.eastmoney.com/report/industry.jshtml",
        "type": "research_report"
    },
    "eastmoney_stock": {
        "name": "东方财富-个股研报",
        "url": "https://data.eastmoney.com/report/stock.jshtml",
        "type": "research_report"
    },
    "stats_bureau": {
        "name": "国家统计局",
        "url": "https://www.stats.gov.cn/sj/",
        "type": "macro_data"
    }
}

def random_delay(min_sec=2, max_sec=5):
    """随机延迟，避免对服务器造成压力"""
    delay = random.uniform(min_sec, max_sec)
    print(f"等待 {delay:.2f} 秒...")
    time.sleep(delay)

def fetch_page(url, max_retries=3):
    """获取网页内容"""
    for attempt in range(max_retries):
        try:
            print(f"正在请求: {url}")
            response = requests.get(url, headers=HEADERS, timeout=30)
            response.encoding = response.apparent_encoding
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                return response
            else:
                print(f"请求失败，状态码: {response.status_code}")
        except Exception as e:
            print(f"请求出错 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                random_delay(3, 6)
    return None

def save_json(data, filename):
    """保存数据为JSON格式"""
    filepath = os.path.join(BASE_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"数据已保存: {filepath}")

def scrape_sse():
    """爬取上海交易所数据"""
    print("\n=== 开始爬取上海交易所数据 ===")
    source = DATA_SOURCES["shanghai_exchange"]
    response = fetch_page(source["url"])

    if response:
        soup = BeautifulSoup(response.text, 'html.parser')

        # 提取页面信息
        data = {
            "source": source["name"],
            "url": source["url"],
            "scrape_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "page_title": soup.title.string if soup.title else "",
            "data_links": []
        }

        # 查找定期报告相关的链接
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True)
            if text and len(text) > 0:
                data["data_links"].append({
                    "title": text[:100],  # 限制长度
                    "url": href if href.startswith('http') else f"https://www.sse.com.cn{href}"
                })

        # 限制保存的链接数量
        data["data_links"] = data["data_links"][:50]
        save_json(data, "shanghai_exchange.json")
        print(f"上海交易所: 提取了 {len(data['data_links'])} 个链接")
    else:
        print("上海交易所: 获取失败")

def scrape_szse():
    """爬取深圳交易所数据"""
    print("\n=== 开始爬取深圳交易所数据 ===")
    source = DATA_SOURCES["shenzhen_exchange"]
    response = fetch_page(source["url"])

    if response:
        soup = BeautifulSoup(response.text, 'html.parser')

        data = {
            "source": source["name"],
            "url": source["url"],
            "scrape_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "page_title": soup.title.string if soup.title else "",
            "data_links": []
        }

        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True)
            if text and len(text) > 0:
                data["data_links"].append({
                    "title": text[:100],
                    "url": href if href.startswith('http') else f"https://www.szse.cn{href}"
                })

        data["data_links"] = data["data_links"][:50]
        save_json(data, "shenzhen_exchange.json")
        print(f"深圳交易所: 提取了 {len(data['data_links'])} 个链接")
    else:
        print("深圳交易所: 获取失败")

def scrape_bse():
    """爬取北京交易所数据"""
    print("\n=== 开始爬取北京交易所数据 ===")
    source = DATA_SOURCES["beijing_exchange"]
    response = fetch_page(source["url"])

    if response:
        soup = BeautifulSoup(response.text, 'html.parser')

        data = {
            "source": source["name"],
            "url": source["url"],
            "scrape_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "page_title": soup.title.string if soup.title else "",
            "data_links": []
        }

        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True)
            if text and len(text) > 0:
                data["data_links"].append({
                    "title": text[:100],
                    "url": href if href.startswith('http') else f"https://www.bse.cn{href}"
                })

        data["data_links"] = data["data_links"][:50]
        save_json(data, "beijing_exchange.json")
        print(f"北京交易所: 提取了 {len(data['data_links'])} 个链接")
    else:
        print("北京交易所: 获取失败")

def scrape_eastmoney_industry():
    """爬取东方财富行业研报"""
    print("\n=== 开始爬取东方财富行业研报 ===")
    source = DATA_SOURCES["eastmoney_industry"]
    response = fetch_page(source["url"])

    if response:
        soup = BeautifulSoup(response.text, 'html.parser')

        data = {
            "source": source["name"],
            "url": source["url"],
            "scrape_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "page_title": soup.title.string if soup.title else "",
            "report_info": []
        }

        # 尝试提取研报信息
        for item in soup.find_all(['div', 'li', 'td']):
            text = item.get_text(strip=True)
            if text and len(text) > 10 and len(text) < 200:
                if any(keyword in text for keyword in ['研报', '报告', '行业', '证券', '公司']):
                    data["report_info"].append(text[:200])

        data["report_info"] = list(set(data["report_info"]))[:30]
        save_json(data, "eastmoney_industry.json")
        print(f"东方财富行业研报: 提取了 {len(data['report_info'])} 条信息")
    else:
        print("东方财富行业研报: 获取失败")

def scrape_eastmoney_stock():
    """爬取东方财富个股研报"""
    print("\n=== 开始爬取东方财富个股研报 ===")
    source = DATA_SOURCES["eastmoney_stock"]
    response = fetch_page(source["url"])

    if response:
        soup = BeautifulSoup(response.text, 'html.parser')

        data = {
            "source": source["name"],
            "url": source["url"],
            "scrape_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "page_title": soup.title.string if soup.title else "",
            "report_info": []
        }

        for item in soup.find_all(['div', 'li', 'td']):
            text = item.get_text(strip=True)
            if text and len(text) > 10 and len(text) < 200:
                if any(keyword in text for keyword in ['研报', '报告', '评级', '目标价']):
                    data["report_info"].append(text[:200])

        data["report_info"] = list(set(data["report_info"]))[:30]
        save_json(data, "eastmoney_stock.json")
        print(f"东方财富个股研报: 提取了 {len(data['report_info'])} 条信息")
    else:
        print("东方财富个股研报: 获取失败")

def scrape_stats_bureau():
    """爬取国家统计局数据"""
    print("\n=== 开始爬取国家统计局数据 ===")
    source = DATA_SOURCES["stats_bureau"]
    response = fetch_page(source["url"])

    if response:
        soup = BeautifulSoup(response.text, 'html.parser')

        data = {
            "source": source["name"],
            "url": source["url"],
            "scrape_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "page_title": soup.title.string if soup.title else "",
            "data_info": []
        }

        # 提取数据发布信息
        for item in soup.find_all(['li', 'div']):
            text = item.get_text(strip=True)
            if text and len(text) > 20 and len(text) < 300:
                if any(keyword in text for keyword in ['发布', '数据', '统计', '增长', '指数']):
                    data["data_info"].append(text[:300])

        data["data_info"] = list(set(data["data_info"]))[:50]
        save_json(data, "stats_bureau.json")
        print(f"国家统计局: 提取了 {len(data['data_info'])} 条信息")
    else:
        print("国家统计局: 获取失败")

def main():
    """主函数"""
    print("=" * 60)
    print("开始爬取数据源")
    print("=" * 60)

    # 确保目录存在
    os.makedirs(BASE_DIR, exist_ok=True)

    # 按顺序爬取各个数据源
    scrape_sse()
    random_delay()

    scrape_szse()
    random_delay()

    scrape_bse()
    random_delay()

    scrape_eastmoney_industry()
    random_delay()

    scrape_eastmoney_stock()
    random_delay()

    scrape_stats_bureau()

    print("\n" + "=" * 60)
    print("爬取任务完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
