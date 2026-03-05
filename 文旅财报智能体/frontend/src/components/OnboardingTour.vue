<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch, nextTick } from 'vue'
import { ElButton, ElCard } from 'element-plus'
import { Close, ArrowLeft, ArrowRight } from '@element-plus/icons-vue'
import { useOnboardingStore } from '@/stores/onboarding'

const onboardingStore = useOnboardingStore()

// 当前步骤数据
const currentStepData = computed(() => {
  return onboardingStore.tourSteps[onboardingStore.currentStep]
})

// 目标元素位置
const targetRect = ref<DOMRect | null>(null)

// 更新目标位置
const updateTargetPosition = async () => {
  await nextTick()
  const step = currentStepData.value
  if (step) {
    const target = document.querySelector(step.target)
    if (target) {
      targetRect.value = target.getBoundingClientRect()
      // 滚动到目标元素
      target.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }
}

// 计算提示框位置（智能定位，避免遮挡）
const tooltipStyle = computed(() => {
  if (!targetRect.value) return {}

  const step = currentStepData.value
  if (!step) return {}

  const rect = targetRect.value
  const tooltipWidth = 360
  const tooltipHeight = 200
  const gap = 16
  const viewportWidth = window.innerWidth
  const viewportHeight = window.innerHeight

  let top = 0
  let left = 0
  let placement = step.placement

  // 智能选择最佳位置，避免遮挡
  const spaceTop = rect.top
  const spaceBottom = viewportHeight - rect.bottom
  const spaceLeft = rect.left
  const spaceRight = viewportWidth - rect.right

  // 如果指定位置空间不够，自动切换
  if (placement === 'bottom' && spaceBottom < tooltipHeight + gap) {
    if (spaceTop > spaceBottom) placement = 'top'
  }
  if (placement === 'top' && spaceTop < tooltipHeight + gap) {
    if (spaceBottom > spaceTop) placement = 'bottom'
  }
  if (placement === 'right' && spaceRight < tooltipWidth + gap) {
    if (spaceLeft > spaceRight) placement = 'left'
  }
  if (placement === 'left' && spaceLeft < tooltipWidth + gap) {
    if (spaceRight > spaceLeft) placement = 'right'
  }

  switch (placement) {
    case 'top':
      top = rect.top - tooltipHeight - gap
      left = rect.left + rect.width / 2 - tooltipWidth / 2
      break
    case 'bottom':
      top = rect.bottom + gap
      left = rect.left + rect.width / 2 - tooltipWidth / 2
      break
    case 'left':
      top = rect.top + rect.height / 2 - tooltipHeight / 2
      left = rect.left - tooltipWidth - gap
      break
    case 'right':
      top = rect.top + rect.height / 2 - tooltipHeight / 2
      left = rect.right + gap
      break
  }

  // 边界检测
  left = Math.max(20, Math.min(left, viewportWidth - tooltipWidth - 20))
  top = Math.max(20, Math.min(top, viewportHeight - tooltipHeight - 20))

  return {
    top: `${top}px`,
    left: `${left}px`,
    width: `${tooltipWidth}px`
  }
})

// 高亮框样式
const highlightStyle = computed(() => {
  if (!targetRect.value) return {}

  const rect = targetRect.value
  const padding = 12

  return {
    top: `${rect.top - padding}px`,
    left: `${rect.left - padding}px`,
    width: `${rect.width + padding * 2}px`,
    height: `${rect.height + padding * 2}px`
  }
})

// 监听步骤变化
watch(() => onboardingStore.currentStep, updateTargetPosition)
watch(() => onboardingStore.isTourActive, async (active) => {
  if (active) {
    await nextTick()
    setTimeout(updateTargetPosition, 100)
  }
})

// 窗口resize时更新位置
const handleResize = () => {
  if (onboardingStore.isTourActive) {
    updateTargetPosition()
  }
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})

// 下一步
const handleNext = () => {
  onboardingStore.nextStep()
}

// 上一步
const handlePrev = () => {
  onboardingStore.prevStep()
}

// 跳过
const handleSkip = () => {
  onboardingStore.skipTour()
}

// 进度百分比
const progressPercent = computed(() => {
  return ((onboardingStore.currentStep + 1) / onboardingStore.tourSteps.length) * 100
})
</script>

