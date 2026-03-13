<script setup lang="ts">
import { useRouter } from 'vue-router'
import { TrendCharts, OfficeBuilding, Management, DataAnalysis, ArrowRight, UserFilled } from '@element-plus/icons-vue'

const router = useRouter()

// 功能亮点数据
const features = [
  {
    icon: '📊',
    title: '运营评估',
    description: '多维度分析企业财务状况，提供健康度评分和行业对标',
    color: 'from-blue-500 to-cyan-500'
  },
  {
    icon: '🤖',
    title: '智能问数',
    description: '自然语言交互，快速获取财务分析结果，AI驱动决策',
    color: 'from-purple-500 to-pink-500'
  },
  {
    icon: '📈',
    title: '公司对比',
    description: '多公司横向对比，AI智能分析报告，发现投资机会',
    color: 'from-orange-500 to-red-500'
  },
  {
    icon: '🌱',
    title: 'ESG分析',
    description: '环境、社会、治理三维度评估，可持续发展洞察',
    color: 'from-green-500 to-emerald-500'
  },
  {
    icon: '⚠️',
    title: '风险预警',
    description: '识别财务风险、经营风险，提供预警和建议',
    color: 'from-yellow-500 to-orange-500'
  },
  {
    icon: '📄',
    title: '报告导出',
    description: 'PDF/Excel格式专业分析报告，一键导出分享',
    color: 'from-indigo-500 to-violet-500'
  }
]

// 目标公司数据
const companies = [
  { name: '黄山旅游', code: 'sh600054', category: '景点' },
  { name: '峨眉山A', code: 'sz000888', category: '景点' },
  { name: '云南旅游', code: 'sz002059', category: '景点' },
  { name: '中青旅', code: 'sh600138', category: '旅行社' },
  { name: '中国中免', code: 'sh601888', category: '免税' },
  { name: '宋城演艺', code: 'sz300144', category: '文化' },
  { name: '华侨城A', code: 'sz000069', category: '文旅' },
  { name: '锦江酒店', code: 'sh600754', category: '酒店' }
]

// 角色视角数据
const roles = [
  {
    icon: TrendCharts,
    title: '投资者',
    subtitle: '投资决策支持',
    description: '公司概览、财务分析、横向对比、智能问数、实时资讯',
    features: ['健康度评分', '公司对比', '智能问数', '投资日历'],
    color: 'from-blue-500 to-indigo-500'
  },
  {
    icon: OfficeBuilding,
    title: '企业管理者',
    subtitle: '企业诊断优化',
    description: '企业诊断、健康检查、ESG评估、报告导出',
    features: ['健康概览', '智能诊断', 'ESG评估', '报告导出'],
    color: 'from-emerald-500 to-teal-500'
  },
  {
    icon: Management,
    title: '监管机构',
    subtitle: '行业监控预警',
    description: '行业监控、企业监控、合规分析、趋势分析',
    features: ['行业概览', '企业监控', '合规分析', '风险预警'],
    color: 'from-orange-500 to-amber-500'
  },
  {
    icon: DataAnalysis,
    title: '开发者',
    subtitle: '系统管理维护',
    description: '全部权限 + 数据资产管理、系统配置',
    features: ['全部功能', '数据管理', '系统配置', 'API监控'],
    color: 'from-purple-500 to-violet-500'
  }
]

