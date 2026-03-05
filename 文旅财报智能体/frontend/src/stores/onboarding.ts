import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useOnboardingStore = defineStore('onboarding', () => {
  // 是否已完成引导
  const hasCompletedTour = ref(
    localStorage.getItem('investor-tour-completed') === 'true'
  )

  // 当前引导步骤 (0-4)
  const currentStep = ref(0)

  // 引导是否激活
  const isTourActive = ref(false)

  // 引导步骤配置
  const tourSteps = [
    {
      key: 'welcome',
      target: '.welcome-card',
      title: '欢迎来到投资者智能体',
      content: '这里可以帮助您分析8家文旅上市公司的财务状况，发现投资机会。',
      placement: 'bottom' as const
    },
    {
      key: 'stats',
      target: '.stats-row',
      title: '行业概览',
      content: '快速了解文旅行业的整体健康度、高增长企业数量等关键指标。',
      placement: 'bottom' as const
    },
    {
      key: 'company-cards',
      target: '.companies-section',
      title: '公司卡片',
      content: '每张卡片展示一家文旅企业的核心财务指标。健康度分数越高，财务状况越好。点击卡片可查看详细分析。',
      placement: 'top' as const
    },
    {
      key: 'compare',
      target: '.nav-item[href="/investor/comparison"]',
      title: '公司对比',
      content: '选择多家公司进行横向对比，快速发现优势和差异，AI会自动生成对比分析报告。',
      placement: 'right' as const
    },
    {
      key: 'chat',
      target: '.nav-item[href="/investor/chat"]',
      title: '智能问数',
      content: '用自然语言提问，AI为您解答财务数据相关问题。例如："黄山旅游的ROE是多少？"',
      placement: 'right' as const
    }
  ]

  // 开始引导
  const startTour = () => {
    currentStep.value = 0
    isTourActive.value = true
  }

  // 下一步
  const nextStep = () => {
    if (currentStep.value < tourSteps.length - 1) {
      currentStep.value++
    } else {
      completeTour()
    }
  }

  // 上一步
  const prevStep = () => {
    if (currentStep.value > 0) {
      currentStep.value--
    }
  }

  // 跳过引导
  const skipTour = () => {
    isTourActive.value = false
    completeTour()
  }

  // 完成引导
  const completeTour = () => {
    hasCompletedTour.value = true
    isTourActive.value = false
    localStorage.setItem('investor-tour-completed', 'true')
  }

  // 重置引导（用于测试或重新查看）
  const resetTour = () => {
    hasCompletedTour.value = false
    currentStep.value = 0
    isTourActive.value = false
    localStorage.removeItem('investor-tour-completed')
  }

  return {
    hasCompletedTour,
    currentStep,
    isTourActive,
    tourSteps,
    startTour,
    nextStep,
    prevStep,
    skipTour,
    completeTour,
    resetTour
  }
})
