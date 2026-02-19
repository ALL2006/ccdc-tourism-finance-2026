// 文旅公司详细数据
// 包含每家公司的文旅特色、文化底蕴、服务领域等信息

export interface CompanyDetail {
  stock_code: string
  company_name_full: string    // 公司全称
  listing_date: string          // 上市日期
  established_date?: string     // 成立日期
  cultural_features: string[]   // 文化特色标签
  business_scope: string        // 主营业务范围
  industry_tag: string          // 行业标签
  company_highlight: string     // 公司亮点
  service_areas: string[]       // 服务领域
}

export const COMPANY_DETAILS: Record<string, CompanyDetail> = {
  'sh600054': {
    stock_code: 'sh600054',
    company_name_full: '黄山旅游发展股份有限公司',
    listing_date: '1996-11-22',
    established_date: '1990-12',
    cultural_features: ['世界文化遗产', '5A景区', '黄山风景区', '自然与文化双遗产'],
    business_scope: '景区门票、索道、酒店、旅行社、客运服务',
    industry_tag: '山地旅游',
    company_highlight: '中国山岳景区第一股',
    service_areas: ['山地旅游', '索道运营', '酒店服务', '旅行社服务']
  },
  'sz000888': {
    stock_code: 'sz000888',
    company_name_full: '峨眉山旅游股份有限公司',
    listing_date: '1997-10-21',
    established_date: '1997-03',
    cultural_features: ['世界文化遗产', '5A景区', '峨眉山', '佛教圣地'],
    business_scope: '景区门票、索道、酒店、温泉、茶叶',
    industry_tag: '山地旅游',
    company_highlight: '中国佛教文化名山代表',
    service_areas: ['山地旅游', '索道运营', '温泉服务', '禅修体验']
  },
  'sz002059': {
    stock_code: 'sz002059',
    company_name_full: '云南旅游股份有限公司',
    listing_date: '2006-08-10',
    established_date: '2000-11',
    cultural_features: ['5A景区', '世博园', '多元民族文化', '热带风光'],
    business_scope: '景区运营、旅游服务、酒店、演艺',
    industry_tag: '综合旅游',
    company_highlight: '云南旅游资源整合平台',
    service_areas: ['景区运营', '旅游演艺', '酒店服务', '民族文化旅游']
  },
  'sh600138': {
    stock_code: 'sh600138',
    company_name_full: '中青旅控股股份有限公司',
    listing_date: '1997-12-03',
    established_date: '1980-05',
    cultural_features: ['会展旅游', '商务旅游', '文旅科技', '乌镇古镇'],
    business_scope: '旅行社、会展服务、景区运营、酒店',
    industry_tag: '旅行社',
    company_highlight: '国内旅行社龙头企业',
    service_areas: ['出境旅游', '入境旅游', '会展服务', '景区运营']
  },
  'sh601888': {
    stock_code: 'sh601888',
    company_name_full: '中国旅游集团中免股份有限公司',
    listing_date: '2009-10-23',
    established_date: '1984-10',
    cultural_features: ['免税购物', '高端零售', '国际品牌', '旅游消费'],
    business_scope: '免税商品销售、机场免税店、市内免税店',
    industry_tag: '旅游零售',
    company_highlight: '全球最大旅游零售运营商',
    service_areas: ['免税购物', '机场零售', '市内免税', '线上商城']
  },
  'sz300144': {
    stock_code: 'sz300144',
    company_name_full: '宋城演艺发展股份有限公司',
    listing_date: '2010-12-09',
    established_date: '1994-05',
    cultural_features: ['主题公园', '演艺娱乐', '宋城千古情', '文化IP'],
    business_scope: '主题公园、文化演艺、旅游服务',
    industry_tag: '文化娱乐',
    company_highlight: '中国文化演艺第一股',
    service_areas: ['文化演艺', '主题公园', '旅游服务', 'IP开发']
  },
  'sz000069': {
    stock_code: 'sz000069',
    company_name_full: '深圳华侨城股份有限公司',
    listing_date: '1997-09-10',
    established_date: '1985-11',
    cultural_features: ['主题公园', '文化旅游', '欢乐谷', '文化创意产业'],
    business_scope: '主题公园、酒店、房地产、文化产业',
    industry_tag: '文化娱乐',
    company_highlight: '中国主题公园行业领导者',
    service_areas: ['主题公园', '酒店服务', '文化创意', '旅游地产']
  },
  'sh600754': {
    stock_code: 'sh600754',
    company_name_full: '锦江酒店股份有限公司',
    listing_date: '1994-09-28',
    established_date: '1987-03',
    cultural_features: ['高端酒店', '民族品牌', '全球布局', '酒店管理'],
    business_scope: '酒店运营、酒店管理、餐饮服务',
    industry_tag: '酒店餐饮',
    company_highlight: '中国酒店业第一品牌',
    service_areas: ['高端酒店', '经济型酒店', '酒店管理', '餐饮服务']
  }
}

// 获取公司详情的辅助函数
export function getCompanyDetail(stockCode: string): CompanyDetail | undefined {
  return COMPANY_DETAILS[stockCode]
}

// 获取所有公司的上市年份
export function getListingYear(stockCode: string): string | undefined {
  const detail = COMPANY_DETAILS[stockCode]
  return detail?.listing_date ? detail.listing_date.substring(0, 4) : undefined
}
