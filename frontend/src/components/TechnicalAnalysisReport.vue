<template>
  <div class="technical-analysis">
    <div class="analysis-header">
      <h2 class="analysis-title">
        <span class="title-icon">📊</span>
        {{ $t('message.technicalAnalysis') }}
      </h2>
      <div class="header-right">
        <div class="update-time">
          <span class="time-label">{{ $t('message.updatedAt') }}:</span>
          <span class="time-value">{{ formattedUpdateTime }}</span>
        </div>
        <button 
          class="detail-button" 
          @click="toggleExpand"
          :class="{ 'expanded': isExpanded }"
        >
          <span class="button-text">{{ isExpanded ? '【' + $t('message.hideDetails') + '】' : '【' + $t('message.viewDetails') + '】' }}</span>
          <span class="button-icon">{{ isExpanded ? '▲' : '▼' }}</span>
        </button>
      </div>
    </div>

    <div class="analysis-content" :class="{ 'expanded': isExpanded }">
      <div v-if="loading" class="loading-container">
        <div class="loading-spinner"></div>
        <div class="loading-text">{{ $t('message.loading') }}</div>
      </div>
      <div v-else class="report-text" :class="{ 'report-preview': !isExpanded, 'report-full': isExpanded }">
        <div class="report-content" v-html="displayContent"></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { API_ENDPOINTS } from '../config/api'

const { locale } = useI18n()

const isExpanded = ref(false)
const reportContent = ref('')
const updateTime = ref(new Date())
const loading = ref(false)

const formattedUpdateTime = computed(() => {
  const now = updateTime.value
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const hours = String(now.getHours()).padStart(2, '0')
  const minutes = String(now.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hours}:${minutes}`
})

const previewText = computed(() => {
  if (!reportContent.value) return ''
  
  let content = reportContent.value
  
  if (content.includes('ResponseOutputMessage') && content.includes('text=')) {
    const textMatch = content.match(/text='([^']*)'/)
    if (textMatch && textMatch[1]) {
      content = textMatch[1]
    }
  }
  
  const maxLength = 150
  if (content.length <= maxLength) return content
  return content.substring(0, maxLength) + '...'
})

const fullText = computed(() => {
  if (!reportContent.value) return ''
  
  let content = reportContent.value
  
  if (content.includes('ResponseOutputMessage') && content.includes('text=')) {
    const textMatch = content.match(/text='([^']*)'/)
    if (textMatch && textMatch[1]) {
      content = textMatch[1]
    }
  }
  
  return content
})

const displayContent = computed(() => {
  let content = isExpanded.value ? fullText.value : previewText.value
  
  if (!content) return ''
  
  content = content.replace(/\\n/g, '\n')
  
  content = content.replace(/###\s+(.*?)(?:\n|$)/g, '<h3>$1</h3>')
  content = content.replace(/##\s+(.*?)(?:\n|$)/g, '<h2>$1</h2>')
  content = content.replace(/#\s+(.*?)(?:\n|$)/g, '<h1>$1</h1>')
  content = content.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
  content = content.replace(/\n/g, '<br>')
  
  return content
})

const toggleExpand = () => {
  isExpanded.value = !isExpanded.value
}

const fetchTechnicalAnalysis = async () => {
  loading.value = true
  try {
    const lang = locale.value
    const response = await fetch(API_ENDPOINTS.ai.technicalAnalysis(lang))
    if (!response.ok) {
      throw new Error('Failed to fetch technical analysis')
    }
    const data = await response.json()
    
    if (data.data && data.data.content) {
      reportContent.value = data.data.content
      updateTime.value = new Date(data.data.timestamp || new Date())
    }
  } catch (error) {
    console.error('Error fetching technical analysis:', error)
    reportContent.value = locale.value === 'zh' ? '暂无技术分析报告' : 'No technical analysis available'
  } finally {
    loading.value = false
  }
}

watch(locale, () => {
  fetchTechnicalAnalysis()
})

onMounted(() => {
  fetchTechnicalAnalysis()
  setInterval(fetchTechnicalAnalysis, 300000)
})
</script>

<style scoped>
.technical-analysis {
  background-color: #FFFFFF;
  border: 1px solid #E5E8EB;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.technical-analysis:hover {
  box-shadow: 0 2px 8px rgba(15, 76, 129, 0.1);
}

.analysis-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #E5E8EB;
  flex-wrap: wrap;
  gap: 12px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-shrink: 0;
}

.analysis-title {
  font-size: 20px;
  font-weight: 600;
  color: #0F4C81;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 0;
}

.title-icon {
  font-size: 20px;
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

.analysis-content {
  margin-bottom: 16px;
  transition: all 0.3s ease;
  min-height: 100px;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 0;
  gap: 16px;
}

.loading-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #E5E8EB;
  border-top-color: #0F4C81;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.loading-text {
  font-size: 14px;
  color: #86909C;
}

.report-text {
  font-size: 14px;
  color: #4E5969;
  line-height: 1.8;
  text-align: left;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.report-text :deep(h1) {
  color: #0F4C81;
  font-size: 18px;
  font-weight: 700;
  margin-top: 12px;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid #E5E8EB;
}

.report-text :deep(h2) {
  color: #0F4C81;
  font-size: 17px;
  font-weight: 700;
  margin-top: 10px;
  margin-bottom: 10px;
  padding-bottom: 6px;
  border-bottom: 1px solid #E5E8EB;
}

.report-text :deep(h3) {
  color: #0F4C81;
  font-size: 16px;
  font-weight: 600;
  margin-top: 8px;
  margin-bottom: 8px;
}

.report-text :deep(h4) {
  color: #1D2129;
  font-size: 15px;
  font-weight: 600;
  margin-top: 8px;
  margin-bottom: 6px;
}

.report-text :deep(strong) {
  color: #0F4C81;
  font-weight: 700;
}

.report-text :deep(p) {
  margin-bottom: 8px;
}

.report-text :deep(ul) {
  margin: 8px 0;
  padding-left: 20px;
}

.report-text :deep(li) {
  margin-bottom: 4px;
  line-height: 1.6;
}

.report-preview {
  max-height: 120px;
  overflow: hidden;
  position: relative;
}

.report-full {
  max-height: none;
  overflow: visible;
}

.analysis-footer {
  display: flex;
  justify-content: center;
  padding-top: 16px;
  border-top: 1px solid #E5E8EB;
}

.detail-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 6px 12px;
  background-color: transparent;
  color: #165DFF;
  border: none;
  border-radius: 0;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: auto;
}

.detail-button:hover {
  background-color: transparent;
  color: #0E4BC4;
  transform: translateY(-1px);
}

.detail-button:active {
  transform: translateY(0);
}

.detail-button.expanded {
  background-color: transparent;
  color: #165DFF;
  border: none;
}

.detail-button.expanded:hover {
  background-color: transparent;
  color: #0E4BC4;
}

.button-text {
  flex: 1;
}

.button-icon {
  font-size: 12px;
  transition: transform 0.3s ease;
}

@media (max-width: 768px) {
  .technical-analysis {
    padding: 16px;
  }

  .analysis-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .header-right {
    width: 100%;
    justify-content: space-between;
  }

  .analysis-title {
    font-size: 18px;
  }

  .report-text {
    font-size: 13px;
  }

  .report-preview {
    max-height: 60px;
  }
}

@media (max-width: 480px) {
  .technical-analysis {
    padding: 12px;
  }

  .analysis-title {
    font-size: 16px;
  }

  .report-text {
    font-size: 12px;
  }

  .detail-button {
    padding: 6px 16px;
    font-size: 13px;
    min-width: 100px;
  }
}
</style>
