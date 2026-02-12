<template>
  <div class="capital-data-container">
    <div class="chart-header">
      <h2 class="chart-title">{{ $t('message.capitalFlow') }}</h2>
    </div>
    
    <div class="data-grid">
      <!-- GLD数据 -->
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.gldData') }}</h3>
          <div class="period-switch">
            <button
              :class="['period-btn', { active: gldTab === 'aum' }]"
              @click="switchGldTab('aum')"
            >
              {{ $t('message.aum') }}
            </button>
            <button
              :class="['period-btn', { active: gldTab === 'holdings' }]"
              @click="switchGldTab('holdings')"
            >
              {{ $t('message.goldHoldings') }}
            </button>
          </div>
        </div>
        <div ref="gldChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.aumChange') }}:</span>
            <span :class="['data-value', gldAumChange >= 0 ? 'positive' : 'negative']">
              {{ gldAumChange >= 0 ? '+' : '' }}{{ formatNumber(gldAumChange) }} USD
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.holdingsChange') }}:</span>
            <span :class="['data-value', gldHoldingsChange >= 0 ? 'positive' : 'negative']">
              {{ gldHoldingsChange >= 0 ? '+' : '' }}{{ formatNumber(gldHoldingsChange) }} oz
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.updateTime') }}:</span>
            <span class="data-value">{{ gldUpdateTime }}</span>
          </div>
        </div>
      </div>
      
      <!-- IAU数据 -->
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.iauData') }}</h3>
          <div class="period-switch">
            <button
              :class="['period-btn', { active: iauTab === 'aum' }]"
              @click="switchIauTab('aum')"
            >
              {{ $t('message.aum') }}
            </button>
            <button
              :class="['period-btn', { active: iauTab === 'shares' }]"
              @click="switchIauTab('shares')"
            >
              {{ $t('message.sharesOutstanding') }}
            </button>
          </div>
        </div>
        <div ref="iauChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.sharesChange') }}:</span>
            <span :class="['data-value', iauSharesChange >= 0 ? 'positive' : 'negative']">
              {{ iauSharesChange >= 0 ? '+' : '' }}{{ formatNumber(iauSharesChange) }}
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.aumChange') }}:</span>
            <span :class="['data-value', iauAumChange >= 0 ? 'positive' : 'negative']">
              {{ iauAumChange >= 0 ? '+' : '' }}{{ formatNumber(iauAumChange) }} USD
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.updateTime') }}:</span>
            <span class="data-value">{{ iauUpdateTime }}</span>
          </div>
        </div>
      </div>
      
      <!-- COT数据 -->
      <div class="data-card cot-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.cotReport') }}</h3>
          <div class="period-switch">
            <button
              :class="['period-btn', { active: cotTab === 'commercial' }]"
              @click="switchCotTab('commercial')"
            >
              {{ $t('message.commercial') }}
            </button>
            <button
              :class="['period-btn', { active: cotTab === 'largeSpeculators' }]"
              @click="switchCotTab('largeSpeculators')"
            >
              {{ $t('message.largeSpeculators') }}
            </button>
            <button
              :class="['period-btn', { active: cotTab === 'smallTraders' }]"
              @click="switchCotTab('smallTraders')"
            >
              {{ $t('message.smallTraders') }}
            </button>
            <button
              :class="['period-btn', { active: cotTab === 'openInterest' }]"
              @click="switchCotTab('openInterest')"
            >
              {{ $t('message.openInterest') }}
            </button>
          </div>
        </div>
        <div ref="cotChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.commercialNetChange') }}:</span>
            <span :class="['data-value', cotCommercialNetChange >= 0 ? 'positive' : 'negative']">
              {{ cotCommercialNetChange >= 0 ? '+' : '' }}{{ formatNumber(cotCommercialNetChange) }}
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.largeSpeculatorsNetChange') }}:</span>
            <span :class="['data-value', cotLargeSpeculatorsNetChange >= 0 ? 'positive' : 'negative']">
              {{ cotLargeSpeculatorsNetChange >= 0 ? '+' : '' }}{{ formatNumber(cotLargeSpeculatorsNetChange) }}
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.smallTradersNetChange') }}:</span>
            <span :class="['data-value', cotSmallTradersNetChange >= 0 ? 'positive' : 'negative']">
              {{ cotSmallTradersNetChange >= 0 ? '+' : '' }}{{ formatNumber(cotSmallTradersNetChange) }}
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.openInterestChange') }}:</span>
            <span :class="['data-value', cotOpenInterestChange >= 0 ? 'positive' : 'negative']">
              {{ cotOpenInterestChange >= 0 ? '+' : '' }}{{ formatNumber(cotOpenInterestChange) }}
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.updateTime') }}:</span>
            <span class="data-value">{{ cotUpdateTime }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import { useI18n } from 'vue-i18n'
import { API_ENDPOINTS } from '../config/api'

const { locale } = useI18n()

const gldChartRef = ref<HTMLDivElement>()
const iauChartRef = ref<HTMLDivElement>()
const cotChartRef = ref<HTMLDivElement>()

let gldChartInstance: echarts.ECharts | null = null
let iauChartInstance: echarts.ECharts | null = null
let cotChartInstance: echarts.ECharts | null = null

const gldTab = ref('aum')
const iauTab = ref('aum')
const cotTab = ref('commercial')

const gldData = ref<{ date: string; total_nav_value: number; total_nav_ounces: number }[]>([])
const iauData = ref<{ date: string; total_nav: number; shares_outstanding: number }[]>([])
const cotData = ref<{
  report_date: string;
  commercial_long: number;
  commercial_short: number;
  commercial_net: number;
  managed_money_long: number;
  managed_money_short: number;
  nonreportable_long: number;
  nonreportable_short: number;
  all_open_interest: number;
}[]>([])

const gldAumChange = ref(0)
const gldHoldingsChange = ref(0)
const gldUpdateTime = ref('')

const iauSharesChange = ref(0)
const iauAumChange = ref(0)
const iauUpdateTime = ref('')

const cotCommercialNetChange = ref(0)
const cotLargeSpeculatorsNetChange = ref(0)
const cotSmallTradersNetChange = ref(0)
const cotOpenInterestChange = ref(0)
const cotUpdateTime = ref('')

const formatNumber = (num: number) => {
  if (Math.abs(num) >= 1000000) {
    return (num / 1000000).toFixed(2) + 'M'
  } else if (Math.abs(num) >= 1000) {
    return (num / 1000).toFixed(2) + 'K'
  }
  return num.toFixed(2)
}

const formatTimestamp = (timestamp: string) => {
  const date = new Date(timestamp)
  return `${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

const fetchGldData = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.capital.gld(400, locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      gldData.value = result.data
      if (result.data.length >= 2) {
        const latest = result.data[0]
        const previous = result.data[1]
        
        gldAumChange.value = (latest.total_nav_value || 0) - (previous.total_nav_value || 0)
        gldHoldingsChange.value = (latest.total_nav_ounces || 0) - (previous.total_nav_ounces || 0)
        
        const timestamp = new Date(latest.date)
        gldUpdateTime.value = `${String(timestamp.getFullYear())}-${String(timestamp.getMonth() + 1).padStart(2, '0')}-${String(timestamp.getDate()).padStart(2, '0')}`
        
        updateGldChart()
      }
    }
  } catch (error) {
    console.error('Error fetching GLD data:', error)
  }
}

const fetchIauData = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.capital.iau(400, locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      iauData.value = result.data
      if (result.data.length >= 2) {
        const latest = result.data[0]
        const previous = result.data[1]
        
        iauSharesChange.value = (latest.shares_outstanding || 0) - (previous.shares_outstanding || 0)
        iauAumChange.value = (latest.total_nav || 0) - (previous.total_nav || 0)
        
        const timestamp = new Date(latest.date)
        iauUpdateTime.value = `${String(timestamp.getFullYear())}-${String(timestamp.getMonth() + 1).padStart(2, '0')}-${String(timestamp.getDate()).padStart(2, '0')}`
        
        updateIauChart()
      }
    }
  } catch (error) {
    console.error('Error fetching IAU data:', error)
  }
}

const fetchCotData = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.capital.cot(30, locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      cotData.value = result.data
      if (result.data.length >= 2) {
        const latest = result.data[0]
        const previous = result.data[1]
        
        cotCommercialNetChange.value = (latest.commercial_net || 0) - (previous.commercial_net || 0)
        cotLargeSpeculatorsNetChange.value = ((latest.managed_money_long || 0) - (latest.managed_money_short || 0)) - ((previous.managed_money_long || 0) - (previous.managed_money_short || 0))
        cotSmallTradersNetChange.value = ((latest.nonreportable_long || 0) - (latest.nonreportable_short || 0)) - ((previous.nonreportable_long || 0) - (previous.nonreportable_short || 0))
        cotOpenInterestChange.value = (latest.all_open_interest || 0) - (previous.all_open_interest || 0)
        
        const timestamp = new Date(latest.report_date)
        cotUpdateTime.value = `${String(timestamp.getFullYear())}-${String(timestamp.getMonth() + 1).padStart(2, '0')}-${String(timestamp.getDate()).padStart(2, '0')}`
        
        updateCotChart()
      }
    }
  } catch (error) {
    console.error('Error fetching COT data:', error)
  }
}

const switchGldTab = (tab: string) => {
  gldTab.value = tab
  updateGldChart()
}

const switchIauTab = (tab: string) => {
  iauTab.value = tab
  updateIauChart()
}

const switchCotTab = (tab: string) => {
  cotTab.value = tab
  updateCotChart()
}

const updateGldChart = () => {
  if (!gldChartInstance || !gldData.value.length) return

  const chartData = gldData.value.slice(0, 252).reverse()

  const timestamps = chartData.map(item => formatTimestamp(item.date))
  const values = gldTab.value === 'aum' 
    ? chartData.map(item => item.total_nav_value || 0)
    : chartData.map(item => item.total_nav_ounces || 0)

  const minValue = Math.min(...values)
  const maxValue = Math.max(...values)
  const padding = (maxValue - minValue) * 0.1

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const dataIndex = params[0].dataIndex
          const currentValue = values[dataIndex]
          const timestamp = timestamps[dataIndex]
          const label = gldTab.value === 'aum' ? 'AUM' : 'Holdings'
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom: 4px; color: #86909C;">${timestamp}</div>
              <div style="font-size: 14px; font-weight: 600;">${label}: ${formatNumber(currentValue)}</div>
          `
          
          tooltipHtml += '</div>'
          return tooltipHtml
        }
        return ''
      },
      backgroundColor: 'rgba(255,255,255, 0.95)',
      borderColor: '#E5E8EB',
      borderWidth: 1,
      borderRadius: 4,
      padding: [8, 12],
      textStyle: {
        color: '#1D2129'
      }
    },
    grid: {
      left: '5%',
      right: '3%',
      top: '5%',
      bottom: '10%',
      containLabel: false
    },
    xAxis: {
      type: 'category',
      data: timestamps,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { show: false }
    },
    yAxis: {
      type: 'value',
      scale: true,
      min: minValue - padding,
      max: maxValue + padding,
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false }
    },
    series: [{
      type: 'line',
      data: values,
      smooth: true,
      symbol: 'none',
      lineStyle: {
        width: 2,
        color: '#F7BA1E'
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(247, 186, 30, 0.3)' },
            { offset: 1, color: 'rgba(247, 186, 30, 0)' }
          ]
        }
      }
    }]
  }

  gldChartInstance.setOption(option, { notMerge: true })
}

