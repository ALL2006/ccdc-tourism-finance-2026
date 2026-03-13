<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { ElCard, ElTag, ElTabs, ElTabPane, ElSkeleton, ElEmpty, ElIcon, ElTooltip } from 'element-plus'
import {
  TrendCharts,
  Document,
  Calendar,
  ArrowUp,
  ArrowDown,
  Minus,
  Clock,
  View,
  Star,
  StarFilled,
  Link
} from '@element-plus/icons-vue'
import { newsApi, type StockQuote, type NewsItem, type CalendarEvent, type NewsCategory } from '@/api/news'

// 响应式数据
const loading = ref(true)
const marketLoading = ref(true)
const newsLoading = ref(true)
const calendarLoading = ref(true)

const marketData = ref<StockQuote[]>([])
const marketSummary = ref({
  up_count: 0,
  down_count: 0,
  flat_count: 0,
  avg_change: 0,
  best_performer: '',
  worst_performer: ''
})
const updateTime = ref('')
const dataDate = ref('')  // 股票数据日期

const newsList = ref<NewsItem[]>([])
const calendarEvents = ref<CalendarEvent[]>([])
const activeCategory = ref<NewsCategory | 'all'>('all')

// 收藏的新闻ID（从localStorage持久化）
const STORAGE_KEY = 'investor_news_starred'
const loadStarredNews = (): Set<number> => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    return saved ? new Set(JSON.parse(saved)) : new Set()
  } catch {
    return new Set()
  }
}
const starredNews = ref<Set<number>>(loadStarredNews())

// 资讯分类标签
const categoryTabs = [
  { key: 'all', label: '全部' },
  { key: 'company', label: '公司公告' },
  { key: 'industry', label: '行业动态' },
  { key: 'policy', label: '政策解读' }
]

// 过滤后的资讯
const filteredNews = computed(() => {
  if (activeCategory.value === 'all') {
    return newsList.value
  }
  return newsList.value.filter(item => item.category === activeCategory.value)
})

// 格式化涨跌幅
const formatChange = (pct: number) => {
  const sign = pct > 0 ? '+' : ''
  return `${sign}${pct.toFixed(2)}%`
}

// 获取涨跌幅颜色
const getChangeColor = (pct: number) => {
  if (pct > 0) return '#f5222d'  // 红涨
  if (pct < 0) return '#52c41a'  // 绿跌
  return '#909399'
}

// 获取重要性标签类型
const getImportanceType = (importance: string) => {
  switch (importance) {
    case 'high': return 'danger'
    case 'medium': return 'warning'
    default: return 'info'
  }
}

// 获取重要性文字
const getImportanceText = (importance: string) => {
  switch (importance) {
    case 'high': return '重要'
    case 'medium': return '一般'
    default: return '低'
  }
}

// 获取日历事件图标
const getEventIcon = (type: string) => {
  switch (type) {
    case '财报发布':
    case '财报预约':
    case '财报周期':
      return '📊'
    case '股东大会':
      return '👥'
    case '分红派息':
      return '💰'
    case '行业数据':
      return '📈'
    default:
      return '📅'
  }
}

// 切换收藏
const toggleStar = (id: number) => {
  if (starredNews.value.has(id)) {
    starredNews.value.delete(id)
  } else {
    starredNews.value.add(id)
  }
  // 持久化到 localStorage
  localStorage.setItem('starredNews', JSON.stringify([...starredNews.value]))
}

// 打开新闻链接
const openNewsUrl = (item: NewsItem) => {
  if (item.url) {
    window.open(item.url, '_blank')
  }
}

// 加载市场数据
const loadMarketData = async () => {
  marketLoading.value = true
  try {
    const data = await newsApi.getMarketOverview()
    marketData.value = data.stocks
    marketSummary.value = data.summary
    updateTime.value = data.update_time
    dataDate.value = data.data_date || ''
  } catch (error) {
    console.error('加载市场数据失败:', error)
  } finally {
    marketLoading.value = false
  }
}

