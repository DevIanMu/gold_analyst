<template>
  <div class="fundamental-data-container">
    <div class="chart-header">
      <h2 class="chart-title">{{ $t('message.fundamentalData') }}</h2>
    </div>
    
    <div class="data-grid">
      <!-- 美元指数 -->
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.dxyIndex') }}</h3>
          <div class="period-switch">
            <button
              :class="['period-btn', { active: dxyPeriod === '1h' }]"
              @click="switchDxyPeriod('1h')"
            >
              1H
            </button>
            <button
              :class="['period-btn', { active: dxyPeriod === '1d' }]"
              @click="switchDxyPeriod('1d')"
            >
              1D
            </button>
          </div>
        </div>
        <div ref="dxyChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.latest') }}:</span>
            <span class="data-value">{{ dxyLatestValue }}</span>
          </div>
          <div class="data-row" v-if="dxyPeriod === '1h'">
            <span class="data-label">{{ $t('message.change24h') }}:</span>
            <span :class="['data-value', dxy24hChange >= 0 ? 'positive' : 'negative']">
              {{ dxy24hChange >= 0 ? '+' : '' }}{{ dxy24hChange.toFixed(3) }} ({{ dxy24hChangePercent.toFixed(2) }}%)
            </span>
          </div>
          <div class="data-row" v-if="dxyPeriod === '1h'">
            <span class="data-label">{{ $t('message.highLowClose24h') }}:</span>
            <span class="data-value">H: {{ dxy24hHigh }} L: {{ dxy24hLow }} C: {{ dxy24hClose }}</span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.updateTime') }}:</span>
            <span class="data-value">{{ dxyUpdateTime }}</span>
          </div>
        </div>
      </div>
      
      <!-- 美联储利率 -->
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.fedFundsRate') }}</h3>
        </div>
        <div ref="fedChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.latestRate') }}:</span>
            <span class="data-value">{{ fedLatestRate }}%</span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.bpsChange') }}:</span>
            <span :class="['data-value', fedBpsChange >= 0 ? 'positive' : 'negative']">
              {{ fedBpsChange >= 0 ? '+' : '' }}{{ fedBpsChange.toFixed(1) }} bps
            </span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.lastRelease') }}:</span>
            <span class="data-value">{{ fedLastRelease }}</span>
          </div>
        </div>
      </div>
      
      <!-- 美国CPI（YOY） -->
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.cpiYoy') }}</h3>
        </div>
        <div ref="cpiChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.latestCpi') }}:</span>
            <span class="data-value">{{ cpiLatestValue.toFixed(2) }}%</span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.lastRelease') }}:</span>
            <span class="data-value">{{ cpiLastRelease }}</span>
          </div>
        </div>
      </div>
      
      <!-- 美国非农就业 -->
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.nonfarmPayrolls') }}</h3>
        </div>
        <div ref="nfpChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.latest') }}:</span>
            <span class="data-value">{{ nfpLatestValue }}k</span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.lastRelease') }}:</span>
            <span class="data-value">{{ nfpLastRelease }}</span>
          </div>
        </div>
      </div>
      
      <!-- 美国10年国债利率 -->
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.tenYearTreasury') }}</h3>
        </div>
        <div ref="dgs10ChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.latestYield') }}:</span>
            <span class="data-value">{{ dgs10LatestValue }}%</span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.updateTime') }}:</span>
            <span class="data-value">{{ dgs10UpdateTime }}</span>
          </div>
        </div>
      </div>
      
      <!-- 美国10年期TIPS利率 -->
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">{{ $t('message.tenYearTips') }}</h3>
        </div>
        <div ref="dfii10ChartRef" class="mini-chart"></div>
        <div class="card-content">
          <div class="data-row">
            <span class="data-label">{{ $t('message.latestYield') }}:</span>
            <span class="data-value">{{ dfii10LatestValue }}%</span>
          </div>
          <div class="data-row">
            <span class="data-label">{{ $t('message.updateTime') }}:</span>
            <span class="data-value">{{ dfii10UpdateTime }}</span>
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

