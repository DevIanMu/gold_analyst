<template>
  <div id="app">
    <StickyNav />
    <div class="header">
      <h1>{{ $t('message.welcome') }}</h1>
      <LanguageSwitcher />
    </div>
    <div class="content">
      <div id="market-overview" class="content-section">
        <MarketOverview />
      </div>
      <div id="review-report" class="content-section">
        <ReviewReport />
      </div>
      <div id="gold-chart" class="content-section">
        <GoldChart />
      </div>
      <div id="technical-analysis" class="content-section">
        <TechnicalAnalysisReport />
      </div>
      <div id="technical-indicators" class="content-section">
        <TechnicalIndicatorsChart />
      </div>
      <div id="fundamental-analysis" class="content-section">
        <FundamentalAnalysisReport />
      </div>
      <div id="fundamental-data" class="content-section">
        <FundamentalData />
      </div>
      <div id="capital-analysis" class="content-section">
        <CapitalAnalysisReport />
      </div>
      <div id="capital-data" class="content-section">
        <CapitalData />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import LanguageSwitcher from './components/LanguageSwitcher.vue'
import StickyNav from './components/StickyNav.vue'
import MarketOverview from './components/MarketOverview.vue'
import ReviewReport from './components/ReviewReport.vue'
import TechnicalAnalysisReport from './components/TechnicalAnalysisReport.vue'
import FundamentalAnalysisReport from './components/FundamentalAnalysisReport.vue'
import CapitalAnalysisReport from './components/CapitalAnalysisReport.vue'
import GoldChart from './components/GoldChart.vue'
import TechnicalIndicatorsChart from './components/TechnicalIndicatorsChart.vue'
import FundamentalData from './components/FundamentalData.vue'
import CapitalData from './components/CapitalData.vue'
</script>

<style scoped>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-align: center;
  color: #2c3e50;
  margin-top: 60px;
  padding-top: 60px;
  background-color: #F5F7FA;
  min-height: 100vh;
  overflow-x: hidden;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  margin-bottom: 40px;
  max-width: 1200px;
  margin-left: auto;
  margin-right: auto;
}

h1 {
  font-size: 2.5rem;
  margin-bottom: 1rem;
  color: #0F4C81;
  word-wrap: break-word;
}

.content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  width: 100%;
  box-sizing: border-box;
}

.feature-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-top: 30px;
}

.feature-item {
  padding: 20px;
  border: 1px solid #E5E8EB;
  border-radius: 8px;
  background-color: #FFFFFF;
  transition: all 0.3s ease;
  font-size: 14px;
  color: #4E5969;
}

.feature-item:hover {
  background-color: #F5F7FA;
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

@media (max-width: 768px) {
  #app {
    margin-top: 20px;
  }

  .header {
    flex-direction: column;
    gap: 16px;
    padding: 0 16px;
    margin-bottom: 24px;
  }

  h1 {
    font-size: 1.5rem;
    margin-bottom: 0.5rem;
  }

  .content {
    padding: 0 16px;
  }
}

@media (max-width: 480px) {
  .header {
    padding: 0 12px;
  }

  h1 {
    font-size: 1.25rem;
  }

  .content {
    padding: 0 12px;
  }
}
</style>
