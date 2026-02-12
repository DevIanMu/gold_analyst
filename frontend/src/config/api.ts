export const API_BASE_URL = 'http://localhost:8003'

export const API_ENDPOINTS = {
  gold: {
    overview: `${API_BASE_URL}/api/gold/overview`,
    chart: (period: string) => `${API_BASE_URL}/api/gold/chart?period=${period}`
  },
  indicators: {
    calculate: (period: string) => `${API_BASE_URL}/api/indicators/calculate?period=${period}`
  },
  ai: {
    technicalAnalysis: (lang: string) => `${API_BASE_URL}/api/technical-analysis/latest?lang=${lang}`,
    fundamentalAnalysis: (lang: string) => `${API_BASE_URL}/api/fundamental-analysis/latest?lang=${lang}`,
    capitalAnalysis: (lang: string) => `${API_BASE_URL}/api/ai/capital-analysis/latest?lang=${lang}`,
    review: (lang: string) => `${API_BASE_URL}/api/ai/review/latest?lang=${lang}`
  },
  macro: {
    dxy: (period: string, lang: string) => `${API_BASE_URL}/api/macro/dxy?period=${period}&lang=${lang}`,
    fedFundsRate: (lang: string) => `${API_BASE_URL}/api/macro/fed-funds-rate?lang=${lang}`,
    cpi: (lang: string) => `${API_BASE_URL}/api/macro/cpi?lang=${lang}`,
    nonfarmPayrolls: (lang: string) => `${API_BASE_URL}/api/macro/nonfarm-payrolls?lang=${lang}`,
    nonfarmPayrollsLatest: (lang: string) => `${API_BASE_URL}/api/macro/nonfarm-payrolls/latest?lang=${lang}`,
    dgs10: (lang: string) => `${API_BASE_URL}/api/macro/dgs10?lang=${lang}`,
    dfii10: (lang: string) => `${API_BASE_URL}/api/macro/dfii10?lang=${lang}`
  },
  capital: {
    gld: (limit: number, lang: string) => `${API_BASE_URL}/api/capital/gld?limit=${limit}&lang=${lang}`,
    iau: (limit: number, lang: string) => `${API_BASE_URL}/api/capital/iau?limit=${limit}&lang=${lang}`,
    cot: (limit: number, lang: string) => `${API_BASE_URL}/api/capital/cot?limit=${limit}&lang=${lang}`
  }
}
