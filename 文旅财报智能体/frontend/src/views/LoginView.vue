<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { UserFilled, Lock, DataAnalysis, ArrowLeft } from '@element-plus/icons-vue'
import { useAuthStore, ROLE_CONFIG, type UserRole } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// 表单数据
const loginForm = ref({
  username: '',
  password: ''
})

// 记住我
const rememberMe = ref(false)

// 表单验证
const formRef = ref()

const rules = {
  username: [
    { required: true, message: '请输入账号', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ]
}

// 角色预览数据
const rolePreview = computed(() => 
  Object.entries(ROLE_CONFIG).map(([key, config]) => ({
    key: key as UserRole,
    ...config
  }))
)

// 处理登录
const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.warning('请输入账号和密码')
    return
  }

  const success = await authStore.login(loginForm.value.username, loginForm.value.password)
  
  if (success) {
    ElMessage.success(`欢迎回来，${authStore.roleName}！`)
    
    // 跳转到对应角色的默认页面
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
      <div class="particles">
        <div v-for="i in 30" :key="i" class="particle" :style="{ 
          left: Math.random() * 100 + '%', 
          animationDelay: Math.random() * 5 + 's',
          animationDuration: (Math.random() * 3 + 4) + 's'
        }"></div>
      </div>
    </div>

    <!-- 返回按钮 -->
    <button class="back-btn" @click="goBack">
      <el-icon><ArrowLeft /></el-icon>
      <span>返回首页</span>
    </button>

    <!-- 登录卡片 -->
    <div class="login-container">
      <div class="login-card">
        <!-- Logo -->
        <div class="login-header">
          <div class="logo-icon">
            <el-icon :size="48" color="#409eff"><DataAnalysis /></el-icon>
          </div>
          <h1 class="login-title">文旅财报智能体</h1>
          <p class="login-subtitle">请登录以访问系统</p>
        </div>

        <!-- 登录表单 -->
        <el-form 
          ref="formRef"
          :model="loginForm"
          :rules="rules"
          class="login-form"
          @submit.prevent="handleLogin"
        >
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入账号"
              size="large"
              :prefix-icon="UserFilled"
              clearable
            />
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              :prefix-icon="Lock"
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>

          <div class="form-options">
            <el-checkbox v-model="rememberMe">记住我</el-checkbox>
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
        </el-form>

        <!-- 错误提示 -->
        <transition name="fade">
          <div v-if="authStore.error" class="error-message">
            <span>{{ authStore.error }}</span>
          </div>
        </transition>

        <!-- 角色说明 -->
        <div class="role-info">
          <h3 class="role-info-title">角色权限说明</h3>
          <div class="role-list">
            <div 
              v-for="role in rolePreview" 
              :key="role.key" 
              class="role-item"
            >
              <span class="role-name">{{ role.name }}</span>
              <span class="role-desc">{{ role.description }}</span>
            </div>
          </div>
        </div>

        <!-- 提示信息 -->
        <div class="login-tips">
          <p>💡 提示：不同角色拥有不同的功能权限</p>
          <p>请联系管理员获取账号密码</p>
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

// 返回按钮
.back-btn {
  position: fixed;
  top: 2rem;
  left: 2rem;
  z-index: 100;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  background: rgba(30, 41, 59, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.5rem;
  color: #94a3b8;
  cursor: pointer;
  transition: all 0.3s ease;
  backdrop-filter: blur(8px);

  &:hover {
    color: #fff;
    border-color: rgba(59, 130, 246, 0.5);
    background: rgba(30, 41, 59, 1);
  }

  span {
    font-size: 0.875rem;
  }
}

// 登录容器
.login-container {
  position: relative;
  z-index: 10;
  width: 100%;
  max-width: 420px;
  padding: 1rem;
}

// 登录卡片
.login-card {
  background: rgba(30, 41, 59, 0.8);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1.5rem;
  padding: 3rem 2.5rem;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
}

// Logo
.login-header {
  text-align: center;
  margin-bottom: 2rem;

  .logo-icon {
    width: 80px;
    height: 80px;
    margin: 0 auto 1rem;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(139, 92, 246, 0.1));
    border: 1px solid rgba(59, 130, 246, 0.3);
    border-radius: 1rem;
  }

  .login-title {
    font-size: 1.5rem;
    font-weight: 700;
    margin: 0 0 0.5rem;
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
  :deep(.el-form-item) {
    margin-bottom: 1.5rem;
  }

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

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;

  :deep(.el-checkbox__label) {
    color: #94a3b8;
    font-size: 0.875rem;
  }
}

.login-btn {
  width: 100%;
  height: 48px;
  font-size: 1rem;
  font-weight: 600;
  background: linear-gradient(135deg, #3b82f6, #6366f1);
  border: none;
  border-radius: 0.5rem;
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 20px rgba(59, 130, 246, 0.3);
  }

  &:active {
    transform: translateY(0);
  }
}

// 错误提示
.error-message {
  margin-top: 1rem;
  padding: 0.75rem 1rem;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 0.5rem;
  color: #f87171;
  font-size: 0.875rem;
  text-align: center;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

// 角色说明
.role-info {
  margin-top: 2rem;
  padding-top: 2rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);

  .role-info-title {
    font-size: 0.875rem;
    font-weight: 600;
    color: #94a3b8;
    margin: 0 0 1rem;
    text-align: center;
  }

  .role-list {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .role-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.5rem 0.75rem;
    background: rgba(15, 23, 42, 0.5);
    border-radius: 0.5rem;
    font-size: 0.8rem;

    .role-name {
      font-weight: 600;
      color: #60a5fa;
    }

    .role-desc {
      color: #64748b;
    }
  }
}

// 提示信息
.login-tips {
  margin-top: 1.5rem;
  text-align: center;

  p {
    font-size: 0.75rem;
    color: #64748b;
    margin: 0.25rem 0;
  }
}
</style>