// 技术栈
const techStack = [
  { name: 'Vue 3', icon: '💚' },
  { name: 'FastAPI', icon: '🚀' },
  { name: 'RAG', icon: '🧠' },
  { name: 'AI Agent', icon: '🤖' },
  { name: 'Element Plus', icon: '🎨' },
  { name: 'PostgreSQL', icon: '🐘' }
]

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
      <div class="bg-blob blob-3"></div>
      <div class="particles">
        <div v-for="i in 50" :key="i" class="particle" :style="{ 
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
          <el-icon :size="32" color="#409eff"><DataAnalysis /></el-icon>
          <div class="logo-text">
            <h1>文旅企业运营数据智能体</h1>
            <p>Tourism Finance AI Agent</p>
          </div>
        </div>
        <div class="header-actions">
          <el-button type="primary" :icon="UserFilled" @click="goToLogin">
            登录
          </el-button>
        </div>
      </div>
    </header>

    <!-- Hero Section -->
    <section class="hero-section">
      <div class="hero-content">
        <div class="hero-badge">
          <span class="badge-icon">🏆</span>
          <span>第19届中国大学生计算机设计大赛</span>
          <span class="badge-divider">|</span>
          <span>大数据主题赛参赛作品</span>
        </div>
        
        <h1 class="hero-title">
          <span class="gradient-text">AI驱动的</span>
          <br />
          <span>文旅财务分析平台</span>
        </h1>
        
        <p class="hero-description">
          基于 RAG 和 Agent 技术，为文旅产业提供智能化的财务数据分析与决策支持。
          <br />
          覆盖 8 家文旅上市公司，多角色视角，全方位洞察。
        </p>

        <div class="hero-actions">
          <el-button type="primary" size="large" :icon="ArrowRight" @click="goToLogin">
            立即体验
          </el-button>
          <el-button size="large" @click="document.querySelector('.features-section')?.scrollIntoView({ behavior: 'smooth' })">
            了解更多
          </el-button>
        </div>

        <div class="hero-stats">
          <div class="stat-item">
            <span class="stat-value">8</span>
            <span class="stat-label">文旅上市公司</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-value">4</span>
            <span class="stat-label">角色视角</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-value">6+</span>
            <span class="stat-label">核心功能</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-value">12</span>
            <span class="stat-label">数据维度</span>
          </div>
        </div>
      </div>

      <!-- 右侧装饰 -->
      <div class="hero-visual">
        <div class="visual-card card-1">
          <span class="card-icon">📊</span>
          <span class="card-text">健康度: 85</span>
        </div>
        <div class="visual-card card-2">
          <span class="card-icon">📈</span>
          <span class="card-text">+12.5%</span>
        </div>
        <div class="visual-card card-3">
          <span class="card-icon">🤖</span>
          <span class="card-text">AI分析中...</span>
        </div>
      </div>
    </section>

    <!-- 功能亮点 -->
    <section class="features-section">
      <div class="section-header">
        <h2 class="section-title">核心功能</h2>
        <p class="section-subtitle">全方位的文旅财务分析能力</p>
      </div>

      <div class="features-grid">
        <div 
          v-for="(feature, index) in features" 
          :key="index" 
          class="feature-card"
          :style="{ animationDelay: index * 0.1 + 's' }"
        >
          <div class="feature-icon">{{ feature.icon }}</div>
          <h3 class="feature-title">{{ feature.title }}</h3>
          <p class="feature-description">{{ feature.description }}</p>
          <div class="feature-gradient" :class="feature.color"></div>
        </div>
      </div>
    </section>

    <!-- 目标公司 -->
    <section class="companies-section">
      <div class="section-header">
        <h2 class="section-title">目标公司</h2>
        <p class="section-subtitle">覆盖文旅产业8家上市公司</p>
      </div>

      <div class="companies-grid">
        <div 
          v-for="(company, index) in companies" 
          :key="company.code"
          class="company-card"
          :style="{ animationDelay: index * 0.05 + 's' }"
        >
          <div class="company-category">{{ company.category }}</div>
          <div class="company-name">{{ company.name }}</div>
          <div class="company-code">{{ company.code }}</div>
        </div>
      </div>
    </section>

    <!-- 角色视角 -->
    <section class="roles-section">
      <div class="section-header">
        <h2 class="section-title">角色视角</h2>
        <p class="section-subtitle">不同角色，不同洞察</p>
      </div>

      <div class="roles-grid">
        <div 
          v-for="(role, index) in roles" 
          :key="role.title"
          class="role-card"
          :style="{ animationDelay: index * 0.1 + 's' }"
        >
          <div class="role-header" :class="role.color">
            <el-icon :size="40"><component :is="role.icon" /></el-icon>
          </div>
          <div class="role-content">
            <h3 class="role-title">{{ role.title }}</h3>
            <p class="role-subtitle">{{ role.subtitle }}</p>
            <p class="role-description">{{ role.description }}</p>
            <div class="role-features">
              <span v-for="f in role.features" :key="f" class="feature-tag">{{ f }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 技术栈 -->
    <section class="tech-section">
      <div class="section-header">
        <h2 class="section-title">技术栈</h2>
        <p class="section-subtitle">基于现代技术架构构建</p>
      </div>

      <div class="tech-grid">
        <div v-for="tech in techStack" :key="tech.name" class="tech-item">
          <span class="tech-icon">{{ tech.icon }}</span>
          <span class="tech-name">{{ tech.name }}</span>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="cta-section">
      <div class="cta-content">
        <h2 class="cta-title">准备好体验了吗？</h2>
        <p class="cta-description">登录后即可体验完整的AI分析能力</p>
        <el-button type="primary" size="large" :icon="ArrowRight" @click="goToLogin">
          立即登录
        </el-button>
      </div>
    </section>

    <!-- 页脚 -->
    <footer class="footer">
      <div class="footer-content">
        <div class="footer-info">
          <div class="footer-brand">
            <el-icon :size="24" color="#409eff"><DataAnalysis /></el-icon>
            <span>文旅财报智能体</span>
          </div>
          <p class="footer-copyright">© 2026 码上云开工 · 第19届中国大学生计算机设计大赛</p>
        </div>
        <div class="footer-links">
          <span>技术支持: 3123391178@qq.com</span>
        </div>
      </div>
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
    filter: blur(80px);
    opacity: 0.3;
    animation: blob 15s ease-in-out infinite;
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
    animation-delay: -5s;
  }

  .blob-3 {
    width: 400px;
    height: 400px;
    background: linear-gradient(135deg, #06b6d4, #3b82f6);
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    animation-delay: -10s;
    opacity: 0.2;
  }

  .particles {
    position: absolute;
    inset: 0;

    .particle {
      position: absolute;
      width: 4px;
      height: 4px;
      background: rgba(255, 255, 255, 0.3);
      border-radius: 50%;
      animation: float 5s ease-in-out infinite;
      bottom: -10px;
    }
  }
}