<template>
  <Teleport to="body">
    <Transition name="fade">
      <div v-if="onboardingStore.isTourActive" class="onboarding-overlay">
        <!-- 遮罩层 -->
        <div class="overlay-mask"></div>

        <!-- 高亮框（带闪烁效果） -->
        <div class="highlight-box" :style="highlightStyle">
          <div class="highlight-pulse"></div>
        </div>

        <!-- 引导弹窗 -->
        <el-card class="tooltip-card" :style="tooltipStyle" shadow="always">
          <div class="tooltip-content">
            <!-- 顶部栏：步骤指示器 + 关闭按钮 -->
            <div class="tooltip-header">
              <div class="step-badge">
                步骤 {{ onboardingStore.currentStep + 1 }} / {{ onboardingStore.tourSteps.length }}
              </div>
              <el-button
                class="close-btn"
                type="info"
                :icon="Close"
                circle
                size="small"
                @click="handleSkip"
              />
            </div>

            <!-- 标题 -->
            <h3 class="tooltip-title">{{ currentStepData?.title }}</h3>

            <!-- 内容 -->
            <p class="tooltip-text">{{ currentStepData?.content }}</p>

            <!-- 进度条 -->
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: `${progressPercent}%` }"></div>
            </div>

            <!-- 操作按钮 -->
            <div class="tooltip-actions">
              <el-button @click="handleSkip" size="default">
                跳过引导
              </el-button>
              <div class="nav-buttons">
                <el-button
                  v-if="onboardingStore.currentStep > 0"
                  @click="handlePrev"
                  size="default"
                >
                  <el-icon><ArrowLeft /></el-icon>
                  上一步
                </el-button>
                <el-button
                  type="primary"
                  @click="handleNext"
                  size="default"
                >
                  {{ onboardingStore.currentStep === onboardingStore.tourSteps.length - 1 ? '完成' : '下一步' }}
                  <el-icon v-if="onboardingStore.currentStep < onboardingStore.tourSteps.length - 1"><ArrowRight /></el-icon>
                </el-button>
              </div>
            </div>
          </div>
        </el-card>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped lang="scss">
.onboarding-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
  pointer-events: none;

  .overlay-mask {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.6);
    pointer-events: auto;
  }

  // 高亮框（带脉冲闪烁效果）
  .highlight-box {
    position: absolute;
    border-radius: 12px;
    pointer-events: none;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    z-index: 1;
    overflow: visible;

    // 脉冲效果层
    .highlight-pulse {
      position: absolute;
      inset: -4px;
      border-radius: 16px;
      border: 3px solid rgba(102, 126, 234, 0.8);
      animation: pulse 1.5s ease-in-out infinite;
    }
  }

  @keyframes pulse {
    0%, 100% {
      opacity: 1;
      transform: scale(1);
      box-shadow: 0 0 0 0 rgba(102, 126, 234, 0.6);
    }
    50% {
      opacity: 0.7;
      transform: scale(1.02);
      box-shadow: 0 0 20px 8px rgba(102, 126, 234, 0.3);
    }
  }

  .tooltip-card {
    position: absolute;
    border-radius: 16px;
    border: none;
    pointer-events: auto;
    z-index: 2;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    overflow: visible;

    :deep(.el-card__body) {
      padding: 24px;
    }

    .tooltip-content {
      position: relative;

      .tooltip-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;

        .step-badge {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: #ffffff;
          font-size: 13px;
          font-weight: 600;
          padding: 6px 14px;
          border-radius: 20px;
        }

        .close-btn {
          opacity: 0.6;

          &:hover {
            opacity: 1;
          }
        }
      }

      .tooltip-title {
        font-size: 20px;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 12px 0;
        line-height: 1.3;
      }

      .tooltip-text {
        font-size: 15px;
        color: var(--text-secondary);
        line-height: 1.7;
        margin: 0 0 20px 0;
      }

      .progress-bar {
        height: 4px;
        background: #e4e7ed;
        border-radius: 2px;
        margin-bottom: 20px;
        overflow: hidden;

        .progress-fill {
          height: 100%;
          background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
          transition: width 0.4s ease;
          border-radius: 2px;
        }
      }

      .tooltip-actions {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;

        .nav-buttons {
          display: flex;
          gap: 10px;
        }
      }
    }
  }
}

// 过渡动画
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

// 响应式
@media (max-width: 768px) {
  .onboarding-overlay {
    .tooltip-card {
      :deep(.el-card__body) {
        padding: 20px;
      }

      .tooltip-content {
        .tooltip-title {
          font-size: 18px;
        }

        .tooltip-text {
          font-size: 14px;
        }
      }
    }
  }
}
</style>
