<template>
  <div class="sticky-nav" :class="{ 'scrolled': isScrolled }">
    <nav class="nav-container">
      <div class="nav-items">
        <a 
          v-for="item in navItems" 
          :key="item.id"
          :href="`#${item.id}`"
          class="nav-item"
          :class="{ 'active': activeSection === item.id }"
          @click.prevent="scrollToSection(item.id)"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-text">{{ $t(`message.${item.label}`) }}</span>
        </a>
      </div>
    </nav>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const activeSection = ref('market-overview')
const isScrolled = ref(false)

const navItems = [
  { id: 'market-overview', label: 'marketOverview', icon: '📊' },
  { id: 'review-report', label: 'reviewReport', icon: '📋' },
  { id: 'technical-analysis', label: 'technicalAnalysis', icon: '📈' },
  { id: 'fundamental-analysis', label: 'fundamentalAnalysis', icon: '📉' },
  { id: 'capital-analysis', label: 'capitalAnalysis', icon: '💰' }
]

const scrollToSection = (sectionId: string) => {
  activeSection.value = sectionId
  const element = document.getElementById(sectionId)
  if (element) {
    const offset = 80
    const elementPosition = element.getBoundingClientRect().top + window.pageYOffset
    window.scrollTo({
      top: elementPosition - offset,
      behavior: 'smooth'
    })
  }
}

const handleScroll = () => {
  const scrollPosition = window.pageYOffset || document.documentElement.scrollTop
  isScrolled.value = scrollPosition > 50
  
  const sections = navItems.map(item => {
    const element = document.getElementById(item.id)
    if (element) {
      return {
        id: item.id,
        top: element.offsetTop - 100
      }
    }
    return null
  }).filter(Boolean) as Array<{ id: string, top: number }>
  
  const currentSection = [...sections].reverse().find(section => scrollPosition >= section.top)
  if (currentSection) {
    activeSection.value = currentSection.id
  }
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll)
  handleScroll()
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
})
</script>

<style scoped>
.sticky-nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background-color: #FFFFFF;
  border-bottom: 1px solid #E5E8EB;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(15, 76, 129, 0.1);
}

.sticky-nav.scrolled {
  background-color: rgba(255, 255, 255, 0.98);
  box-shadow: 0 4px 12px rgba(15, 76, 129, 0.15);
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.nav-items {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background-color: transparent;
  color: #4E5969;
  text-decoration: none;
  border-radius: 4px;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
  border: 1px solid transparent;
  cursor: pointer;
}

.nav-item:hover {
  background-color: #F5F7FA;
  color: #0F4C81;
  transform: translateY(-1px);
}

.nav-item.active {
  background-color: #0F4C81;
  color: #FFFFFF;
  border-color: #0F4C81;
}

.nav-icon {
  font-size: 16px;
  line-height: 1;
}

.nav-text {
  font-size: 14px;
  line-height: 1.4;
}

@media (max-width: 768px) {
  .nav-container {
    padding: 0 16px;
  }

  .nav-items {
    gap: 4px;
    padding: 8px 0;
  }

  .nav-item {
    padding: 6px 12px;
    font-size: 13px;
  }

  .nav-icon {
    font-size: 14px;
  }

  .nav-text {
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .nav-items {
    gap: 2px;
    padding: 6px 0;
  }

  .nav-item {
    padding: 6px 8px;
    font-size: 12px;
  }

  .nav-icon {
    font-size: 12px;
  }

  .nav-text {
    font-size: 12px;
  }
}
</style>
