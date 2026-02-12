<template>
  <div class="gold-chart-container">
    <div class="chart-header">
      <h2 class="chart-title">{{ $t('message.priceChart') }}</h2>
      <div class="period-switch">
        <button
          :class="['period-btn', { active: currentPeriod === '1h' }]"
          @click="switchPeriod('1h')"
        >
          1H
        </button>
        <button
          :class="['period-btn', { active: currentPeriod === '1d' }]"
          @click="switchPeriod('1d')"
        >
          1D
        </button>
      </div>
    </div>
    <div ref="chartRef" class="chart-content"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import { useI18n } from 'vue-i18n'
import { API_ENDPOINTS } from '../config/api'

const { locale } = useI18n()
const chartRef = ref<HTMLDivElement>()
let chartInstance: echarts.ECharts | null = null
const currentPeriod = ref('1h')
const chartData = ref<{ timestamp: string; price: number }[]>([])
const indicatorsData = ref<{
  MA5: { ma: number | null }[]
  MA10: { ma: number | null }[]
}>({ MA5: [], MA10: [] })
const loading = ref(false)

const fetchChartData = async (period: string) => {
  loading.value = true
  try {
    const [chartResponse, indicatorsResponse] = await Promise.all([
      fetch(API_ENDPOINTS.gold.chart(period)),
      fetch(API_ENDPOINTS.indicators.calculate(period))
    ])
    
    if (!chartResponse.ok || !indicatorsResponse.ok) {
      throw new Error('Failed to fetch data')
    }
    
    const chartResult = await chartResponse.json()
    const indicatorsResult = await indicatorsResponse.json()
    
    if (chartResult.data && Array.isArray(chartResult.data)) {
      let data = chartResult.data
      
      if (period === '1h' && data.length > 24) {
        data = data.slice(-24)
      }
      
      chartData.value = data
    }
    
    if (indicatorsResult.data) {
      let ma5 = indicatorsResult.data.MA5 || []
      let ma10 = indicatorsResult.data.MA10 || []
      
      if (period === '1h') {
        if (ma5.length > 24) {
          ma5 = ma5.slice(-24)
        }
        if (ma10.length > 24) {
          ma10 = ma10.slice(-24)
        }
      }
      
      indicatorsData.value = {
        MA5: ma5,
        MA10: ma10
      }
    }
    
    updateChart()
  } catch (error) {
    console.error('Error fetching chart data:', error)
  } finally {
    loading.value = false
  }
}

const switchPeriod = (period: string) => {
  if (currentPeriod.value !== period) {
    currentPeriod.value = period
    fetchChartData(period)
  }
}

