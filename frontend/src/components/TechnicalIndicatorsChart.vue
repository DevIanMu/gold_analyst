<template>
  <div class="indicators-chart-container">
    <div class="chart-header">
      <h2 class="chart-title">{{ $t('message.technicalIndicators') }}</h2>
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
    <div class="charts-wrapper">
      <div ref="macdChartRef" class="chart-item"></div>
      <div ref="rsiChartRef" class="chart-item"></div>
      <div ref="kdjChartRef" class="chart-item"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import { useI18n } from 'vue-i18n'
import { API_ENDPOINTS } from '../config/api'

const { locale } = useI18n()
const macdChartRef = ref<HTMLDivElement>()
const rsiChartRef = ref<HTMLDivElement>()
const kdjChartRef = ref<HTMLDivElement>()
let macdChartInstance: echarts.ECharts | null = null
let rsiChartInstance: echarts.ECharts | null = null
let kdjChartInstance: echarts.ECharts | null = null
const currentPeriod = ref('1h')
const indicatorsData = ref<{
  timestamps: string[]
  MACD: { diff: number | null; dea: number | null; macd: number | null }[]
  RSI: { rsi: number | null }[]
  KDJ: { k: number | null; d: number | null; j: number | null }[]
}>({ timestamps: [], MACD: [], RSI: [], KDJ: [] })
const loading = ref(false)

const fetchIndicatorsData = async (period: string) => {
  loading.value = true
  try {
    const response = await fetch(API_ENDPOINTS.indicators.calculate(period))
    if (!response.ok) {
      throw new Error('Failed to fetch indicators data')
    }
    const result = await response.json()
    
    if (result.data) {
      indicatorsData.value = {
        timestamps: result.data.timestamps || [],
        MACD: result.data.MACD || [],
        RSI: result.data.RSI || [],
        KDJ: result.data.KDJ || []
      }
      updateCharts()
    }
  } catch (error) {
    console.error('Error fetching indicators data:', error)
  } finally {
    loading.value = false
  }
}

const switchPeriod = (period: string) => {
  if (currentPeriod.value !== period) {
    currentPeriod.value = period
    fetchIndicatorsData(period)
  }
}

