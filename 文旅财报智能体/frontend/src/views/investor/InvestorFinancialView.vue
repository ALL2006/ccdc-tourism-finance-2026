<script setup lang="ts">
import { ElCard, ElButton } from 'element-plus'
import { useRouter } from 'vue-router'

const router = useRouter()

const goToOverview = () => {
  router.push('/investor/overview')
}
</script>

<template>
  <div class="investor-financial">
    <el-card class="guide-card">
      <div class="guide-header">
        <div class="guide-icon">📊</div>
        <h2 class="guide-title">深入分析文旅企业财务状况</h2>
        <p class="guide-subtitle">从「公司概览」选择任意公司，开启全面的财务分析之旅</p>
      </div>

      <div class="guide-features">
        <div class="feature-item">
          <div class="feature-icon-wrapper health">
            <span class="feature-icon">🏥</span>
          </div>
          <div class="feature-content">
            <h3 class="feature-title">健康度评估</h3>
            <p class="feature-desc">综合盈利、成长、偿债、运营四维度，智能评估企业健康水平</p>
          </div>
        </div>

        <div class="feature-item">
          <div class="feature-icon-wrapper profit">
            <span class="feature-icon">💰</span>
          </div>
          <div class="feature-content">
            <h3 class="feature-title">盈利能力分析</h3>
            <p class="feature-desc">ROE、ROA、毛利率、净利率等核心指标深度解析</p>
          </div>
        </div>

        <div class="feature-item">
          <div class="feature-icon-wrapper growth">
            <span class="feature-icon">📈</span>
          </div>
          <div class="feature-content">
            <h3 class="feature-title">成长性分析</h3>
            <p class="feature-desc">营收与利润增长率追踪，洞察企业发展潜力</p>
          </div>
        </div>

        <div class="feature-item">
          <div class="feature-icon-wrapper risk">
            <span class="feature-icon">⚠️</span>
          </div>
          <div class="feature-content">
            <h3 class="feature-title">风险评估</h3>
            <p class="feature-desc">财务风险、经营风险、文旅风险多维度预警</p>
          </div>
        </div>

        <div class="feature-item">
          <div class="feature-icon-wrapper tourism">
            <span class="feature-icon">🏔️</span>
          </div>
          <div class="feature-content">
            <h3 class="feature-title">文旅特色分析</h3>
            <p class="feature-desc">疫情恢复度、淡旺季波动、行业趋势专业分析</p>
          </div>
        </div>

        <div class="feature-item">
          <div class="feature-icon-wrapper trend">
            <span class="feature-icon">📉</span>
          </div>
          <div class="feature-content">
            <h3 class="feature-title">历史趋势</h3>
            <p class="feature-desc">32年历史数据可视化，追踪企业长期发展轨迹</p>
          </div>
        </div>
      </div>

      <div class="guide-action">
        <el-button type="primary" size="large" @click="goToOverview">
          <template #icon>
            <span>👆</span>
          </template>
          前往公司概览选择
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.investor-financial {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .guide-card {
    flex: 1;
    border-radius: 12px;
    overflow: auto;
    display: flex;
    flex-direction: column;

    :deep(.el-card__body) {
      padding: var(--spacing-xl, 32px);
    }
  }

  .guide-header {
    text-align: center;
    margin-bottom: var(--spacing-xl, 32px);

    .guide-icon {
      font-size: 64px;
      margin-bottom: var(--spacing-md, 16px);
      animation: float 3s ease-in-out infinite;
    }

    .guide-title {
      font-size: 26px;
      font-weight: 700;
      color: var(--text-primary, #303133);
      margin: 0 0 var(--spacing-sm, 12px) 0;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    .guide-subtitle {
      font-size: 15px;
      color: var(--text-secondary, #606266);
      margin: 0;
    }
  }

  .guide-features {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: var(--spacing-md, 16px);
    margin-bottom: var(--spacing-xl, 32px);

    .feature-item {
      display: flex;
      align-items: flex-start;
      gap: var(--spacing-md, 16px);
      padding: var(--spacing-md, 16px);
      border-radius: var(--border-radius-md, 8px);
      background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
      border: 1px solid var(--border-lighter, #e4e7ed);
      transition: all 0.3s ease;

      &:hover {
        transform: translateY(-4px);
        box-shadow: var(--shadow-md, 0 4px 16px rgba(0, 0, 0, 0.1));
        border-color: var(--el-color-primary-light-5, #a0cfff);
      }

      .feature-icon-wrapper {
        flex-shrink: 0;
        width: 48px;
        height: 48px;
        border-radius: var(--border-radius-md, 8px);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;

        &.health { background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%); }
        &.profit { background: linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%); }
        &.growth { background: linear-gradient(135deg, #fff0f6 0%, #ffd6e7 100%); }
        &.risk { background: linear-gradient(135deg, #fff2e8 0%, #ffd8bf 100%); }
        &.tourism { background: linear-gradient(135deg, #f9f0ff 0%, #efdbff 100%); }
        &.trend { background: linear-gradient(135deg, #e6f7ff 0%, #91d5ff 100%); }
      }

      .feature-content {
        flex: 1;

        .feature-title {
          font-size: 16px;
          font-weight: 600;
          color: var(--text-primary, #303133);
          margin: 0 0 var(--spacing-xs, 8px) 0;
        }

        .feature-desc {
          font-size: 13px;
          color: var(--text-secondary, #606266);
          margin: 0;
          line-height: 1.5;
        }
      }
    }
  }

  .guide-action {
    text-align: center;

    .el-button {
      padding: 12px 32px;
      font-size: 16px;
      border-radius: var(--border-radius-lg, 12px);

      span {
        margin-right: var(--spacing-xs, 8px);
      }
    }
  }
}

// 浮动动画
@keyframes float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-10px);
  }
}
</style>