const dxyChartRef = ref<HTMLDivElement>()
const fedChartRef = ref<HTMLDivElement>()
const cpiChartRef = ref<HTMLDivElement>()
const nfpChartRef = ref<HTMLDivElement>()
const dgs10ChartRef = ref<HTMLDivElement>()
const dfii10ChartRef = ref<HTMLDivElement>()

let dxyChartInstance: echarts.ECharts | null = null
let fedChartInstance: echarts.ECharts | null = null
let cpiChartInstance: echarts.ECharts | null = null
let nfpChartInstance: echarts.ECharts | null = null
let dgs10ChartInstance: echarts.ECharts | null = null
let dfii10ChartInstance: echarts.ECharts | null = null

const dxyPeriod = ref('1h')
const dxyData = ref<{ timestamp: string; value: number }[]>([])
const fedData = ref<{ timestamp: string; value: number; change: number }[]>([])
const cpiData = ref<{ timestamp: string; value: number; change: number }[]>([])
const nfpData = ref<{ timestamp: string; value: number; change: number }[]>([])
const dgs10Data = ref<{ timestamp: string; value: number }[]>([])
const dfii10Data = ref<{ timestamp: string; value: number }[]>([])

const dxyLatestValue = ref(0)
const dxy24hChange = ref(0)
const dxy24hChangePercent = ref(0)
const dxy24hHigh = ref(0)
const dxy24hLow = ref(0)
const dxy24hClose = ref(0)
const dxyUpdateTime = ref('')

const fedLatestRate = ref(0)
const fedBpsChange = ref(0)
const fedLastRelease = ref('')

const cpiLatestValue = ref(0)
const cpiLastRelease = ref('')

const nfpLatestValue = ref(0)
const nfpLastRelease = ref('')

const dgs10LatestValue = ref(0)
const dgs10UpdateTime = ref('')

const dfii10LatestValue = ref(0)
const dfii10UpdateTime = ref('')

