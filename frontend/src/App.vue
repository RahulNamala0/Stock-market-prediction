<template>
  <div class="h-screen flex flex-col overflow-hidden">
    <!-- Scrolling market banner -->
    <TopBanner />

    <!-- Navigation bar -->
    <NavBar @toggle-sidebar="sidebarOpen = !sidebarOpen"
            @select-ticker="goToStock"
            v-model:accountType="accountType"
            :activeTab="activeTab" />

    <!-- Tab bar -->
    <div class="bg-[#0f1520] border-b border-[#1e2a3a] px-4 flex items-center gap-1">
      <button @click="activeTab = 'dashboard'; cameFromInvest = false"
              :class="['px-4 py-2.5 text-xs font-semibold transition-all relative',
                       activeTab === 'dashboard'
                         ? 'text-blue-400'
                         : 'text-[#5a6478] hover:text-[#8892a4]']">
        <div class="flex items-center gap-1.5">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/></svg>
          Dashboard
        </div>
        <div v-if="activeTab === 'dashboard'" class="absolute bottom-0 left-2 right-2 h-0.5 bg-blue-500 rounded-full"></div>
      </button>
      <button @click="activeTab = 'invest'"
              :class="['px-4 py-2.5 text-xs font-semibold transition-all relative',
                       activeTab === 'invest'
                         ? 'text-blue-400'
                         : 'text-[#5a6478] hover:text-[#8892a4]']">
        <div class="flex items-center gap-1.5">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
          Smart Invest
        </div>
        <div v-if="activeTab === 'invest'" class="absolute bottom-0 left-2 right-2 h-0.5 bg-blue-500 rounded-full"></div>
      </button>
      <button @click="activeTab = 'modeltest'"
              :class="['px-4 py-2.5 text-xs font-semibold transition-all relative',
                       activeTab === 'modeltest'
                         ? 'text-blue-400'
                         : 'text-[#5a6478] hover:text-[#8892a4]']">
        <div class="flex items-center gap-1.5">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
          Model Test
        </div>
        <div v-if="activeTab === 'modeltest'" class="absolute bottom-0 left-2 right-2 h-0.5 bg-blue-500 rounded-full"></div>
      </button>
      <button @click="activeTab = 'crypto'"
              :class="['px-4 py-2.5 text-xs font-semibold transition-all relative',
                       activeTab === 'crypto'
                         ? 'text-blue-400'
                         : 'text-[#5a6478] hover:text-[#8892a4]']">
        <div class="flex items-center gap-1.5">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8V7m0 1v8m0 0v1"/><circle cx="12" cy="12" r="10" stroke-width="2"/></svg>
          Crypto
        </div>
        <div v-if="activeTab === 'crypto'" class="absolute bottom-0 left-2 right-2 h-0.5 bg-blue-500 rounded-full"></div>
      </button>
    </div>

    <!-- Main body -->
    <div class="flex flex-1 overflow-hidden">
      <!-- Collapsible side panels -->
      <SidePanel v-show="activeTab !== 'crypto'" :collapsed="!sidebarOpen" :selected="ticker" :accountType="accountType" @select="goToStock" />
      <CryptoSidePanel v-show="activeTab === 'crypto'" :collapsed="!sidebarOpen" :selected="cryptoSelected" @select="onCryptoSideSelect" />

      <!-- Content area -->
      <main class="flex-1 overflow-y-auto p-4 lg:p-6 space-y-6">

        <!-- ═══ Dashboard Tab ═══ -->
        <template v-if="activeTab === 'dashboard'">
          <!-- Back buttons (only when navigated from another tab) -->
          <button v-if="cameFromInvest" @click="backToInvest"
                  class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium
                         bg-blue-500/10 text-blue-400 border border-blue-500/20
                         hover:bg-blue-500/20 hover:border-blue-500/40 transition-all mb-2">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
            </svg>
            Back to Smart Invest
          </button>


          <div v-if="loading" class="flex items-center justify-center h-64">
            <div class="flex flex-col items-center gap-3">
              <div class="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
              <span class="text-sm text-[#8892a4]">Loading {{ ticker }}...</span>
            </div>
          </div>

          <template v-else-if="stock">
            <!-- Header -->
            <div>
              <div class="flex items-baseline gap-3">
                <h1 class="text-2xl font-bold text-white">{{ stock.name }}</h1>
                <span class="text-sm font-medium text-[#8892a4] bg-[#131a2a] px-2 py-0.5 rounded-md border border-[#1e2a3a]">
                  {{ stock.ticker }}
                </span>
              </div>
              <div class="flex items-baseline gap-3 mt-1">
                <span class="text-3xl font-bold font-mono text-white tracking-tight">
                  ${{ (stock.price ?? 0).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) }}
                </span>
                <span :class="['text-sm font-semibold font-mono px-2 py-0.5 rounded-md',
                               stock.change >= 0 ? 'text-[#00d26a] bg-[#00d26a]/10' : 'text-[#ff4757] bg-[#ff4757]/10']">
                  {{ stock.change >= 0 ? '+' : '' }}{{ stock.change?.toFixed(2) }}
                  ({{ stock.change >= 0 ? '+' : '' }}{{ stock.change_pct?.toFixed(2) }}%)
                </span>
              </div>
            </div>

            <!-- Period selector + Charts -->
            <div>
              <div class="flex gap-1 mb-3">
                <button v-for="p in periods" :key="p.value"
                        @click="changePeriod(p.value, p.interval)"
                        :class="['px-3 py-1 text-xs font-medium rounded-md transition-all',
                                 period === p.value
                                   ? 'bg-blue-500/20 text-blue-400 border border-blue-500/40'
                                   : 'text-[#8892a4] hover:text-white hover:bg-[#131a2a] border border-transparent']">
                  {{ p.label }}
                </button>
              </div>

              <div class="grid grid-cols-1 xl:grid-cols-2 gap-4">
                <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-4">
                  <StockChart :data="stock.history" :ticker="stock.ticker" />
                </div>
                <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-4">
                  <PredictionChart :ticker="stock.ticker" :prediction="prediction" :horizon="horizon"
                                   @change-horizon="changeHorizon" :loading="predLoading"
                                   :cachedHorizons="cachedHorizons" />
                </div>
              </div>
            </div>

            <!-- AI Signal -->
            <SignalCard v-if="prediction" :prediction="prediction" />

            <!-- Metrics -->
            <MetricsGrid :metrics="stock.metrics" />

            <!-- Company info + News -->
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <CompanyInfo :company="stock.company" />
              <NewsPanel :news="stock.news" />
            </div>

            <!-- Financial snapshot -->
            <FinancialSnapshot :financials="stock.financials" />
          </template>

          <div v-else class="flex items-center justify-center h-64">
            <p class="text-[#5a6478]">Select a stock to get started</p>
          </div>
        </template>

        <!-- ═══ Smart Invest Tab ═══ -->
        <div v-show="activeTab === 'invest'">
          <SmartInvest :accountType="accountType"
                       @select-stock="goToStock" />
        </div>

        <!-- ═══ Model Test Tab ═══ -->
        <div v-show="activeTab === 'modeltest'">
          <ModelAccuracy :ticker="ticker" />
        </div>

        <!-- ═══ Crypto Tab ═══ -->
        <div v-show="activeTab === 'crypto'">
          <CryptoTab ref="cryptoTabRef" @update:selected="cryptoSelected = $event" />
        </div>

      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { fetchStock, fetchPrediction } from './api'
