import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { CompanyInfo, CompanyType } from '@/api/types'

/**
 * 公司状态管理
 */
export const useCompanyStore = defineStore('company', () => {
  // 所有支持的公司
  const companies = ref<CompanyInfo[]>([
    { stock_code: 'sh600054', company_name: '黄山旅游', company_type: '景点旅游' },
    { stock_code: 'sz000888', company_name: '峨眉山A', company_type: '景点旅游' },
    { stock_code: 'sz002059', company_name: '云南旅游', company_type: '景点旅游' },
    { stock_code: 'sh600138', company_name: '中青旅', company_type: '旅行社' },
    { stock_code: 'sh601888', company_name: '中国中免', company_type: '旅行社' },
    { stock_code: 'sz300144', company_name: '宋城演艺', company_type: '文化娱乐' },
    { stock_code: 'sz000069', company_name: '华侨城A', company_type: '文化娱乐' },
    { stock_code: 'sh600754', company_name: '锦江酒店', company_type: '酒店餐饮' }
  ])

  // 当前选中的公司
  const selectedCompany = ref<CompanyInfo | null>(null)

  // 按类型分组公司
  const companiesByType = computed(() => {
    const grouped: Record<CompanyType, CompanyInfo[]> = {
      '景点旅游': [],
      '旅行社': [],
      '文化娱乐': [],
      '酒店餐饮': []
    }
    companies.value.forEach(company => {
      grouped[company.company_type].push(company)
    })
    return grouped
  })

  // 根据股票代码获取公司信息
  const getCompanyByCode = (stockCode: string) => {
    return companies.value.find(c => c.stock_code === stockCode)
  }

  // 设置选中的公司
  const setSelectedCompany = (company: CompanyInfo | string) => {
    if (typeof company === 'string') {
      selectedCompany.value = getCompanyByCode(company)
    } else {
      selectedCompany.value = company
    }
  }

  // 清除选中的公司
  const clearSelectedCompany = () => {
    selectedCompany.value = null
  }

  return {
    companies,
    selectedCompany,
    companiesByType,
    getCompanyByCode,
    setSelectedCompany,
    clearSelectedCompany
  }
})