// 加载资讯列表
const loadNewsList = async () => {
  newsLoading.value = true
  try {
    const data = await newsApi.getNewsList(undefined, 30)
    newsList.value = data.news
  } catch (error) {
    console.error('加载资讯失败:', error)
  } finally {
    newsLoading.value = false
  }
}

// 加载投资日历
const loadCalendar = async () => {
  calendarLoading.value = true
  try {
    const data = await newsApi.getInvestmentCalendar(60)
    calendarEvents.value = data.events
  } catch (error) {
    console.error('加载日历失败:', error)
  } finally {
    calendarLoading.value = false
  }
}

// 初始化加载
onMounted(async () => {
  loading.value = true
  await Promise.all([
    loadMarketData(),
    loadNewsList(),
    loadCalendar()
  ])
  loading.value = false
})
</script>

<template>
  <div class="investor-news">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1>实时资讯</h1>
      <p class="update-time">
        <el-icon><Clock /></el-icon>
        <span>数据更新: {{ updateTime || '加载中...' }}</span>
      </p>
    </div>

    <!-- 市场速览 -->
    <el-card class="section-card market-section">
      <template #header>
        <div class="section-header">
          <div class="section-title-group">
            <span class="section-title">
              <el-icon><TrendCharts /></el-icon>
              市场速览
            </span>
            <span v-if="dataDate" class="data-date">数据日期: {{ dataDate }}</span>
          </div>
          <div class="market-summary">
            <el-tag type="danger" effect="plain">涨 {{ marketSummary.up_count }}</el-tag>
            <el-tag type="success" effect="plain">跌 {{ marketSummary.down_count }}</el-tag>
            <el-tag type="info" effect="plain">平均 {{ formatChange(marketSummary.avg_change) }}</el-tag>
          </div>
        </div>
      </template>

      <el-skeleton :loading="marketLoading" :rows="3" animated>
        <div class="stock-cards">
          <div
            v-for="stock in marketData"
            :key="stock.stock_code"
            class="stock-card"
            :class="{ 'up': stock.change_pct > 0, 'down': stock.change_pct < 0 }"
          >
            <div class="stock-info">
              <span class="stock-name">{{ stock.company_name }}</span>
              <span class="stock-type">{{ stock.company_type }}</span>
            </div>
            <div class="stock-price">
              <div class="price-row">
                <el-tooltip content="当日收盘价（每股价格）" placement="top">
                  <span class="price-label">股价</span>
                </el-tooltip>
                <span class="price-value">{{ stock.current_price.toFixed(2) }} 元</span>
              </div>
              <div class="change-row">
                <el-tooltip content="相比前一交易日收盘价的涨跌幅度" placement="top">
                  <span class="change-label">涨跌</span>
                </el-tooltip>
                <span
                  class="change-value"
                  :style="{ color: getChangeColor(stock.change_pct) }"
                >
                  <el-icon v-if="stock.change_pct > 0"><ArrowUp /></el-icon>
                  <el-icon v-else-if="stock.change_pct < 0"><ArrowDown /></el-icon>
                  <el-icon v-else><Minus /></el-icon>
                  {{ formatChange(stock.change_pct) }}
                </span>
              </div>
            </div>
            <div class="stock-meta">
              <div class="meta-item">
                <el-tooltip :content="`当日成交量（1手=100股，共${(stock.volume / 10000).toFixed(0)}万手≈${(stock.volume * 100 / 10000).toFixed(0)}万股）`" placement="top">
                  <span class="meta-label">成交量</span>
                </el-tooltip>
                <span class="meta-value">{{ (stock.volume / 10000).toFixed(0) }}万手</span>
              </div>
              <div class="meta-item">
                <el-tooltip content="公司总市值 = 股价 × 总股本" placement="top">
                  <span class="meta-label">市值</span>
                </el-tooltip>
                <span class="meta-value">{{ stock.market_cap ? stock.market_cap.toFixed(0) + '亿' : '--' }}</span>
              </div>
            </div>
          </div>
        </div>
      </el-skeleton>
    </el-card>

    <!-- 主内容区域：资讯 + 日历 -->
    <div class="main-content">
      <!-- 最新资讯 -->
      <el-card class="section-card news-section">
        <template #header>
          <div class="section-header">
            <span class="section-title">
              <el-icon><Document /></el-icon>
              最新资讯
            </span>
          </div>
        </template>

        <!-- 资讯分类标签 -->
        <el-tabs v-model="activeCategory" class="news-tabs">
          <el-tab-pane
            v-for="tab in categoryTabs"
            :key="tab.key"
            :label="tab.label"
            :name="tab.key"
          />
        </el-tabs>

        <el-skeleton :loading="newsLoading" :rows="5" animated>
          <div v-if="filteredNews.length > 0" class="news-list">
            <div
              v-for="item in filteredNews"
              :key="item.id"
              class="news-item"
              :class="{ 'clickable': item.url }"
              @click="openNewsUrl(item)"
            >
              <div class="news-main">
                <div class="news-header">
                  <el-tag
                    :type="getImportanceType(item.importance)"
                    size="small"
                    effect="light"
                  >
                    {{ getImportanceText(item.importance) }}
                  </el-tag>
                  <el-tag size="small" effect="plain">{{ item.category_name }}</el-tag>
                  <span v-if="item.company" class="news-company">{{ item.company }}</span>
                </div>
                <h3 class="news-title">
                  {{ item.title }}
                  <el-icon v-if="item.url" class="link-icon"><Link /></el-icon>
                </h3>
                <div class="news-footer">
                  <span class="news-source">{{ item.source }}</span>
                  <span class="news-time">{{ item.time_ago }}</span>
                </div>
              </div>
              <div class="news-actions">
                <el-icon
                  class="action-icon"
                  :class="{ 'starred': starredNews.has(item.id) }"
                  @click.stop="toggleStar(item.id)"
                >
                  <StarFilled v-if="starredNews.has(item.id)" />
                  <Star v-else />
                </el-icon>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无资讯" />
        </el-skeleton>
      </el-card>

      <!-- 投资日历 -->
      <el-card class="section-card calendar-section">
        <template #header>
          <div class="section-header">
            <span class="section-title">
              <el-icon><Calendar /></el-icon>
              投资日历
            </span>
            <span class="calendar-range">未来60天</span>
          </div>
        </template>

        <el-skeleton :loading="calendarLoading" :rows="4" animated>
          <div v-if="calendarEvents.length > 0" class="calendar-list">
            <div
              v-for="event in calendarEvents"
              :key="event.id"
              class="calendar-item"
              :class="`importance-${event.importance}`"
            >
              <div class="calendar-date">
                <span class="date-day">{{ event.date.split('-')[2] }}</span>
                <span class="date-month">{{ event.date.split('-')[1] }}月</span>
              </div>
              <div class="calendar-content">
                <div class="calendar-title">
                  <span class="event-icon">{{ getEventIcon(event.type) }}</span>
                  {{ event.title }}
                </div>
                <div class="calendar-meta">
                  <el-tag size="small" effect="plain">{{ event.type }}</el-tag>
                  <span v-if="event.company" class="event-company">{{ event.company }}</span>
                </div>
                <p class="calendar-desc">{{ event.description }}</p>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无日程" :image-size="60" />
        </el-skeleton>
      </el-card>
    </div>
  </div>
