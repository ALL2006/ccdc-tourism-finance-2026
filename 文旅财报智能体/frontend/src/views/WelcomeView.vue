<script setup lang="ts">
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { DataAnalysis, UserFilled, View } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// 核心亮点 - 只保留3个最重要的
const highlights = [
  {
    icon: '🤖',
    title: 'AI 智能分析',
    description: '自然语言提问，AI 即刻解读财报数据'
  },
  {
    icon: '📊',
    title: '全景健康评估',
    description: '12个维度量化企业运营健康度'
  },
  {
    icon: '📈',
    title: '智能公司对比',
    description: '一键对比多家文旅企业，AI 生成洞察报告'
  }
]

// 游客体验 - 直接进入
const handleGuestAccess = async () => {
  const success = await authStore.guestLogin()
  if (success) {
    ElMessage.success('欢迎体验文旅财报智能体！')
    router.push('/investor/overview')
  } else {
    ElMessage.error(authStore.error || '进入失败，请稍后重试')
  }
}

// 跳转到登录页
const goToLogin = () => {
  router.push('/login')
}
</script>

<template>
  <div class="welcome-page">
    <!-- 动态背景 -->
    <div class="animated-bg">
      <div class="bg-blob blob-1"></div>
      <div class="bg-blob blob-2"></div>
      <div class="particles">
        <div v-for="i in 30" :key="i" class="particle" :style="{
          left: Math.random() * 100 + '%',
          animationDelay: Math.random() * 5 + 's',
          animationDuration: (Math.random() * 3 + 4) + 's'
        }"></div>
      </div>
    </div>

    <!-- 顶部导航 -->
    <header class="header">
      <div class="header-content">
        <div class="logo">
          <el-icon :size="28" color="#409eff"><DataAnalysis /></el-icon>
          <span class="logo-text">文旅财报智能体</span>
        </div>
        <el-button type="primary" :icon="UserFilled" @click="goToLogin">
          登录
        </el-button>
      </div>
    </header>

    <!-- Hero Section -->
    <section class="hero-section">
      <div class="hero-content">
        <div class="hero-badge">
          <span>🏆</span>
          <span>第19届中国大学生计算机设计大赛</span>
        </div>

        <h1 class="hero-title">
          <span class="gradient-text">AI 驱动</span>
          <span>文旅财务洞察</span>
        </h1>

        <p class="hero-description">
          用自然语言提问，AI 即刻解读 8 家文旅上市公司财报数据，
          <br />
          多角色视角，全方位洞察企业健康度。
        </p>

        <div class="hero-actions">
          <el-button type="primary" size="large" :icon="View" @click="handleGuestAccess" :loading="authStore.loading">
            游客体验
          </el-button>
          <el-button size="large" :icon="UserFilled" @click="goToLogin">
            账号登录
          </el-button>
        </div>

        <!-- 核心亮点 -->
        <div class="highlights">
          <div v-for="(item, index) in highlights" :key="index" class="highlight-item">
            <span class="highlight-icon">{{ item.icon }}</span>
            <div class="highlight-content">
              <h3>{{ item.title }}</h3>
              <p>{{ item.description }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧装饰卡片 -->
      <div class="hero-visual">
        <div class="visual-card card-1">
          <span class="card-icon">📊</span>
          <span class="card-text">健康度: 85</span>
        </div>
        <div class="visual-card card-2">
          <span class="card-icon">🤖</span>
          <span class="card-text">AI 分析中...</span>
        </div>
      </div>
    </section>

    <!-- 页脚 -->
    <footer class="footer">
      <span>© 2026 码上云开工 · 第19届中国大学生计算机设计大赛</span>
    </footer>
  </div>
</template>

<style scoped lang="scss">
.welcome-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
  color: #e2e8f0;
  overflow-x: hidden;
  position: relative;
  display: flex;
  flex-direction: column;
}

