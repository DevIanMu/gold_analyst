<template>
  <div class="market-overview">
    <div class="overview-header">
      <h2 class="overview-title">{{ $t('message.overview') }}</h2>
      <div class="update-time">
        <span class="time-label">{{ $t('message.updatedAt') }}:</span>
        <span class="time-value">{{ formattedUpdateTime }}</span>
      </div>
    </div>

    <div class="overview-content">
      <div class="price-section">
        <div class="price-label">{{ $t('message.latestPrice') }}</div>
        <div class="price-value" :class="{ 'price-up': isUp, 'price-down': isDown }">
          {{ formatPrice(latestPrice) }}
        </div>
        <div class="price-change" :class="{ 'change-up': isUp, 'change-down': isDown }">
          <span class="change-amount">{{ formatChange(changeAmount) }}</span>
          <span class="change-percent">({{ formatPercent(changePercent) }})</span>
        </div>
      </div>

      <div class="ohlc-section">
        <div class="ohlc-title">{{ $t('message.last24h') }}</div>
        <div class="ohlc-grid">
          <div class="ohlc-item">
            <div class="ohlc-label">{{ $t('message.open') }}</div>
            <div class="ohlc-value">{{ formatPrice(openPrice) }}</div>
          </div>
          <div class="ohlc-item">
            <div class="ohlc-label">{{ $t('message.high') }}</div>
            <div class="ohlc-value high">{{ formatPrice(highPrice) }}</div>
          </div>
          <div class="ohlc-item">
            <div class="ohlc-label">{{ $t('message.low') }}</div>
            <div class="ohlc-value low">{{ formatPrice(lowPrice) }}</div>
          </div>
          <div class="ohlc-item">
            <div class="ohlc-label">{{ $t('message.close') }}</div>
            <div class="ohlc-value">{{ formatPrice(closePrice) }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { API_ENDPOINTS } from '../config/api'

const { locale } = useI18n()

interface MarketData {
  price: number
  change: number
  changePercent: number
  open: number
  high: number
  low: number
  close: number
  timestamp: string
}

const latestPrice = ref(0)
const changeAmount = ref(0)
const changePercent = ref(0)
const openPrice = ref(0)
const highPrice = ref(0)
const lowPrice = ref(0)
const closePrice = ref(0)
const updateTime = ref(new Date())

const isUp = computed(() => changeAmount.value >= 0)
const isDown = computed(() => changeAmount.value < 0)

const formattedUpdateTime = computed(() => {
  const now = updateTime.value
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const hours = String(now.getHours()).padStart(2, '0')
  const minutes = String(now.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hours}:${minutes}`
})

const formatPrice = (price: number): string => {
  return price.toFixed(2)
}

const formatChange = (change: number): string => {
  const sign = change >= 0 ? '+' : ''
  return `${sign}${change.toFixed(2)}`
}

const formatPercent = (percent: number): string => {
  const sign = percent >= 0 ? '+' : ''
  return `${sign}${percent.toFixed(2)}%`
}

const fetchMarketData = async () => {
  try {
    const response = await fetch(API_ENDPOINTS.gold.overview)
    if (!response.ok) {
      throw new Error('Failed to fetch market data')
    }
    const data = await response.json()
    
    if (data.data) {
      latestPrice.value = data.data.price || 0
      changeAmount.value = data.data.change || 0
      changePercent.value = data.data.changePercent || 0
      openPrice.value = data.data.open || 0
      highPrice.value = data.data.high || 0
      lowPrice.value = data.data.low || 0
      closePrice.value = data.data.close || 0
      updateTime.value = new Date(data.data.timestamp || new Date())
    }
  } catch (error) {
    console.error('Error fetching market data:', error)
  }
}

onMounted(() => {
  fetchMarketData()
  setInterval(fetchMarketData, 60000)
})
</script>

<style scoped>
.market-overview {
  background-color: #FFFFFF;
  border: 1px solid #E5E8EB;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  overflow: hidden;
}

.overview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #E5E8EB;
  flex-wrap: wrap;
  gap: 12px;
}

.overview-title {
  font-size: 20px;
  font-weight: 600;
  color: #0F4C81;
  margin: 0;
  word-wrap: break-word;
  flex: 1;
  min-width: 0;
}

.update-time {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #C9CDD4;
  flex-shrink: 0;
}

.time-label {
  color: #4E5969;
}

.time-value {
  color: #1D2129;
  font-weight: 500;
}

.overview-content {
  display: flex;
  gap: 32px;
}

.price-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: flex-start;
}

.price-label {
  font-size: 14px;
  color: #4E5969;
  font-weight: 500;
}

.price-value {
  font-size: 32px;
  font-weight: 700;
  color: #1D2129;
  line-height: 1.2;
  font-family: Arial, sans-serif;
  letter-spacing: -0.5px;
  text-align: left;
  min-width: 200px;
}

.price-value.price-up {
  color: #00B42A;
}

.price-value.price-down {
  color: #F53F3F;
}

.price-change {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 500;
  font-family: Arial, sans-serif;
}

.change-amount {
  font-family: Arial, sans-serif;
}

.change-percent {
  font-family: Arial, sans-serif;
}

.change-up {
  color: #00B42A;
}

.change-down {
  color: #F53F3F;
}

.ohlc-section {
  flex: 1;
}

.ohlc-title {
  font-size: 14px;
  color: #4E5969;
  font-weight: 500;
  margin-bottom: 16px;
}

.ohlc-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.ohlc-item {
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.ohlc-label {
  font-size: 12px;
  color: #C9CDD4;
  min-width: 40px;
  text-align: left;
}

.ohlc-value {
  font-size: 16px;
  font-weight: 600;
  color: #1D2129;
  font-family: Arial, sans-serif;
  text-align: right;
}

.ohlc-value.high {
  color: #00B42A;
}

.ohlc-value.low {
  color: #F53F3F;
}

@media (max-width: 768px) {
  .market-overview {
    padding: 16px;
  }

  .overview-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .overview-title {
    font-size: 18px;
  }

  .overview-content {
    flex-direction: column;
    gap: 20px;
  }
  
  .price-value {
    font-size: 28px;
    min-width: 150px;
  }
  
  .ohlc-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }

  .price-change {
    flex-wrap: wrap;
    gap: 4px;
  }
}

@media (max-width: 480px) {
  .market-overview {
    padding: 12px;
  }

  .overview-title {
    font-size: 16px;
  }

  .price-value {
    font-size: 24px;
    min-width: 120px;
  }

  .ohlc-grid {
    grid-template-columns: 1fr;
    gap: 8px;
  }

  .price-change {
    font-size: 12px;
  }
}
</style>