</template>

<style scoped lang="scss">
.investor-news {
  flex: none; // 不占用剩余空间
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding: 20px;
  // 移除内部滚动，让父容器处理整体滚动

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;

    h1 {
      margin: 0;
      font-size: 24px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .update-time {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      color: var(--text-secondary);

      .el-icon {
        font-size: 14px;
      }
    }
  }

  .section-card {
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);

    :deep(.el-card__header) {
      padding: 16px 20px;
      border-bottom: 1px solid var(--border-light);
    }

    :deep(.el-card__body) {
      padding: 16px 20px;
    }

    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .section-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 600;
        color: var(--text-primary);

        .el-icon {
          font-size: 18px;
          color: var(--primary-color);
        }
      }
    }
  }
}

// 市场速览
.market-section {
  .section-title-group {
    display: flex;
    align-items: center;
    gap: 16px;

    .data-date {
      font-size: 12px;
      color: var(--text-secondary);
      background: var(--bg-secondary);
      padding: 2px 8px;
      border-radius: 4px;
    }
  }

  .market-summary {
    display: flex;
    gap: 8px;
  }

  .stock-cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;

    @media (max-width: 1200px) {
      grid-template-columns: repeat(3, 1fr);
    }

    @media (max-width: 768px) {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  .stock-card {
    background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
    border-radius: 12px;
    padding: 16px;
    border: 1px solid var(--border-light);
    transition: all 0.3s ease;
    cursor: pointer;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }

    &.up {
      background: linear-gradient(135deg, #fff1f0 0%, #ffffff 100%);
      border-color: #ffccc7;
    }

    &.down {
      background: linear-gradient(135deg, #f6ffed 0%, #ffffff 100%);
      border-color: #b7eb8f;
    }

    .stock-info {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;

      .stock-name {
        font-size: 15px;
        font-weight: 600;
        color: var(--text-primary);
      }

      .stock-type {
        font-size: 12px;
        color: var(--text-secondary);
        background: var(--bg-secondary);
        padding: 2px 8px;
        border-radius: 4px;
      }
    }

    .stock-price {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-bottom: 12px;
      padding: 12px;
      background: rgba(0, 0, 0, 0.02);
      border-radius: 8px;

      .price-row, .change-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      .price-label, .change-label {
        font-size: 12px;
        color: var(--text-secondary);
      }

      .price-value {
        font-size: 20px;
        font-weight: 700;
        color: var(--text-primary);
      }

      .change-value {
        display: flex;
        align-items: center;
        gap: 2px;
        font-size: 14px;
        font-weight: 600;

        .el-icon {
          font-size: 12px;
        }
      }
    }

    .stock-meta {
      display: flex;
      justify-content: space-between;
      padding-top: 8px;
      border-top: 1px dashed var(--border-light);

      .meta-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        flex: 1;

        .meta-label {
          font-size: 11px;
          color: var(--text-placeholder);
          margin-bottom: 2px;
        }

        .meta-value {
          font-size: 13px;
          font-weight: 500;
          color: var(--text-secondary);
        }
      }
    }
  }
}

// 主内容区域
.main-content {
  display: grid;
  grid-template-columns: 1fr 380px;
  gap: 20px;
  flex: none; // 不占用剩余空间
  height: auto; // 自动高度，允许内容撑开

  @media (max-width: 1024px) {
    grid-template-columns: 1fr;
  }
}

// 资讯部分
.news-section {
  display: flex;
  flex-direction: column;
  height: auto; // 自动高度

  :deep(.el-card__body) {
    display: flex;
    flex-direction: column;
    height: auto; // 自动高度
    overflow: visible; // 允许内容溢出
  }

  .news-tabs {
    margin-bottom: 16px;
    flex-shrink: 0;

    :deep(.el-tabs__header) {
      margin: 0;
    }

    :deep(.el-tabs__nav-wrap)::after {
      display: none;
    }

    :deep(.el-tabs__item) {
      font-size: 13px;
      padding: 0 16px;
    }
  }

  .news-list {
    // 不需要单独滚动，跟随页面滚动
  }

  .news-item {
    display: flex;
    justify-content: space-between;
    padding: 16px 0;
    border-bottom: 1px solid var(--border-lighter);
    cursor: default;
    transition: background 0.2s;

    &:last-child {
      border-bottom: none;
    }

    &.clickable {
      cursor: pointer;

      &:hover {
        background: var(--bg-secondary);
        margin: 0 -12px;
        padding: 16px 12px;
        border-radius: 8px;
      }

      .news-title {
        color: var(--primary-color);

        &:hover {
          text-decoration: underline;
        }
      }
    }

    .news-main {
      flex: 1;
      min-width: 0;

      .news-header {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;

        .news-company {
          font-size: 12px;
          color: var(--primary-color);
          background: rgba(102, 126, 234, 0.1);
          padding: 2px 8px;
          border-radius: 4px;
        }
      }

      .news-title {
        margin: 0 0 8px;
        font-size: 15px;
        font-weight: 500;
        color: var(--text-primary);
        line-height: 1.5;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        transition: color 0.2s;

        .link-icon {
          margin-left: 6px;
          font-size: 14px;
          color: var(--primary-color);
          vertical-align: middle;
        }
      }

      .news-footer {
        display: flex;
        gap: 16px;
        font-size: 12px;
        color: var(--text-placeholder);

        .news-source {
          &::before {
            content: '来源: ';
          }
        }
      }
    }

    .news-actions {
      display: flex;
      align-items: flex-start;
      padding-left: 12px;

      .action-icon {
        font-size: 18px;
        color: #c0c4cc;
        cursor: pointer;
        transition: all 0.2s;

        &:hover {
          color: #e6a23c;
          transform: scale(1.1);
        }

        &.starred {
          color: #e6a23c !important;
        }
      }
    }
  }
}

// 日历部分
.calendar-section {
  .calendar-range {
    font-size: 12px;
    color: var(--text-secondary);
  }

  .calendar-list {
    max-height: 500px;
    overflow-y: auto;
    padding-right: 8px;

    &::-webkit-scrollbar {
      width: 4px;
    }

    &::-webkit-scrollbar-thumb {
      background: var(--border-light);
      border-radius: 2px;
    }
  }

  .calendar-item {
    display: flex;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid var(--border-lighter);

    &:last-child {
      border-bottom: none;
    }

    &.importance-high {
      .calendar-date {
        background: linear-gradient(135deg, #ff4d4f 0%, #ff7875 100%);
      }
    }

    &.importance-medium {
      .calendar-date {
        background: linear-gradient(135deg, #faad14 0%, #ffc53d 100%);
      }
    }

    &.importance-low {
      .calendar-date {
        background: linear-gradient(135deg, #1890ff 0%, #40a9ff 100%);
      }
    }

    .calendar-date {
      flex-shrink: 0;
      width: 48px;
      height: 48px;
      border-radius: 8px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: white;

      .date-day {
        font-size: 18px;
        font-weight: 700;
        line-height: 1;
      }

      .date-month {
        font-size: 10px;
        opacity: 0.9;
        margin-top: 2px;
      }
    }

    .calendar-content {
      flex: 1;
      min-width: 0;

      .calendar-title {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 14px;
        font-weight: 500;
        color: var(--text-primary);
        margin-bottom: 6px;
        line-height: 1.4;

        .event-icon {
          font-size: 14px;
        }
      }

      .calendar-meta {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 6px;

        .event-company {
          font-size: 12px;
          color: var(--primary-color);
        }
      }

      .calendar-desc {
        margin: 0;
        font-size: 12px;
        color: var(--text-secondary);
        line-height: 1.5;
      }
    }
  }
}

// CSS变量（如果项目中没有定义）
:root {
  --text-primary: #303133;
  --text-secondary: #606266;
  --text-placeholder: #c0c4cc;
  --border-light: #e4e7ed;
  --border-lighter: #ebeef5;
  --bg-secondary: #f5f7fa;
  --primary-color: #667eea;
  --success-color: #67c23a;
  --warning-color: #e6a23c;
  --danger-color: #f56c6c;
}
</style>