const formatTimestamp = (timestamp: string) => {
  const date = new Date(timestamp)
  return `${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

const fetchDxyData = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.macro.dxy(dxyPeriod.value, locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      dxyData.value = result.data
      if (result.data.length > 0) {
        const latest = result.data[result.data.length - 1]
        dxyLatestValue.value = latest.value
        
        const timestamp = new Date(latest.timestamp)
        dxyUpdateTime.value = `${String(timestamp.getMonth() + 1).padStart(2, '0')}-${String(timestamp.getDate()).padStart(2, '0')} ${String(timestamp.getHours()).padStart(2, '0')}:${String(timestamp.getMinutes()).padStart(2, '0')}`
        
        if (dxyPeriod.value === '1h' && result.data.length >= 24) {
          const last24h = result.data.slice(-24)
          const first24h = last24h[0]
          const last24hItem = last24h[last24h.length - 1]
          dxy24hChange.value = last24hItem.value - first24h.value
          dxy24hChangePercent.value = (dxy24hChange.value / first24h.value) * 100
          
          dxy24hHigh.value = Math.max(...last24h.map(d => d.value))
          dxy24hLow.value = Math.min(...last24h.map(d => d.value))
          dxy24hClose.value = last24hItem.value
        }
        
        updateDxyChart()
      }
    }
  } catch (error) {
    console.error('Error fetching DXY data:', error)
  }
}

const fetchFedData = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.macro.fedFundsRate(locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      fedData.value = result.data
      if (result.data.length > 0) {
        const latest = result.data[result.data.length - 1]
        fedLatestRate.value = latest.value
        fedBpsChange.value = latest.change || 0
        
        const timestamp = new Date(latest.timestamp)
        fedLastRelease.value = `${String(timestamp.getMonth() + 1).padStart(2, '0')}-${String(timestamp.getDate()).padStart(2, '0')}`
        
        updateFedChart()
      }
    }
  } catch (error) {
    console.error('Error fetching Fed data:', error)
  }
}

const fetchCpiData = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.macro.cpi(locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      cpiData.value = result.data
      if (result.data.length > 0) {
        const latest = result.data[result.data.length - 1]
        cpiLatestValue.value = latest.change || 0
        
        const timestamp = new Date(latest.timestamp)
        cpiLastRelease.value = `${String(timestamp.getMonth() + 1).padStart(2, '0')}-${String(timestamp.getDate()).padStart(2, '0')}`
        
        updateCpiChart()
      }
    }
  } catch (error) {
    console.error('Error fetching CPI data:', error)
  }
}

const fetchNfpData = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.macro.nonfarmPayrolls(locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      nfpData.value = result.data
      if (result.data.length > 0) {
        updateNfpChart()
      }
    }
    
    const latestResponse = await fetch(API_ENDPOINTS.macro.nonfarmPayrollsLatest(locale.value))
    const latestResult = await latestResponse.json()
    if (latestResult.success && latestResult.data) {
      nfpLatestValue.value = latestResult.data.change || 0
      
      const timestamp = new Date(latestResult.data.timestamp)
      nfpLastRelease.value = `${timestamp.getFullYear()}-${String(timestamp.getMonth() + 1).padStart(2, '0')}`
    }
  } catch (error) {
    console.error('Error fetching NFP data:', error)
  }
}

const fetchDgs10Data = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.macro.dgs10(locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      dgs10Data.value = result.data
      if (result.data.length > 0) {
        const latest = result.data[result.data.length - 1]
        dgs10LatestValue.value = latest.value
        
        const timestamp = new Date(latest.timestamp)
        dgs10UpdateTime.value = `${String(timestamp.getMonth() + 1).padStart(2, '0')}-${String(timestamp.getDate()).padStart(2, '0')} ${String(timestamp.getHours()).padStart(2, '0')}:${String(timestamp.getMinutes()).padStart(2, '0')}`
        
        updateDgs10Chart()
      }
    }
  } catch (error) {
    console.error('Error fetching DGS10 data:', error)
  }
}

const fetchDfii10Data = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.macro.dfii10(locale.value))
    const result = await response.json()
    if (result.success && result.data) {
      dfii10Data.value = result.data
      if (result.data.length > 0) {
        const latest = result.data[result.data.length - 1]
        dfii10LatestValue.value = latest.value
        
        const timestamp = new Date(latest.timestamp)
        dfii10UpdateTime.value = `${String(timestamp.getMonth() + 1).padStart(2, '0')}-${String(timestamp.getDate()).padStart(2, '0')} ${String(timestamp.getHours()).padStart(2, '0')}:${String(timestamp.getMinutes()).padStart(2, '0')}`
        
        updateDfii10Chart()
      }
    }
  } catch (error) {
    console.error('Error fetching DFII10 data:', error)
  }
}

const updateDxyChart = () => {
  if (!dxyChartInstance || !dxyData.value.length) return

  let chartData = dxyData.value
  
  if (dxyPeriod.value === '1h') {
    chartData = dxyData.value.slice(-24)
  }

  const timestamps = chartData.map(item => formatTimestamp(item.timestamp))
  const values = chartData.map(item => item.value)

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
          
          const date = new Date(chartData[dataIndex].timestamp)
          const year = date.getFullYear()
          const month = String(date.getMonth() + 1).padStart(2, '0')
          const day = String(date.getDate()).padStart(2, '0')
          const hours = String(date.getHours()).padStart(2, '0')
          const minutes = String(date.getMinutes()).padStart(2, '0')
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom:4px; color: #86909C;">${year}-${month}-${day} ${hours}:${minutes}</div>
              <div style="font-size: 14px; font-weight: 600;">${currentValue.toFixed(2)}</div>
          `
          
          tooltipHtml += '</div>'
          return tooltipHtml
        }
        return ''
      },
      backgroundColor: 'rgba(255,255,255, 0.95)',
      borderColor: '#E5E8EB',
      borderWidth:1,
      borderRadius: 4,
      padding: [8, 12],
      textStyle: {
        color: '#1D2129'
      }
    },
    grid: {
      left: '10%',
      right: '5%',
      top: '10%',
      bottom: '15%'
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
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(22, 93, 255, 0.3)' },
            { offset: 1, color: 'rgba(22, 93, 255, 0)' }
          ]
        }
      }
    }]
  }

  dxyChartInstance.setOption(option)
}