const updateChart = () => {
  if (!chartInstance || !chartData.value.length) return

  const timestamps = chartData.value.map(item => {
    const date = new Date(item.timestamp)
    if (currentPeriod.value === '1h') {
      return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
    } else {
      return `${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
    }
  })
  
  const prices = chartData.value.map(item => item.price)
  
  const ma5Data = indicatorsData.value.MA5.map(item => item.ma)
  const ma10Data = indicatorsData.value.MA10.map(item => item.ma)
  
  const xAxisFormatter = (value: string, index: number) => {
    const date = new Date(chartData.value[index].timestamp)
    if (currentPeriod.value === '1h') {
      const hours = String(date.getHours()).padStart(2, '0')
      const minutes = String(date.getMinutes()).padStart(2, '0')
      
      if (index === 0) {
        return `${date.getMonth() + 1}/${date.getDate()} ${hours}:${minutes}`
      }
      
      const prevDate = new Date(chartData.value[index - 1].timestamp)
      const isDifferentDay = date.getDate() !== prevDate.getDate() || 
                            date.getMonth() !== prevDate.getMonth() || 
                            date.getFullYear() !== prevDate.getFullYear()
      
      if (isDifferentDay) {
        return `${date.getMonth() + 1}/${date.getDate()} ${hours}:${minutes}`
      }
      
      return `${hours}:${minutes}`
    } else {
      const month = String(date.getMonth() + 1).padStart(2, '0')
      const day = String(date.getDate()).padStart(2, '0')
      
      if (index === 0) {
        return `${date.getFullYear()}-${month}-${day}`
      }
      
      const prevDate = new Date(chartData.value[index - 1].timestamp)
      const isDifferentYear = date.getFullYear() !== prevDate.getFullYear()
      
      if (isDifferentYear) {
        return `${date.getFullYear()}-${month}-${day}`
      }
      
      return `${month}-${day}`
    }
  }
  
  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const dataIndex = params[0].dataIndex
          const currentPrice = prices[dataIndex]
          const prevPrice = dataIndex > 0 ? prices[dataIndex - 1] : currentPrice
          const change = currentPrice - prevPrice
          const changePercent = ((change / prevPrice) * 100).toFixed(2)
          const changeSign = change >= 0 ? '+' : ''
          
          const date = new Date(chartData.value[dataIndex].timestamp)
          const year = date.getFullYear()
          const month = String(date.getMonth() + 1).padStart(2, '0')
          const day = String(date.getDate()).padStart(2, '0')
          const hours = String(date.getHours()).padStart(2, '0')
          const minutes = String(date.getMinutes()).padStart(2, '0')
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom: 4px; color: #86909C;">${year}-${month}-${day} ${hours}:${minutes}</div>
              <div style="font-size: 14px; font-weight: 600;">${currentPrice.toFixed(2)}</div>
              <div style="font-size: 12px; color: ${change >= 0 ? '#00B42A' : '#F53F3F'};">
                ${changeSign}${change.toFixed(2)} (${changeSign}${changePercent}%)
              </div>
          `
          
          params.forEach((param: any) => {
            if (param.seriesName && (param.seriesName.includes('MA5') || param.seriesName.includes('MA10'))) {
              const maValue = param.value !== null && param.value !== undefined ? param.value.toFixed(2) : 'N/A'
              tooltipHtml += `
                <div style="font-size: 12px; margin-top: 4px;">
                  <span style="color: ${param.color};">●</span>
                  ${param.seriesName}: ${maValue}
                </div>
              `
            }
          })
          
          tooltipHtml += '</div>'
          return tooltipHtml
        }
        return ''
      },
      backgroundColor: 'rgba(255,255,255,0.95)',
      borderColor: '#E5E8EB',
      borderWidth: 1,
      borderRadius: 4,
      padding: [8, 12],
      textStyle: {
        color: '#1D2129'
      }
    },
    legend: {
      data: [
        locale.value === 'zh' ? '黄金价格' : 'Gold Price',
        'MA5',
        'MA10'
      ],
      top: 0,
      left: 'center',
      textStyle: {
        color: '#4E5969',
        fontSize: 12
      }
    },
    grid: {
      left: '8%',
      right: '4%',
      top: '12%',
      bottom: '12%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: timestamps,
      boundaryGap: false,
      axisLine: {
        lineStyle: {
          color: '#E5E8EB'
        }
      },
      axisLabel: {
        color: '#86909C',
        fontSize: 12,
        formatter: xAxisFormatter
      },
      axisTick: {
        show: false
      }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLine: {
        show: false
      },
      axisLabel: {
        color: '#86909C',
        fontSize: 12,
        formatter: (value: number) => value.toFixed(2)
      },
      splitLine: {
        lineStyle: {
          color: '#E5E8EB',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: locale.value === 'zh' ? '黄金价格' : 'Gold Price',
        type: 'line',
        data: prices,
        smooth: true,
        symbol: 'none',
        lineStyle: {
          width: 2,
          color: '#165DFF'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: 'rgba(22, 93, 255, 0.2)'
              },
              {
                offset: 1,
                color: 'rgba(22, 93, 255, 0)'
              }
            ]
          }
        }
      },
      {
        name: 'MA5',
        type: 'line',
        data: ma5Data,
        smooth: true,
        symbol: 'none',
        lineStyle: {
          width: 1.5,
          color: '#F7BA1E'
        }
      },
      {
        name: 'MA10',
        type: 'line',
        data: ma10Data,
        smooth: true,
        symbol: 'none',
        lineStyle: {
          width: 1.5,
          color: '#00B42A'
        }
      }
    ]
  }

  chartInstance.setOption(option)
}

const initChart = () => {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value)
  fetchChartData(currentPeriod.value)
}

const handleResize = () => {
  chartInstance?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chartInstance?.dispose()
})

watch(locale, () => {
  fetchChartData(currentPeriod.value)
})
</script>

<style scoped>
.gold-chart-container {
  background-color: #FFFFFF;
  border: 1px solid #E5E8EB;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  transition: all 0.3s ease;
  overflow: hidden;
}

.gold-chart-container:hover {
  background-color: #F5F7FA;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 12px;
}

.chart-title {
  font-size: 18px;
  font-weight: 600;
  color: #1D2129;
  margin: 0;
  word-wrap: break-word;
  flex: 1;
  min-width: 0;
}

.period-switch {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.period-btn {
  padding: 6px 16px;
  border: 1px solid #E5E8EB;
  background-color: #FFFFFF;
  color: #4E5969;
  border-radius: 4px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.period-btn:hover {
  border-color: #165DFF;
  color: #165DFF;
}

.period-btn.active {
  background-color: #165DFF;
  color: #FFFFFF;
  border-color: #165DFF;
}

.chart-content {
  width: 100%;
  height: 400px;
}

@media (max-width: 768px) {
  .gold-chart-container {
    padding: 16px;
  }

  .chart-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  .chart-title {
    font-size: 16px;
  }
  
  .chart-content {
    height: 300px;
  }
}

@media (max-width: 480px) {
  .gold-chart-container {
    padding: 12px;
  }

  .chart-title {
    font-size: 14px;
  }

  .period-btn {
    padding: 4px 12px;
    font-size: 12px;
  }
  
  .chart-content {
    height: 250px;
  }
}
</style>