import TopBanner from './components/TopBanner.vue'
import NavBar from './components/NavBar.vue'
import SidePanel from './components/SidePanel.vue'
import StockChart from './components/StockChart.vue'
import PredictionChart from './components/PredictionChart.vue'
import SignalCard from './components/SignalCard.vue'
import MetricsGrid from './components/MetricsGrid.vue'
import CompanyInfo from './components/CompanyInfo.vue'
import NewsPanel from './components/NewsPanel.vue'
import FinancialSnapshot from './components/FinancialSnapshot.vue'
import SmartInvest from './components/SmartInvest.vue'
import ModelAccuracy from './components/ModelAccuracy.vue'
import CryptoTab from './components/CryptoTab.vue'
import CryptoSidePanel from './components/CryptoSidePanel.vue'

const sidebarOpen = ref(true)
const ticker = ref('AAPL')
const stock = ref(null)
const prediction = ref(null)
const loading = ref(false)
const predLoading = ref(false)
const accountType = ref('individual')
const activeTab = ref('dashboard')
const cameFromInvest = ref(false)
const cryptoSelected = ref('')
const cryptoTabRef = ref(null)

const period = ref('1y')
const interval = ref('1d')
const horizon = ref('1yr')
const predCache = ref({})

const preloadOrder = ['1mo', '3mo', '6mo', '1yr', '2yr', '5yr']