const updateFedChart = () => {
  if (!fedChartInstance || !fedData.value.length) return

  let chartData = fedData.value

  const monthlyMap = new Map<string, any>()
  chartData.forEach(item => {
    const date = new Date(item.timestamp)
    const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
    if (!monthlyMap.has(monthKey) || new Date(item.timestamp) > new Date(monthlyMap.get(monthKey).timestamp)) {
      monthlyMap.set(monthKey, item)
    }
  })

  chartData = Array.from(monthlyMap.values())
  chartData = chartData.slice(-12)

  const timestamps = chartData.map(item => formatTimestamp(item.timestamp))
  const values = chartData.map(item => item.value)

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
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom: 4px; color: #86909C;">${timestamp}</div>
              <div style="font-size: 14px; font-weight: 600;">${currentValue.toFixed(2)}%</div>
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
      left: '10%',
      right: '5%',
      top: '10%',
      bottom: '15%'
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
      }
    }]
  }

  fedChartInstance.setOption(option)
}

const updateCpiChart = () => {
  if (!cpiChartInstance || !cpiData.value.length) return

  let chartData = cpiData.value

  const monthlyMap = new Map<string, any>()
  chartData.forEach(item => {
    const date = new Date(item.timestamp)
    const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
    if (!monthlyMap.has(monthKey) || new Date(item.timestamp) > new Date(monthlyMap.get(monthKey).timestamp)) {
      monthlyMap.set(monthKey, item)
    }
  })

  chartData = Array.from(monthlyMap.values())
  chartData = chartData.slice(-12)

  const timestamps = chartData.map(item => formatTimestamp(item.timestamp))
  const values = chartData.map(item => item.change || 0)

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
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom: 4px; color: #86909C;">${timestamp}</div>
              <div style="font-size: 14px; font-weight: 600;">${currentValue.toFixed(2)}%</div>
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
      left: '10%',
      right: '5%',
      top: '10%',
      bottom: '15%'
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
      type: 'bar',
      data: values,
      itemStyle: {
        color: (params: any) => {
          return params.data >= 0 ? '#00B42A' : '#F53F3F'
        }
      }
    }]
  }

  cpiChartInstance.setOption(option)
}

const updateNfpChart = () => {
  if (!nfpChartInstance || !nfpData.value.length) return

  let chartData = nfpData.value

  const monthlyMap = new Map<string, any>()
  chartData.forEach(item => {
    const date = new Date(item.timestamp)
    const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
    if (!monthlyMap.has(monthKey) || new Date(item.timestamp) > new Date(monthlyMap.get(monthKey).timestamp)) {
      monthlyMap.set(monthKey, item)
    }
  })

  chartData = Array.from(monthlyMap.values())
  chartData = chartData.filter(item => item.change !== null && item.change !== 0)
  chartData = chartData.slice(-12)

  const timestamps = chartData.map(item => {
    const date = new Date(item.timestamp)
    return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
  })
  
  const values = chartData.map((item, index) => {
    return item.change || 0
  })
  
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
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom: 4px; color: #86909C;">${timestamp}</div>
              <div style="font-size: 14px; font-weight: 600;">${currentValue.toFixed(0)}k</div>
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
      left: '10%',
      right: '5%',
      top: '10%',
      bottom: '15%'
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
      type: 'bar',
      data: values,
      itemStyle: {
        color: (params: any) => {
          return params.data >= 0 ? '#00B42A' : '#F53F3F'
        }
      }
    }]
  }

  nfpChartInstance.setOption(option)
}