// 动态背景
.animated-bg {
  position: fixed;
  inset: 0;
  z-index: 0;
  overflow: hidden;

  .bg-blob {
    position: absolute;
    border-radius: 50%;
    filter: blur(100px);
    opacity: 0.3;
    animation: blob 20s ease-in-out infinite;
  }

  .blob-1 {
    width: 600px;
    height: 600px;
    background: linear-gradient(135deg, #3b82f6, #6366f1);
    top: -200px;
    right: -200px;
  }

  .blob-2 {
    width: 500px;
    height: 500px;
    background: linear-gradient(135deg, #8b5cf6, #a855f7);
    bottom: -150px;
    left: -150px;
    animation-delay: -10s;
  }

  .particles {
    position: absolute;
    inset: 0;

    .particle {
      position: absolute;
      width: 3px;
      height: 3px;
      background: rgba(255, 255, 255, 0.4);
      border-radius: 50%;
      animation: float 6s ease-in-out infinite;
      bottom: -10px;
    }
  }
}

@keyframes blob {
  0%, 100% { transform: translate(0, 0) scale(1); }
  25% { transform: translate(30px, -40px) scale(1.1); }
  50% { transform: translate(-30px, 30px) scale(0.9); }
  75% { transform: translate(40px, 20px) scale(1.05); }
}

@keyframes float {
  0% { transform: translateY(0) rotate(0deg); opacity: 0; }
  10% { opacity: 1; }
  90% { opacity: 1; }
  100% { transform: translateY(-100vh) rotate(720deg); opacity: 0; }
}

// 头部
.header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  background: rgba(15, 23, 42, 0.8);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);

  .header-content {
    max-width: 1200px;
    margin: 0 auto;
    padding: 1rem 2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .logo {
    display: flex;
    align-items: center;
    gap: 0.75rem;

    .logo-text {
      font-size: 1.25rem;
      font-weight: 700;
      background: linear-gradient(135deg, #3b82f6, #8b5cf6);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
  }
}

// Hero Section
.hero-section {
  flex: 1;
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  padding: 6rem 2rem 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;

  .hero-content {
    flex: 1;
    max-width: 600px;
  }

  .hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 1rem;
    background: rgba(59, 130, 246, 0.1);
    border: 1px solid rgba(59, 130, 246, 0.3);
    border-radius: 9999px;
    font-size: 0.875rem;
    margin-bottom: 1.5rem;
  }

  .hero-title {
    font-size: 3rem;
    font-weight: 800;
    line-height: 1.3;
    margin: 0 0 1.25rem;

    .gradient-text {
      display: block;
      background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 50%, #a855f7 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }
  }

  .hero-description {
    font-size: 1.125rem;
    color: #94a3b8;
    line-height: 1.8;
    margin: 0 0 2rem;
  }

  .hero-actions {
    display: flex;
    gap: 1rem;
    margin-bottom: 3rem;

    :deep(.el-button) {
      height: 48px;
      padding: 0 2rem;
      font-size: 1rem;
      font-weight: 600;
      border-radius: 0.5rem;
    }
  }

  // 核心亮点
  .highlights {
    display: flex;
    flex-direction: column;
    gap: 1rem;

    .highlight-item {
      display: flex;
      align-items: flex-start;
      gap: 1rem;
      padding: 1rem 1.25rem;
      background: rgba(30, 41, 59, 0.5);
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 0.75rem;
      transition: all 0.3s ease;

      &:hover {
        border-color: rgba(59, 130, 246, 0.3);
        transform: translateX(5px);
      }

      .highlight-icon {
        font-size: 1.5rem;
        flex-shrink: 0;
      }

      .highlight-content {
        h3 {
          font-size: 0.9375rem;
          font-weight: 600;
          margin: 0 0 0.25rem;
          color: #f1f5f9;
        }

        p {
          font-size: 0.8125rem;
          color: #94a3b8;
          margin: 0;
        }
      }
    }
  }

  // 右侧装饰卡片
  .hero-visual {
    position: absolute;
    right: 5%;
    top: 50%;
    transform: translateY(-50%);

    .visual-card {
      position: absolute;
      padding: 1rem 1.5rem;
      background: rgba(30, 41, 59, 0.9);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 1rem;
      display: flex;
      align-items: center;
      gap: 0.75rem;
      animation: floatCard 4s ease-in-out infinite;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);

      .card-icon {
        font-size: 1.25rem;
      }

      .card-text {
        font-weight: 600;
        font-size: 0.9375rem;
      }

      &.card-1 {
        top: -80px;
        right: 0;
      }

      &.card-2 {
        top: 20px;
        right: -30px;
        animation-delay: 1s;
      }
    }
  }
}

@keyframes floatCard {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-15px); }
}

// 页脚
.footer {
  position: relative;
  z-index: 1;
  padding: 1.5rem 2rem;
  text-align: center;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  font-size: 0.8125rem;
  color: #64748b;
}

// 响应式
@media (max-width: 1024px) {
  .hero-visual {
    display: none;
  }
}

@media (max-width: 640px) {
  .hero-section {
    padding: 5rem 1.5rem 2rem;

    .hero-title {
      font-size: 2rem;
    }

    .hero-description {
      font-size: 1rem;
    }

    .highlights .highlight-item {
      padding: 0.875rem 1rem;
    }
  }
}
</style>