const cachedHorizons = computed(() =>
  preloadOrder.filter(h => predCache.value[`${ticker.value}_${h}`])
)

const periods = [
  { label: '1D', value: '1d', interval: '5m' },
  { label: '1W', value: '5d', interval: '15m' },
  { label: '1M', value: '1mo', interval: '1d' },
  { label: '3M', value: '3mo', interval: '1d' },
  { label: 'YTD', value: 'ytd', interval: '1d' },
  { label: '1Y', value: '1y', interval: '1d' },
  { label: '5Y', value: '5y', interval: '1wk' },
  { label: 'All', value: 'max', interval: '1mo' },
]

function goToStock(t, fromInvest = false) {
  cameFromInvest.value = fromInvest || activeTab.value === 'invest'
  ticker.value = t
  activeTab.value = 'dashboard'
}

function backToInvest() {
  cameFromInvest.value = false
  activeTab.value = 'invest'
}

function onCryptoSideSelect(yfTicker, meta) {
  cryptoSelected.value = yfTicker
  if (cryptoTabRef.value?.openCoin) {
    cryptoTabRef.value.openCoin(yfTicker, meta)
  }
}

async function loadStock(retries = 2) {
  loading.value = true
  try {
    const data = await fetchStock(ticker.value, period.value, interval.value)
    if (!data.price && data.history && data.history.length) {
      data.price = data.history[data.history.length - 1].close
    }
    stock.value = data
  } catch {
    if (retries > 0) {
      await new Promise(r => setTimeout(r, 1500))
      return loadStock(retries - 1)
    }
    stock.value = null
  } finally {
    loading.value = false
  }
}

async function loadPrediction(retries = 2) {
  const t = ticker.value
  const h = horizon.value
  const cacheKey = `${t}_${h}`

  if (predCache.value[cacheKey]) {
    prediction.value = predCache.value[cacheKey]
    return
  }

  predLoading.value = true
  try {
    const data = await fetchPrediction(t, h)
    predCache.value[cacheKey] = data
    if (ticker.value === t && horizon.value === h) {
      prediction.value = data
    }
  } catch {
    if (retries > 0) {
      await new Promise(r => setTimeout(r, 2000))
      return loadPrediction(retries - 1)
    }
    prediction.value = null
  } finally {
    if (ticker.value === t && horizon.value === h) {
      predLoading.value = false
    }
  }

  preloadOtherHorizons(t, h)
}

async function preloadOtherHorizons(t, loadedHorizon) {
  for (const h of preloadOrder) {
    if (h === loadedHorizon) continue
    if (ticker.value !== t) return
    const key = `${t}_${h}`
    if (predCache.value[key]) continue
    try {
      const data = await fetchPrediction(t, h)
      if (ticker.value === t) {
        predCache.value[key] = data
      }
    } catch { /* ignore */ }
  }
}

function changePeriod(p, i) {
  period.value = p
  interval.value = i
  loadStock()
}

function changeHorizon(h) {
  horizon.value = h
  loadPrediction()
}

watch(ticker, () => {
  predCache.value = {}
  loadStock()
  loadPrediction()
})

onMounted(() => {
  loadStock()
  loadPrediction()
})
</script>