const updateDgs10Chart = () => {
  if (!dgs10ChartInstance || !dgs10Data.value.length) return

  const timestamps = dgs10Data.value.map(item => formatTimestamp(item.timestamp))
  const values = dgs10Data.value.map(item => item.value)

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
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom: 4px; color: #86909C;">${timestamp}</div>
              <div style="font-size: 14px; font-weight: 600;">${currentValue.toFixed(2)}%</div>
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
      left: '10%',
      right: '5%',
      top: '10%',
      bottom: '15%'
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
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(22, 93, 255, 0.3)' },
            { offset: 1, color: 'rgba(22, 93, 255, 0)' }
          ]
        }
      }
    }]
  }

  dgs10ChartInstance.setOption(option)
}

const updateDfii10Chart = () => {
  if (!dfii10ChartInstance || !dfii10Data.value.length) return

  const timestamps = dfii10Data.value.map(item => formatTimestamp(item.timestamp))
  const values = dfii10Data.value.map(item => item.value)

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
          
          let tooltipHtml = `
            <div style="padding: 8px;">
              <div style="margin-bottom: 4px; color: #86909C;">${timestamp}</div>
              <div style="font-size: 14px; font-weight: 600;">${currentValue.toFixed(2)}%</div>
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
      left: '10%',
      right: '5%',
      top: '10%',
      bottom: '15%'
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
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(22, 93, 255, 0.3)' },
            { offset: 1, color: 'rgba(22, 93, 255, 0)' }
          ]
        }
      }
    }]
  }

  dfii10ChartInstance.setOption(option)
}

const switchDxyPeriod = (period: string) => {
  if (dxyPeriod.value !== period) {
    dxyPeriod.value = period
    fetchDxyData()
  }
}

const handleResize = () => {
  dxyChartInstance?.resize()
  fedChartInstance?.resize()
  cpiChartInstance?.resize()
  nfpChartInstance?.resize()
  dgs10ChartInstance?.resize()
  dfii10ChartInstance?.resize()
}

onMounted(() => {
  dxyChartInstance = echarts.init(dxyChartRef.value!)
  fedChartInstance = echarts.init(fedChartRef.value!)
  cpiChartInstance = echarts.init(cpiChartRef.value!)
  nfpChartInstance = echarts.init(nfpChartRef.value!)
  dgs10ChartInstance = echarts.init(dgs10ChartRef.value!)
  dfii10ChartInstance = echarts.init(dfii10ChartRef.value!)
  
  fetchDxyData()
  fetchFedData()
  fetchCpiData()
  fetchNfpData()
  fetchDgs10Data()
  fetchDfii10Data()
  
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  dxyChartInstance?.dispose()
  fedChartInstance?.dispose()
  cpiChartInstance?.dispose()
  nfpChartInstance?.dispose()
  dgs10ChartInstance?.dispose()
  dfii10ChartInstance?.dispose()
})

watch(locale, () => {
  fetchDxyData()
  fetchFedData()
  fetchCpiData()
  fetchNfpData()
  fetchDgs10Data()
  fetchDfii10Data()
})
</script>

<style scoped>
.fundamental-data-container {
  background-color: #FFFFFF;
  border: 1px solid #E5E8EB;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  transition: all 0.3s ease;
  overflow: hidden;
}

.fundamental-data-container:hover {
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
  grid-template-columns: repeat(3, 1fr);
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

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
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
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .fundamental-data-container {
    padding: 16px;
  }

  .chart-title {
    font-size: 16px;
  }

  .data-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .mini-chart {
    height: 100px;
  }
}

@media (max-width: 480px) {
  .fundamental-data-container {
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