const formatTimestamp = (timestamp: string) => {
  const date = new Date(timestamp)
  if (currentPeriod.value === '1h') {
    return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
  } else {
    return `${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
  }
}

const xAxisFormatter = (value: string, index: number) => {
  const date = new Date(indicatorsData.value.timestamps[index])
  if (currentPeriod.value === '1h') {
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    
    if (index === 0) {
      return `${date.getMonth() + 1}/${date.getDate()} ${hours}:${minutes}`
    }
    
    const prevDate = new Date(indicatorsData.value.timestamps[index - 1])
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
    
    const prevDate = new Date(indicatorsData.value.timestamps[index - 1])
    const isDifferentYear = date.getFullYear() !== prevDate.getFullYear()
    
    if (isDifferentYear) {
      return `${date.getFullYear()}-${month}-${day}`
    }
    
    return `${month}-${day}`
  }
}

const updateMacdChart = () => {
  if (!macdChartInstance || !indicatorsData.value.timestamps.length) return

  const timestamps = indicatorsData.value.timestamps.map(formatTimestamp)
  const diffData = indicatorsData.value.MACD.map(item => item.diff)
  const deaData = indicatorsData.value.MACD.map(item => item.dea)
  const macdData = indicatorsData.value.MACD.map(item => item.macd)

  const option: echarts.EChartsOption = {
    title: {
      text: 'MACD(12,26,9)',
      left: 10,
      top: 5,
      textStyle: {
        color: '#1D2129',
        fontSize: 14,
        fontWeight: 600
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const dataIndex = params[0].dataIndex
          let tooltipHtml = `<div style="padding: 8px;"><div style="margin-bottom: 4px; color: #86909C;">${params[0].axisValue}</div>`
          
          params.forEach((param: any) => {
            const value = param.value !== null && param.value !== undefined ? param.value.toFixed(2) : 'N/A'
            tooltipHtml += `
              <div style="font-size: 12px; margin-top: 4px;">
                <span style="color: ${param.color};">●</span>
                ${param.seriesName}: ${value}
              </div>
            `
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
      data: ['DIF', 'DEA', 'MACD'],
      top: 30,
      left: 'center',
      textStyle: {
        color: '#4E5969',
        fontSize: 12
      }
    },
    grid: {
      left: '8%',
      right: '4%',
      top: '25%',
      bottom: '15%',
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
        name: 'DIF',
        type: 'line',
        data: diffData,
        smooth: true,
        symbol: 'none',
        connectNulls: false,
        lineStyle: {
          width: 1.5,
          color: '#165DFF'
        }
      },
      {
        name: 'DEA',
        type: 'line',
        data: deaData,
        smooth: true,
        symbol: 'none',
        connectNulls: false,
        lineStyle: {
          width: 1.5,
          color: '#F7BA1E'
        }
      },
      {
        name: 'MACD',
        type: 'bar',
        data: macdData,
        connectNulls: false,
        itemStyle: {
          color: (params: any) => {
            return params.value >= 0 ? '#00B42A' : '#F53F3F'
          }
        }
      }
    ]
  }

  macdChartInstance.setOption(option)
}

const updateRsiChart = () => {
  if (!rsiChartInstance || !indicatorsData.value.timestamps.length) return

  const timestamps = indicatorsData.value.timestamps.map(formatTimestamp)
  const rsiData = indicatorsData.value.RSI.map(item => item.rsi)

  const option: echarts.EChartsOption = {
    title: {
      text: 'RSI(14)',
      left: 10,
      top: 5,
      textStyle: {
        color: '#1D2129',
        fontSize: 14,
        fontWeight: 600
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const dataIndex = params[0].dataIndex
          let tooltipHtml = `<div style="padding: 8px;"><div style="margin-bottom: 4px; color: #86909C;">${params[0].axisValue}</div>`
          
          params.forEach((param: any) => {
            const value = param.value !== null && param.value !== undefined ? param.value.toFixed(2) : 'N/A'
            tooltipHtml += `
              <div style="font-size: 12px; margin-top: 4px;">
                <span style="color: ${param.color};">●</span>
                ${param.seriesName}: ${value}
              </div>
            `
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
    grid: {
      left: '8%',
      right: '4%',
      top: '20%',
      bottom: '15%',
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
      min: 0,
      max: 100,
      axisLine: {
        show: false
      },
      axisLabel: {
        color: '#86909C',
        fontSize: 12,
        formatter: (value: number) => value.toFixed(0)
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
        name: 'RSI',
        type: 'line',
        data: rsiData,
        smooth: true,
        symbol: 'none',
        lineStyle: {
          width: 1.5,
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
      }
    ]
  }

  rsiChartInstance.setOption(option)
}

const updateKdjChart = () => {
  if (!kdjChartInstance || !indicatorsData.value.timestamps.length) return

  const timestamps = indicatorsData.value.timestamps.map(formatTimestamp)
  const kData = indicatorsData.value.KDJ.map(item => item.k)
  const dData = indicatorsData.value.KDJ.map(item => item.d)
  const jData = indicatorsData.value.KDJ.map(item => item.j)

  const option: echarts.EChartsOption = {
    title: {
      text: 'KDJ(9,3,3)',
      left: 10,
      top: 5,
      textStyle: {
        color: '#1D2129',
        fontSize: 14,
        fontWeight: 600
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const dataIndex = params[0].dataIndex
          let tooltipHtml = `<div style="padding: 8px;"><div style="margin-bottom: 4px; color: #86909C;">${params[0].axisValue}</div>`
          
          params.forEach((param: any) => {
            const value = param.value !== null && param.value !== undefined ? param.value.toFixed(2) : 'N/A'
            tooltipHtml += `
              <div style="font-size: 12px; margin-top: 4px;">
                <span style="color: ${param.color};">●</span>
                ${param.seriesName}: ${value}
              </div>
            `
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
      data: ['K', 'D', 'J'],
      top: 30,
      left: 'center',
      textStyle: {
        color: '#4E5969',
        fontSize: 12
      }
    },
    grid: {
      left: '8%',
      right: '4%',
      top: '25%',
      bottom: '15%',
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
      axisLine: {
        show: false
      },
      axisLabel: {
        color: '#86909C',
        fontSize: 12,
        formatter: (value: number) => value.toFixed(0)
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
        name: 'K',
        type: 'line',
        data: kData,
        smooth: true,
        symbol: 'none',
        lineStyle: {
          width: 1.5,
          color: '#165DFF'
        }
      },
      {
        name: 'D',
        type: 'line',
        data: dData,
        smooth: true,
        symbol: 'none',
        lineStyle: {
          width: 1.5,
          color: '#F7BA1E'
        }
      },
      {
        name: 'J',
        type: 'line',
        data: jData,
        smooth: true,
        symbol: 'none',
        lineStyle: {
          width: 1.5,
          color: '#00B42A'
        }
      }
    ]
  }

  kdjChartInstance.setOption(option)
}

const updateCharts = () => {
  updateMacdChart()
  updateRsiChart()
  updateKdjChart()
}

const initCharts = () => {
  if (!macdChartRef.value || !rsiChartRef.value || !kdjChartRef.value) return

  macdChartInstance = echarts.init(macdChartRef.value)
  rsiChartInstance = echarts.init(rsiChartRef.value)
  kdjChartInstance = echarts.init(kdjChartRef.value)
  
  fetchIndicatorsData(currentPeriod.value)
}

const handleResize = () => {
  macdChartInstance?.resize()
  rsiChartInstance?.resize()
  kdjChartInstance?.resize()
}

onMounted(() => {
  initCharts()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  macdChartInstance?.dispose()
  rsiChartInstance?.dispose()
  kdjChartInstance?.dispose()
})

watch(locale, () => {
  fetchIndicatorsData(currentPeriod.value)
})
</script>

<style scoped>
.indicators-chart-container {
  background-color: #FFFFFF;
  border: 1px solid #E5E8EB;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  transition: all 0.3s ease;
  overflow: hidden;
}

.indicators-chart-container:hover {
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

.charts-wrapper {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

.chart-item {
  width: 100%;
  height: 300px;
}

@media (max-width: 1024px) {
  .charts-wrapper {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .indicators-chart-container {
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
  
  .charts-wrapper {
    grid-template-columns: 1fr;
  }
  
  .chart-item {
    height: 250px;
  }
}

@media (max-width: 480px) {
  .indicators-chart-container {
    padding: 12px;
  }

  .chart-title {
    font-size: 14px;
  }

  .period-btn {
    padding: 4px 12px;
    font-size: 12px;
  }
  
  .chart-item {
    height: 200px;
  }
}
</style>