const updateIauChart = () => {
  if (!iauChartInstance || !iauData.value.length) return

  const chartData = iauData.value.slice(0, 252).reverse()

  const timestamps = chartData.map(item => formatTimestamp(item.date))
  const values = iauTab.value === 'aum' 
    ? chartData.map(item => item.total_nav || 0)
    : chartData.map(item => item.shares_outstanding || 0)

  const minValue = Math.min(...values)
  const maxValue = Math.max(...values)
  const padding = (maxValue - minValue) * 0.1

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const dataIndex = params[0].dataIndex
          const currentValue = values[dataIndex]
          const timestamp = timestamps[dataIndex]
          const label = iauTab.value === 'aum' ? 'AUM' : 'Shares'
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom: 4px; color: #86909C;">${timestamp}</div>
              <div style="font-size: 14px; font-weight: 600;">${label}: ${formatNumber(currentValue)}</div>
          `
          
          tooltipHtml += '</div>'
          return tooltipHtml
        }
        return ''
      },
      backgroundColor: 'rgba(255,255,255, 0.95)',
      borderColor: '#E5E8EB',
      borderWidth: 1,
      borderRadius: 4,
      padding: [8, 12],
      textStyle: {
        color: '#1D2129'
      }
    },
    grid: {
      left: '5%',
      right: '3%',
      top: '5%',
      bottom: '10%',
      containLabel: false
    },
    xAxis: {
      type: 'category',
      data: timestamps,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { show: false }
    },
    yAxis: {
      type: 'value',
      scale: true,
      min: minValue - padding,
      max: maxValue + padding,
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false }
    },
    series: [{
      type: 'line',
      data: values,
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
          y2:1,
          colorStops: [
            { offset: 0, color: 'rgba(22, 93, 255, 0.3)' },
            { offset: 1, color: 'rgba(22, 93, 255, 0)' }
          ]
        }
      }
    }]
  }

  iauChartInstance.setOption(option, { notMerge: true })
}

const updateCotChart = () => {
  if (!cotChartInstance || !cotData.value.length) return

  const chartData = cotData.value.slice(0, 26).reverse()

  const timestamps = chartData.map(item => formatTimestamp(item.report_date))

  let series: echarts.SeriesOption[]

  if (cotTab.value === 'openInterest') {
    const values = chartData.map(item => item.all_open_interest || 0)
    const minValue = Math.min(...values)
    const maxValue = Math.max(...values)
    const padding = (maxValue - minValue) * 0.1

    series = [{
      type: 'line',
      data: values,
      smooth: true,
      symbol: 'none',
      lineStyle: {
        width: 2,
        color: '#F7BA1E'
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(247, 186, 30, 0.3)' },
            { offset: 1, color: 'rgba(247, 186, 30, 0)' }
          ]
        }
      }
    }]
  } else {
    let longData: number[] = []
    let shortData: number[] = []
    let netData: number[] = []

    if (cotTab.value === 'commercial') {
      longData = chartData.map(item => item.commercial_long || 0)
      shortData = chartData.map(item => -(item.commercial_short || 0))
      netData = chartData.map(item => item.commercial_net || 0)
    } else if (cotTab.value === 'largeSpeculators') {
      longData = chartData.map(item => item.managed_money_long || 0)
      shortData = chartData.map(item => -(item.managed_money_short || 0))
      netData = chartData.map(item => (item.managed_money_long || 0) - (item.managed_money_short || 0))
    } else if (cotTab.value === 'smallTraders') {
      longData = chartData.map(item => item.nonreportable_long || 0)
      shortData = chartData.map(item => -(item.nonreportable_short || 0))
      netData = chartData.map(item => (item.nonreportable_long || 0) - (item.nonreportable_short || 0))
    }

    const allValues = [...longData, ...shortData, ...netData]
    const minValue = Math.min(...allValues)
    const maxValue = Math.max(...allValues)
    const padding = (maxValue - minValue) * 0.1

    series = [
      {
        type: 'bar',
        name: 'long',
        data: longData,
        itemStyle: { color: '#00B42A' }
      },
      {
        type: 'bar',
        name: 'short',
        data: shortData,
        itemStyle: { color: '#F53F3F' }
      },
      {
        type: 'bar',
        name: 'net',
        data: netData,
        itemStyle: { color: '#165DFF' }
      }
    ]
  }

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const dataIndex = params[0].dataIndex
          const timestamp = timestamps[dataIndex]
          
          let tooltipHtml = `<div style="padding: 8px;"><div style="margin-bottom: 4px; color: #86909C;">${timestamp}</div>`
          
          params.forEach((param: any) => {
            const value = param.value !== null && param.value !== undefined ? param.value.toFixed(0) : 'N/A'
            const color = param.color
            tooltipHtml += `
              <div style="font-size: 12px; margin-top: 4px;">
                <span style="color: ${color};">●</span>
                ${param.seriesName}: ${value}
              </div>
            `
          })
          
          tooltipHtml += '</div>'
          return tooltipHtml
        }
        return ''
      },
      backgroundColor: 'rgba(255,255,255, 0.95)',
      borderColor: '#E5E8EB',
      borderWidth: 1,
      borderRadius: 4,
      padding: [8, 12],
      textStyle: {
        color: '#1D2129'
      }
    },
    grid: {
      left: '5%',
      right: '3%',
      top: '5%',
      bottom: '10%',
      containLabel: false
    },
    xAxis: {
      type: 'category',
      data: timestamps,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { show: false }
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false }
    },
    series
  }

  cotChartInstance.setOption(option, { notMerge: true })
}

const initCharts = () => {
  if (gldChartRef.value) {
    gldChartInstance = echarts.init(gldChartRef.value)
  }
  if (iauChartRef.value) {
    iauChartInstance = echarts.init(iauChartRef.value)
  }
  if (cotChartRef.value) {
    cotChartInstance = echarts.init(cotChartRef.value)
  }
}

const handleResize = () => {
  requestAnimationFrame(() => {
    gldChartInstance?.resize()
    iauChartInstance?.resize()
    cotChartInstance?.resize()
  })
}

let resizeTimeout: ReturnType<typeof setTimeout> | null = null

const debouncedResize = () => {
  if (resizeTimeout) {
    clearTimeout(resizeTimeout)
  }
  resizeTimeout = setTimeout(() => {
    handleResize()
  }, 100)
}

onMounted(() => {
  initCharts()
  fetchGldData()
  fetchIauData()
  fetchCotData()
  window.addEventListener('resize', debouncedResize)
  
  if (typeof ResizeObserver !== 'undefined') {
    const resizeObserver = new ResizeObserver(() => {
      debouncedResize()
    })
    
    if (gldChartRef.value) resizeObserver.observe(gldChartRef.value)
    if (iauChartRef.value) resizeObserver.observe(iauChartRef.value)
    if (cotChartRef.value) resizeObserver.observe(cotChartRef.value)
    
    onUnmounted(() => {
      resizeObserver.disconnect()
    })
  }
})

onUnmounted(() => {
  if (resizeTimeout) {
    clearTimeout(resizeTimeout)
  }
  gldChartInstance?.dispose()
  iauChartInstance?.dispose()
  cotChartInstance?.dispose()
  window.removeEventListener('resize', debouncedResize)
})

watch(locale, () => {
  fetchGldData()
  fetchIauData()
  fetchCotData()
})
</script>

<style scoped>
.capital-data-container {
  background-color: #FFFFFF;
  border: 1px solid #E5E8EB;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  transition: all 0.3s ease;
  overflow: hidden;
}

.capital-data-container:hover {
  background-color: #F5F7FA;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chart-header {
  margin-bottom: 24px;
}

.chart-title {
  font-size: 18px;
  font-weight: 600;
  color: #1D2129;
  margin: 0;
  word-wrap: break-word;
}

.data-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.data-card {
  background-color: #F9F9F9;
  border: 1px solid #E5E8EB;
  border-radius: 6px;
  padding: 16px;
  transition: all 0.3s ease;
}

.data-card:hover {
  background-color: #FFFFFF;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
  transform: translateY(-2px);
}

.cot-card {
  grid-column: span 2;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-title {
  font-size: 14px;
  font-weight: 600;
  color: #1D2129;
  margin: 0;
}

.period-switch {
  display: flex;
  gap: 4px;
}

.period-btn {
  padding: 4px 8px;
  border: 1px solid #E5E8EB;
  background-color: #FFFFFF;
  color: #4E5969;
  border-radius: 3px;
  font-size: 12px;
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

.mini-chart {
  width: 100%;
  height: 120px;
  margin-bottom: 12px;
  position: relative;
  overflow: hidden;
}

.mini-chart > div {
  width: 100% !important;
  height: 100% !important;
}

.card-content {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.data-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
}

.data-label {
  color: #86909C;
  font-weight: 500;
}

.data-value {
  color: #1D2129;
  font-weight: 600;
}

.data-value.positive {
  color: #00B42A;
}

.data-value.negative {
  color: #F53F3F;
}

@media (max-width: 1024px) {
  .data-grid {
    grid-template-columns: 1fr 1fr;
  }
  
  .cot-card {
    grid-column: span 2;
  }
}

@media (max-width: 768px) {
  .capital-data-container {
    padding: 16px;
  }

  .chart-title {
    font-size: 16px;
  }

  .data-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .cot-card {
    grid-column: span 1;
  }
  
  .mini-chart {
    height: 100px;
  }
}

@media (max-width: 480px) {
  .capital-data-container {
    padding: 12px;
  }

  .chart-title {
    font-size: 14px;
  }

  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .card-title {
    font-size: 13px;
  }

  .period-btn {
    padding: 3px 6px;
    font-size: 11px;
  }

  .mini-chart {
    height: 90px;
  }
}
</style>
