<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { UserFilled, Lock, DataAnalysis, ArrowLeft } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// 表单数据
const loginForm = ref({
  username: '',
  password: ''
})

// 测试账号列表
const testAccounts = [
  { role: '投资者', username: 'investor', password: 'investor123', icon: '📊' },
  { role: '企业管理者', username: 'enterprise', password: 'enterprise123', icon: '🏢' },
  { role: '监管机构', username: 'regulator', password: 'regulator123', icon: '🏛️' },
  { role: '开发者', username: 'developer', password: 'developer123', icon: '💻' }
]

// 快速填充账号
const fillAccount = (username: string, password: string) => {
  loginForm.value.username = username
  loginForm.value.password = password
}

// 处理登录
const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.warning('请输入账号和密码')
    return
  }

  const success = await authStore.login(loginForm.value.username, loginForm.value.password)

  if (success) {
    ElMessage.success(`欢迎回来，${authStore.roleName}！`)
    const defaultRoute = authStore.getDefaultRoute()
    router.push(defaultRoute)
  } else {
    ElMessage.error(authStore.error || '登录失败，请检查账号密码')
  }
}

// 返回首页
const goBack = () => {
  router.push('/')
}
</script>

<template>
  <div class="login-page">
    <!-- 动态背景 -->
    <div class="animated-bg">
      <div class="bg-blob blob-1"></div>
      <div class="bg-blob blob-2"></div>
    </div>

    <!-- 返回按钮 -->
    <button class="back-btn" @click="goBack">
      <el-icon><ArrowLeft /></el-icon>
      <span>返回</span>
    </button>

    <!-- 登录卡片 -->
    <div class="login-card">
      <!-- Logo -->
      <div class="login-header">
        <div class="logo-icon">
          <el-icon :size="36" color="#409eff"><DataAnalysis /></el-icon>
        </div>
        <h1 class="login-title">文旅财报智能体</h1>
        <p class="login-subtitle">登录以开始分析</p>
      </div>

      <!-- 登录表单 -->
      <form class="login-form" @submit.prevent="handleLogin">
        <div class="input-group">
          <el-input
            v-model="loginForm.username"
            placeholder="账号"
            size="large"
            :prefix-icon="UserFilled"
            clearable
          />
        </div>

        <div class="input-group">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="密码"
            size="large"
            :prefix-icon="Lock"
            show-password
            @keyup.enter="handleLogin"
          />
        </div>

        <el-button
          type="primary"
          size="large"
          class="login-btn"
          :loading="authStore.loading"
          @click="handleLogin"
        >
          {{ authStore.loading ? '登录中...' : '登 录' }}
        </el-button>
      </form>

      <!-- 测试账号 -->
      <div class="test-accounts">
        <div class="test-accounts-title">
          <span>🧪</span>
          <span>测试账号（点击快速填充）</span>
        </div>
        <div class="account-list">
          <div
            v-for="account in testAccounts"
            :key="account.username"
            class="account-item"
            @click="fillAccount(account.username, account.password)"
          >
            <span class="account-icon">{{ account.icon }}</span>
            <span class="account-role">{{ account.role }}</span>
            <span class="account-info">{{ account.username }} / {{ account.password }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
  position: relative;
  overflow: hidden;
}

// 动态背景
.animated-bg {
  position: fixed;
  inset: 0;
  z-index: 0;

  .bg-blob {
    position: absolute;
    border-radius: 50%;
    filter: blur(100px);
    opacity: 0.25;
    animation: blob 20s ease-in-out infinite;
  }

  .blob-1 {
    width: 500px;
    height: 500px;
    background: linear-gradient(135deg, #3b82f6, #6366f1);
    top: -150px;
    right: -150px;
  }

  .blob-2 {
    width: 400px;
    height: 400px;
    background: linear-gradient(135deg, #8b5cf6, #a855f7);
    bottom: -100px;
    left: -100px;
    animation-delay: -10s;
  }
}

@keyframes blob {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(20px, -20px) scale(1.05); }
}

// 返回按钮
.back-btn {
  position: fixed;
  top: 1.5rem;
  left: 1.5rem;
  z-index: 100;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.625rem 1rem;
  background: rgba(30, 41, 59, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.5rem;
  color: #94a3b8;
  cursor: pointer;
  transition: all 0.3s ease;
  backdrop-filter: blur(8px);
  font-size: 0.875rem;

  &:hover {
    color: #fff;
    border-color: rgba(59, 130, 246, 0.5);
  }
}

// 登录卡片
.login-card {
  position: relative;
  z-index: 10;
  width: 100%;
  max-width: 420px;
  padding: 2.5rem;
  background: rgba(30, 41, 59, 0.85);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1.25rem;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
  margin: 1rem;
}

// Logo
.login-header {
  text-align: center;
  margin-bottom: 2rem;

  .logo-icon {
    width: 64px;
    height: 64px;
    margin: 0 auto 1rem;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(139, 92, 246, 0.1));
    border: 1px solid rgba(59, 130, 246, 0.3);
    border-radius: 1rem;
  }

  .login-title {
    font-size: 1.375rem;
    font-weight: 700;
    margin: 0 0 0.375rem;
    background: linear-gradient(135deg, #3b82f6, #8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .login-subtitle {
    font-size: 0.875rem;
    color: #64748b;
    margin: 0;
  }
}

// 表单
.login-form {
  .input-group {
    margin-bottom: 1.25rem;

    :deep(.el-input__wrapper) {
      background: rgba(15, 23, 42, 0.5);
      border: 1px solid rgba(255, 255, 255, 0.1);
      box-shadow: none;

      &:hover {
        border-color: rgba(59, 130, 246, 0.5);
      }

      &.is-focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
      }
    }

    :deep(.el-input__inner) {
      color: #e2e8f0;

      &::placeholder {
        color: #64748b;
      }
    }

    :deep(.el-input__prefix) {
      color: #64748b;
    }
  }

  .login-btn {
    width: 100%;
    height: 46px;
    font-size: 1rem;
    font-weight: 600;
    background: linear-gradient(135deg, #3b82f6, #6366f1);
    border: none;
    border-radius: 0.5rem;
    transition: all 0.3s ease;
    margin-top: 0.5rem;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 10px 20px rgba(59, 130, 246, 0.3);
    }

    &:active {
      transform: translateY(0);
    }
  }
}

// 测试账号列表
.test-accounts {
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);

  .test-accounts-title {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.8125rem;
    color: #94a3b8;
    margin-bottom: 0.75rem;
  }

  .account-list {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .account-item {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.625rem 0.75rem;
    background: rgba(15, 23, 42, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 0.5rem;
    cursor: pointer;
    transition: all 0.2s ease;

    &:hover {
      background: rgba(59, 130, 246, 0.1);
      border-color: rgba(59, 130, 246, 0.3);
    }

    .account-icon {
      font-size: 1rem;
    }

    .account-role {
      font-size: 0.8125rem;
      font-weight: 600;
      color: #e2e8f0;
      min-width: 70px;
    }

    .account-info {
      font-size: 0.75rem;
      color: #64748b;
      font-family: 'JetBrains Mono', monospace;
    }
  }
}

// 响应式
@media (max-width: 480px) {
  .login-card {
    padding: 2rem 1.5rem;
  }

  .login-header .login-title {
    font-size: 1.25rem;
  }
}
</style>
