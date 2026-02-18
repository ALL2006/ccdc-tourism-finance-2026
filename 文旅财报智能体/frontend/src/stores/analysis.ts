import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { FullAnalysisResponse, ComparisonResponse } from '@/api/types'

/**
 * 分析数据状态管理
 */
export const useAnalysisStore = defineStore('analysis', () => {
  // 当前公司分析结果
  const currentAnalysis = ref<FullAnalysisResponse | null>(null)

  // 对比分析结果
  const comparisonResult = ref<ComparisonResponse | null>(null)

  // 加载状态
  const loading = ref(false)

  // 错误信息
  const error = ref<string | null>(null)

  // 设置当前分析结果
  const setCurrentAnalysis = (data: FullAnalysisResponse | null) => {
    currentAnalysis.value = data
    error.value = null
  }

  // 设置对比结果
  const setComparisonResult = (data: ComparisonResponse | null) => {
    comparisonResult.value = data
    error.value = null
  }

  // 设置加载状态
  const setLoading = (status: boolean) => {
    loading.value = status
  }

  // 设置错误
  const setError = (message: string | null) => {
    error.value = message
  }

  // 清除所有数据
  const clearAll = () => {
    currentAnalysis.value = null
    comparisonResult.value = null
    error.value = null
  }

  return {
    currentAnalysis,
    comparisonResult,
    loading,
    error,
    setCurrentAnalysis,
    setComparisonResult,
    setLoading,
    setError,
    clearAll
  }
})
