<template>
  <div class="language-switcher">
    <button 
      :class="{ active: currentLang === 'zh' }"
      @click="switchLanguage('zh')"
    >
      {{ $t('message.chinese') }}
    </button>
    <button 
      :class="{ active: currentLang === 'en' }"
      @click="switchLanguage('en')"
    >
      {{ $t('message.english') }}
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'

const { locale } = useI18n()
const currentLang = ref(locale.value)

const switchLanguage = (lang: string) => {
  currentLang.value = lang
  locale.value = lang
  localStorage.setItem('lang', lang)
}

watch(currentLang, (newLang) => {
  locale.value = newLang
})
</script>

<style scoped>
.language-switcher {
  display: flex;
  gap: 8px;
}

button {
  padding: 6px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background-color: #f5f5f5;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s ease;
}

button:hover {
  background-color: #e0e0e0;
}

button.active {
  background-color: #4CAF50;
  color: white;
  border-color: #4CAF50;
}
</style>