@keyframes blob {
  0%, 100% { transform: translate(0, 0) scale(1); }
  25% { transform: translate(20px, -30px) scale(1.1); }
  50% { transform: translate(-20px, 20px) scale(0.9); }
  75% { transform: translate(30px, 10px) scale(1.05); }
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
    max-width: 1400px;
    margin: 0 auto;
    padding: 1rem 2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .logo {
    display: flex;
    align-items: center;
    gap: 1rem;

    .logo-text {
      h1 {
        font-size: 1.25rem;
        font-weight: 700;
        margin: 0;
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
      }

      p {
        font-size: 0.75rem;
        color: #94a3b8;
        margin: 0;
      }
    }
  }
}

// Hero Section
.hero-section {
  position: relative;
  z-index: 1;
  min-height: 100vh;
  display: flex;
  align-items: center;
  padding: 8rem 2rem 4rem;
  max-width: 1400px;
  margin: 0 auto;

  .hero-content {
    flex: 1;
    max-width: 700px;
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
    margin-bottom: 2rem;

    .badge-icon {
      font-size: 1.25rem;
    }

    .badge-divider {
      color: #475569;
    }
  }

  .hero-title {
    font-size: 3.5rem;
    font-weight: 800;
    line-height: 1.2;
    margin: 0 0 1.5rem;

    .gradient-text {
      background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 50%, #a855f7 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }
  }

  .hero-description {
    font-size: 1.25rem;
    color: #94a3b8;
    line-height: 1.8;
    margin: 0 0 2rem;
  }

  .hero-actions {
    display: flex;
    gap: 1rem;
    margin-bottom: 3rem;
  }

  .hero-stats {
    display: flex;
    align-items: center;
    gap: 2rem;
    padding: 1.5rem 2rem;
    background: rgba(30, 41, 59, 0.5);
    border-radius: 1rem;
    border: 1px solid rgba(255, 255, 255, 0.1);

    .stat-item {
      text-align: center;

      .stat-value {
        display: block;
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
      }

      .stat-label {
        font-size: 0.875rem;
        color: #64748b;
      }
    }

    .stat-divider {
      width: 1px;
      height: 40px;
      background: rgba(255, 255, 255, 0.1);
    }
  }

  .hero-visual {
    position: absolute;
    right: 10%;
    top: 50%;
    transform: translateY(-50%);

    .visual-card {
      position: absolute;
      padding: 1rem 1.5rem;
      background: rgba(30, 41, 59, 0.8);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 1rem;
      display: flex;
      align-items: center;
      gap: 0.75rem;
      animation: floatCard 3s ease-in-out infinite;

      .card-icon {
        font-size: 1.5rem;
      }

      .card-text {
        font-weight: 600;
      }

      &.card-1 {
        top: -100px;
        right: 0;
        animation-delay: 0s;
      }

      &.card-2 {
        top: 0;
        right: -50px;
        animation-delay: 0.5s;
      }

      &.card-3 {
        top: 100px;
        right: 0;
        animation-delay: 1s;
      }
    }
  }
}

@keyframes floatCard {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

// Section 通用样式
.section-header {
  text-align: center;
  margin-bottom: 3rem;

  .section-title {
    font-size: 2.5rem;
    font-weight: 700;
    margin: 0 0 0.5rem;
    background: linear-gradient(135deg, #3b82f6, #8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .section-subtitle {
    font-size: 1.125rem;
    color: #94a3b8;
    margin: 0;
  }
}

// 功能亮点
.features-section {
  position: relative;
  z-index: 1;
  padding: 6rem 2rem;
  max-width: 1400px;
  margin: 0 auto;

  .features-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1.5rem;

    @media (max-width: 1024px) {
      grid-template-columns: repeat(2, 1fr);
    }

    @media (max-width: 640px) {
      grid-template-columns: 1fr;
    }
  }

  .feature-card {
    position: relative;
    padding: 2rem;
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 1rem;
    overflow: hidden;
    transition: all 0.3s ease;
    animation: fadeInUp 0.6s ease forwards;
    opacity: 0;

    &:hover {
      transform: translateY(-5px);
      border-color: rgba(59, 130, 246, 0.5);
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
    }

    .feature-icon {
      font-size: 3rem;
      margin-bottom: 1rem;
    }

    .feature-title {
      font-size: 1.25rem;
      font-weight: 600;
      margin: 0 0 0.5rem;
    }

    .feature-description {
      font-size: 0.875rem;
      color: #94a3b8;
      line-height: 1.6;
      margin: 0;
    }

    .feature-gradient {
      position: absolute;
      bottom: 0;
      left: 0;
      right: 0;
      height: 3px;
      background: linear-gradient(90deg, var(--tw-gradient-from), var(--tw-gradient-to));
    }
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

// 目标公司
.companies-section {
  position: relative;
  z-index: 1;
  padding: 6rem 2rem;
  background: rgba(15, 23, 42, 0.5);

  .companies-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    max-width: 1200px;
    margin: 0 auto;

    @media (max-width: 1024px) {
      grid-template-columns: repeat(3, 1fr);
    }

    @media (max-width: 640px) {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  .company-card {
    padding: 1.5rem;
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 0.75rem;
    text-align: center;
    transition: all 0.3s ease;
    animation: fadeInUp 0.6s ease forwards;
    opacity: 0;

    &:hover {
      transform: translateY(-3px);
      border-color: rgba(59, 130, 246, 0.5);
    }

    .company-category {
      font-size: 0.75rem;
      color: #64748b;
      margin-bottom: 0.5rem;
    }

    .company-name {
      font-size: 1rem;
      font-weight: 600;
      margin-bottom: 0.25rem;
    }

    .company-code {
      font-size: 0.75rem;
      color: #8b5cf6;
    }
  }
}

// 角色视角
.roles-section {
  position: relative;
  z-index: 1;
  padding: 6rem 2rem;
  max-width: 1400px;
  margin: 0 auto;

  .roles-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1.5rem;

    @media (max-width: 1024px) {
      grid-template-columns: repeat(2, 1fr);
    }

    @media (max-width: 640px) {
      grid-template-columns: 1fr;
    }
  }

  .role-card {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 1rem;
    overflow: hidden;
    transition: all 0.3s ease;
    animation: fadeInUp 0.6s ease forwards;
    opacity: 0;

    &:hover {
      transform: translateY(-5px);
      border-color: rgba(59, 130, 246, 0.5);
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
    }

    .role-header {
      padding: 2rem;
      display: flex;
      align-items: center;
      justify-content: center;
      color: white;

      &.from-blue-500 { background: linear-gradient(135deg, #3b82f6, #6366f1); }
      &.from-emerald-500 { background: linear-gradient(135deg, #10b981, #14b8a6); }
      &.from-orange-500 { background: linear-gradient(135deg, #f97316, #f59e0b); }
      &.from-purple-500 { background: linear-gradient(135deg, #8b5cf6, #a855f7); }
    }

    .role-content {
      padding: 1.5rem;

      .role-title {
        font-size: 1.25rem;
        font-weight: 600;
        margin: 0 0 0.25rem;
      }

      .role-subtitle {
        font-size: 0.875rem;
        color: #8b5cf6;
        margin: 0 0 0.75rem;
      }

      .role-description {
        font-size: 0.875rem;
        color: #94a3b8;
        line-height: 1.6;
        margin: 0 0 1rem;
      }

      .role-features {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;

        .feature-tag {
          font-size: 0.75rem;
          padding: 0.25rem 0.5rem;
          background: rgba(59, 130, 246, 0.1);
          border: 1px solid rgba(59, 130, 246, 0.3);
          border-radius: 0.25rem;
          color: #60a5fa;
        }
      }
    }
  }
}

// 技术栈
.tech-section {
  position: relative;
  z-index: 1;
  padding: 6rem 2rem;
  background: rgba(15, 23, 42, 0.5);

  .tech-grid {
    display: flex;
    justify-content: center;
    gap: 2rem;
    flex-wrap: wrap;
    max-width: 800px;
    margin: 0 auto;
  }

  .tech-item {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.75rem 1.5rem;
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 0.5rem;
    transition: all 0.3s ease;

    &:hover {
      transform: translateY(-2px);
      border-color: rgba(59, 130, 246, 0.5);
    }

    .tech-icon {
      font-size: 1.5rem;
    }

    .tech-name {
      font-weight: 500;
    }
  }
}

// CTA Section
.cta-section {
  position: relative;
  z-index: 1;
  padding: 6rem 2rem;
  text-align: center;

  .cta-content {
    max-width: 600px;
    margin: 0 auto;
    padding: 3rem;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(139, 92, 246, 0.1));
    border: 1px solid rgba(59, 130, 246, 0.3);
    border-radius: 1rem;

    .cta-title {
      font-size: 2rem;
      font-weight: 700;
      margin: 0 0 0.5rem;
      background: linear-gradient(135deg, #3b82f6, #8b5cf6);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .cta-description {
      font-size: 1.125rem;
      color: #94a3b8;
      margin: 0 0 2rem;
    }
  }
}

// 页脚
.footer {
  position: relative;
  z-index: 1;
  padding: 2rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);

  .footer-content {
    max-width: 1400px;
    margin: 0 auto;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
  }

  .footer-info {
    display: flex;
    align-items: center;
    gap: 1rem;

    .footer-brand {
      display: flex;
      align-items: center;
      gap: 0.5rem;
      font-weight: 600;
    }

    .footer-copyright {
      font-size: 0.875rem;
      color: #64748b;
      margin: 0;
    }
  }

  .footer-links {
    font-size: 0.875rem;
    color: #64748b;
  }
}
</style>
