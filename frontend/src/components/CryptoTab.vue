<template>
  <div class="space-y-6">

    <!-- ═══ COIN DETAIL VIEW ═══ -->
    <template v-if="selectedCoin">
      <!-- Back to market overview -->
      <button @click="backToMarket"
              class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium
                     bg-amber-500/10 text-amber-400 border border-amber-500/20
                     hover:bg-amber-500/20 hover:border-amber-500/40 transition-all">
        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
        </svg>
        Back to Crypto Markets
      </button>

      <!-- Coin loading -->
      <div v-if="coinLoading" class="flex items-center justify-center h-64">
        <div class="flex flex-col items-center gap-3">
          <div class="w-8 h-8 border-2 border-amber-500 border-t-transparent rounded-full animate-spin"></div>
          <span class="text-sm text-[#8892a4]">Loading {{ selectedCoin }}...</span>
        </div>
      </div>

      <template v-else-if="coinData">
        <!-- Header with coin icon -->
        <div>
          <div class="flex items-center gap-3">
            <img v-if="selectedCoinMeta?.image" :src="selectedCoinMeta.image" class="w-8 h-8 rounded-full" />
            <div>
              <div class="flex items-baseline gap-3">
                <h1 class="text-2xl font-bold text-white">{{ coinData.name }}</h1>
                <span class="text-sm font-medium text-amber-400 bg-amber-500/10 px-2 py-0.5 rounded-md border border-amber-500/20">
                  {{ coinData.ticker }}
                </span>
                <span v-if="selectedCoinMeta?.market_cap_rank" class="text-[10px] text-[#5a6478]">
                  Rank #{{ selectedCoinMeta.market_cap_rank }}
                </span>
              </div>
              <div class="flex items-baseline gap-3 mt-1">
                <span class="text-3xl font-bold font-mono text-white tracking-tight">
                  ${{ formatPrice(coinData.price) }}
                </span>
                <span :class="['text-sm font-semibold font-mono px-2 py-0.5 rounded-md',
                               (coinData.change ?? 0) >= 0 ? 'text-[#00d26a] bg-[#00d26a]/10' : 'text-[#ff4757] bg-[#ff4757]/10']">
                  {{ (coinData.change ?? 0) >= 0 ? '+' : '' }}{{ (coinData.change ?? 0).toFixed(2) }}
                  ({{ (coinData.change ?? 0) >= 0 ? '+' : '' }}{{ (coinData.change_pct ?? 0).toFixed(2) }}%)
                </span>
              </div>
            </div>
          </div>

          <!-- 24h stats bar -->
          <div v-if="selectedCoinMeta" class="flex gap-6 mt-3 text-xs text-[#8892a4]">
            <div>24h High: <span class="text-white font-mono">${{ formatPrice(selectedCoinMeta.high_24h) }}</span></div>
            <div>24h Low: <span class="text-white font-mono">${{ formatPrice(selectedCoinMeta.low_24h) }}</span></div>
            <div>Volume: <span class="text-white font-mono">${{ formatMcap(selectedCoinMeta.total_volume) }}</span></div>
            <div>Market Cap: <span class="text-white font-mono">${{ formatMcap(selectedCoinMeta.market_cap) }}</span></div>
          </div>
        </div>

        <!-- Period selector + Charts -->
        <div>
          <div class="flex gap-1 mb-3">
            <button v-for="p in periods" :key="p.value"
                    @click="changePeriod(p.value, p.interval)"
                    :class="['px-3 py-1 text-xs font-medium rounded-md transition-all',
                             coinPeriod === p.value
                               ? 'bg-amber-500/20 text-amber-400 border border-amber-500/40'
                               : 'text-[#8892a4] hover:text-white hover:bg-[#131a2a] border border-transparent']">
              {{ p.label }}
            </button>
          </div>

          <div class="grid grid-cols-1 xl:grid-cols-2 gap-4">
            <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-4">
              <StockChart :data="coinData.history" :ticker="coinData.ticker" />
            </div>
            <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-4">
              <PredictionChart :ticker="coinData.ticker" :prediction="coinPrediction" :horizon="coinHorizon"
                               @change-horizon="changeHorizon" :loading="coinPredLoading"
                               :cachedHorizons="coinCachedHorizons" />
            </div>
          </div>
        </div>

        <!-- AI Signal -->
        <SignalCard v-if="coinPrediction" :prediction="coinPrediction" />

        <!-- Crypto info card (replaces CompanyInfo) -->
        <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5">
          <h3 class="text-xs font-semibold tracking-widest uppercase text-amber-400 mb-3">About {{ coinData.name }}</h3>
          <p v-if="coinData.company?.description" class="text-sm text-[#8892a4] leading-relaxed">
            {{ coinData.company.description }}
          </p>
          <p v-else class="text-sm text-[#5a6478]">
            {{ coinData.name }} ({{ coinData.ticker }}) is a cryptocurrency that trades 24/7 on global exchanges.
            Use the charts and AI predictions above to analyze price trends and find optimal entry/exit points.
          </p>
        </div>

        <!-- News -->
        <NewsPanel v-if="coinData.news?.length" :news="coinData.news" />
      </template>
    </template>

    <!-- ═══ MARKET OVERVIEW ═══ -->
    <template v-else>
      <!-- Header -->
      <div class="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h1 class="text-2xl font-bold text-white">Cryptocurrency Markets</h1>
          <p class="text-sm text-[#5a6478] mt-1">Top {{ allCoins.length }} coins by market cap — refreshes every 5 min</p>
        </div>
        <!-- Search -->
        <div class="relative w-72" ref="searchBox">
          <div class="flex items-center bg-[#131a2a] border border-[#1e2a3a] rounded-lg px-3 py-2 focus-within:border-amber-500/40">
            <svg class="w-4 h-4 text-[#5a6478] mr-2 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
            </svg>
            <input v-model="searchQuery" @input="onSearchInput" @focus="showSuggestions = true"
                   @keydown.down.prevent="sugIdx = Math.min(sugIdx + 1, suggestions.length - 1)"
                   @keydown.up.prevent="sugIdx = Math.max(sugIdx - 1, 0)"
                   @keydown.enter.prevent="pickSuggestion"
                   type="text" placeholder="Search crypto (BTC, Ethereum...)"
                   class="bg-transparent text-sm text-[#e1e7ef] placeholder-[#3d4a5c] w-full outline-none" />
          </div>
          <div v-if="showSuggestions && suggestions.length"
               class="absolute top-full left-0 right-0 mt-1 bg-[#131a2a] border border-[#1e2a3a] rounded-lg shadow-xl z-50 max-h-60 overflow-y-auto">
            <button v-for="(s, i) in suggestions" :key="s.ticker"
                    @click="openCoin(s.ticker)"
                    :class="['w-full flex items-center gap-3 px-3 py-2.5 text-left transition-colors',
                             i === sugIdx ? 'bg-amber-500/10' : 'hover:bg-[#1a2235]']">
              <img v-if="s.image" :src="s.image" class="w-5 h-5 rounded-full" :alt="s.symbol" />
              <div class="min-w-0 flex-1">
                <div class="text-xs font-semibold text-[#e1e7ef]">{{ s.symbol }}</div>
                <div class="text-[10px] text-[#5a6478] truncate">{{ s.name }}</div>
              </div>
              <span class="text-[9px] text-[#3d4a5c] font-mono">{{ s.ticker }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Loading state -->
      <div v-if="marketLoading" class="space-y-4">
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div v-for="i in 4" :key="i" class="h-28 bg-[#131a2a] rounded-xl animate-pulse"></div>
        </div>
        <div class="space-y-2">
          <div v-for="i in 6" :key="i" class="h-14 bg-[#131a2a] rounded-lg animate-pulse"></div>
        </div>
      </div>

      <template v-else>
        <!-- Top coins cards -->
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
          <button v-for="coin in topCards" :key="coin.symbol"
                  @click="openCoin(coin.yf_ticker, coin)"
                  class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-4 text-left
                         hover:border-amber-500/30 hover:bg-[#131a2a] transition-all group">
            <div class="flex items-center gap-2.5 mb-3">
              <img :src="coin.image" class="w-7 h-7 rounded-full" :alt="coin.symbol" />
              <div class="min-w-0">
                <div class="text-sm font-bold text-white group-hover:text-amber-400 transition-colors">{{ coin.symbol }}</div>
                <div class="text-[10px] text-[#5a6478] truncate">{{ coin.name }}</div>
              </div>
              <span class="text-[9px] text-[#3d4a5c] ml-auto">#{{ coin.market_cap_rank }}</span>
            </div>
            <div class="text-lg font-bold font-mono text-white mb-1">${{ formatPrice(coin.current_price) }}</div>
            <div class="flex items-center justify-between">
              <span :class="['text-xs font-semibold font-mono',
                             (coin.price_change_pct_24h ?? 0) >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]']">
                {{ (coin.price_change_pct_24h ?? 0) >= 0 ? '+' : '' }}{{ (coin.price_change_pct_24h ?? 0).toFixed(2) }}%
              </span>
              <svg v-if="coin.sparkline_7d?.length" class="w-16 h-6" viewBox="0 0 64 24" preserveAspectRatio="none">
                <polyline :points="sparklinePoints(coin.sparkline_7d)" fill="none"
                          :stroke="(coin.price_change_pct_24h ?? 0) >= 0 ? '#00d26a' : '#ff4757'"
                          stroke-width="1.5" vector-effect="non-scaling-stroke" />
              </svg>
            </div>
          </button>
        </div>

        <!-- Three sections: Gainers / Losers / Market Cap -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <!-- Gainers -->
          <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl overflow-hidden">
            <button @click="sections.gainers = !sections.gainers"
                    class="w-full flex items-center justify-between px-4 py-3 border-b border-[#1e2a3a]">
              <h3 class="text-xs font-semibold tracking-widest uppercase text-[#00d26a] flex items-center gap-1.5">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/></svg>
                Top Gainers (24h)
                <span class="text-[8px] text-[#00d26a]/60">({{ gainers.length }})</span>
              </h3>
              <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform', sections.gainers ? '' : '-rotate-90']"
                   fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div v-show="sections.gainers" class="divide-y divide-[#1e2a3a]/50">
              <button v-for="coin in gainers" :key="coin.symbol"
                      @click="openCoin(coin.yf_ticker, coin)"
                      class="w-full flex items-center gap-3 px-4 py-3 hover:bg-[#131a2a] transition-colors text-left">
                <img :src="coin.image" class="w-6 h-6 rounded-full flex-shrink-0" :alt="coin.symbol" />
                <div class="min-w-0 flex-1">
                  <div class="text-xs font-semibold text-white">{{ coin.symbol }}</div>
                  <div class="text-[10px] text-[#5a6478] truncate">{{ coin.name }}</div>
                </div>
                <div class="text-right">
                  <div class="text-xs font-mono text-white">${{ formatPrice(coin.current_price) }}</div>
                  <div class="text-[10px] font-mono text-[#00d26a]">+{{ (coin.price_change_pct_24h ?? 0).toFixed(2) }}%</div>
                </div>
              </button>
            </div>
          </div>

          <!-- Losers -->
          <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl overflow-hidden">
            <button @click="sections.losers = !sections.losers"
                    class="w-full flex items-center justify-between px-4 py-3 border-b border-[#1e2a3a]">
              <h3 class="text-xs font-semibold tracking-widest uppercase text-[#ff4757] flex items-center gap-1.5">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 17h8m0 0V9m0 8l-8-8-4 4-6-6"/></svg>
                Top Losers (24h)
                <span class="text-[8px] text-[#ff4757]/60">({{ losers.length }})</span>
              </h3>
              <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform', sections.losers ? '' : '-rotate-90']"
                   fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div v-show="sections.losers" class="divide-y divide-[#1e2a3a]/50">
              <button v-for="coin in losers" :key="coin.symbol"
                      @click="openCoin(coin.yf_ticker, coin)"
                      class="w-full flex items-center gap-3 px-4 py-3 hover:bg-[#131a2a] transition-colors text-left">
                <img :src="coin.image" class="w-6 h-6 rounded-full flex-shrink-0" :alt="coin.symbol" />
                <div class="min-w-0 flex-1">
                  <div class="text-xs font-semibold text-white">{{ coin.symbol }}</div>
                  <div class="text-[10px] text-[#5a6478] truncate">{{ coin.name }}</div>
                </div>
                <div class="text-right">
                  <div class="text-xs font-mono text-white">${{ formatPrice(coin.current_price) }}</div>
                  <div class="text-[10px] font-mono text-[#ff4757]">{{ (coin.price_change_pct_24h ?? 0).toFixed(2) }}%</div>
                </div>
              </button>
            </div>
          </div>

          <!-- Market Cap Leaders -->
          <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl overflow-hidden">
            <button @click="sections.mcap = !sections.mcap"
                    class="w-full flex items-center justify-between px-4 py-3 border-b border-[#1e2a3a]">
              <h3 class="text-xs font-semibold tracking-widest uppercase text-amber-400 flex items-center gap-1.5">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/></svg>
                By Market Cap
                <span class="text-[8px] text-amber-400/60">({{ marketCapList.length }})</span>
              </h3>
              <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform', sections.mcap ? '' : '-rotate-90']"
                   fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
            </button>
            <div v-show="sections.mcap" class="divide-y divide-[#1e2a3a]/50">
              <button v-for="coin in marketCapList" :key="coin.symbol"
                      @click="openCoin(coin.yf_ticker, coin)"
                      class="w-full flex items-center gap-3 px-4 py-3 hover:bg-[#131a2a] transition-colors text-left">
                <span class="text-[9px] font-mono text-[#3d4a5c] w-4 text-right">#{{ coin.market_cap_rank }}</span>
                <img :src="coin.image" class="w-6 h-6 rounded-full flex-shrink-0" :alt="coin.symbol" />
                <div class="min-w-0 flex-1">
                  <div class="text-xs font-semibold text-white">{{ coin.symbol }}</div>
                  <div class="text-[10px] text-[#5a6478] truncate">{{ coin.name }}</div>
                </div>
                <div class="text-right">
                  <div class="text-xs font-mono text-white">${{ formatPrice(coin.current_price) }}</div>
                  <div class="text-[10px] text-[#5a6478] font-mono">${{ formatMcap(coin.market_cap) }}</div>
                </div>
              </button>
            </div>
          </div>
        </div>

        <!-- Full table -->
        <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl overflow-hidden">
          <button @click="sections.allCoins = !sections.allCoins"
                  class="w-full flex items-center justify-between px-4 py-3 border-b border-[#1e2a3a]">
            <h3 class="text-xs font-semibold tracking-widest uppercase text-[#8892a4] flex items-center gap-1.5">
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 10h16M4 14h16M4 18h16"/></svg>
              All Cryptocurrencies
              <span class="text-[8px] text-[#5a6478]">({{ allCoins.length }})</span>
            </h3>
            <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform', sections.allCoins ? '' : '-rotate-90']"
                 fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
          </button>
          <div v-show="sections.allCoins">
            <div class="grid grid-cols-12 gap-2 px-4 py-2 text-[9px] font-semibold tracking-widest uppercase text-[#3d4a5c] border-b border-[#1e2a3a]/50">
              <div class="col-span-1">#</div>
              <div class="col-span-3">Coin</div>
              <div class="col-span-2 text-right">Price</div>
              <div class="col-span-2 text-right">24h %</div>
              <div class="col-span-2 text-right">Market Cap</div>
              <div class="col-span-2 text-right">Volume</div>
            </div>
            <button v-for="coin in allCoins" :key="coin.symbol"
                    @click="openCoin(coin.yf_ticker, coin)"
                    class="w-full grid grid-cols-12 gap-2 px-4 py-2.5 items-center hover:bg-[#131a2a] transition-colors text-left border-b border-[#1e2a3a]/20 last:border-0">
              <div class="col-span-1 text-[10px] text-[#3d4a5c] font-mono">{{ coin.market_cap_rank }}</div>
              <div class="col-span-3 flex items-center gap-2 min-w-0">
                <img :src="coin.image" class="w-5 h-5 rounded-full flex-shrink-0" :alt="coin.symbol" />
                <div class="min-w-0">
                  <div class="text-xs font-semibold text-white">{{ coin.symbol }}</div>
                  <div class="text-[9px] text-[#5a6478] truncate">{{ coin.name }}</div>
                </div>
              </div>
              <div class="col-span-2 text-right text-xs font-mono text-white">${{ formatPrice(coin.current_price) }}</div>
              <div :class="['col-span-2 text-right text-xs font-mono',
                            (coin.price_change_pct_24h ?? 0) >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]']">
                {{ (coin.price_change_pct_24h ?? 0) >= 0 ? '+' : '' }}{{ (coin.price_change_pct_24h ?? 0).toFixed(2) }}%
              </div>
              <div class="col-span-2 text-right text-xs font-mono text-[#8892a4]">${{ formatMcap(coin.market_cap) }}</div>
              <div class="col-span-2 text-right text-xs font-mono text-[#5a6478]">${{ formatMcap(coin.total_volume) }}</div>
            </button>
          </div>
        </div>

        <!-- Beginner tip -->
        <div class="bg-amber-500/5 border border-amber-500/15 rounded-xl p-4">
          <div class="flex items-start gap-3">
            <svg class="w-5 h-5 text-amber-400 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/></svg>
            <div>
              <h4 class="text-sm font-semibold text-amber-200 mb-1">New to Crypto?</h4>
              <p class="text-xs text-amber-200/70 leading-relaxed">
                Cryptocurrencies are digital assets that trade 24/7 on global exchanges. They are highly volatile — prices can swing 10-20% in a single day.
                Click any coin to view its price charts, AI predictions, and buy/sell signals right here.
                Always start small and never invest more than you can afford to lose.
              </p>
            </div>
          </div>
        </div>
      </template>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { fetchCryptoMarkets, fetchCryptoSuggestions, fetchStock, fetchPrediction } from '../api'
import StockChart from './StockChart.vue'
import PredictionChart from './PredictionChart.vue'
import SignalCard from './SignalCard.vue'
import NewsPanel from './NewsPanel.vue'

const emit = defineEmits(['update:selected'])

const marketLoading = ref(true)
const allCoins = ref([])
const gainers = ref([])
const losers = ref([])
const marketCapList = ref([])

const searchQuery = ref('')
const suggestions = ref([])
const showSuggestions = ref(false)
const sugIdx = ref(0)
const searchBox = ref(null)

const sections = reactive({ gainers: true, losers: true, mcap: true, allCoins: true })

// Coin detail state
const selectedCoin = ref(null)
const selectedCoinMeta = ref(null)
const coinData = ref(null)
const coinPrediction = ref(null)
const coinLoading = ref(false)
const coinPredLoading = ref(false)
const coinPeriod = ref('1y')
const coinInterval = ref('1d')
const coinHorizon = ref('1yr')
const coinPredCache = ref({})

let refreshTimer = null
let searchTimer = null

const preloadOrder = ['1mo', '3mo', '6mo', '1yr', '2yr', '5yr']

const topCards = computed(() => allCoins.value.slice(0, 4))

const coinCachedHorizons = computed(() =>
  selectedCoin.value
    ? preloadOrder.filter(h => coinPredCache.value[`${selectedCoin.value}_${h}`])
    : []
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

function formatPrice(val) {
  if (val == null) return '0.00'
  if (val >= 1) return val.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  if (val >= 0.01) return val.toFixed(4)
  return val.toFixed(6)
}

function formatMcap(val) {
  if (val == null) return '\u2014'
  if (val >= 1e12) return (val / 1e12).toFixed(2) + 'T'
  if (val >= 1e9) return (val / 1e9).toFixed(2) + 'B'
  if (val >= 1e6) return (val / 1e6).toFixed(1) + 'M'
  return val.toLocaleString()
}

function sparklinePoints(prices) {
  if (!prices?.length) return ''
  const min = Math.min(...prices)
  const max = Math.max(...prices)
  const range = max - min || 1
  const step = 64 / (prices.length - 1)
  return prices.map((p, i) => `${(i * step).toFixed(1)},${(24 - ((p - min) / range) * 22).toFixed(1)}`).join(' ')
}

async function openCoin(yfTicker, meta = null) {
  showSuggestions.value = false
  searchQuery.value = ''
  selectedCoin.value = yfTicker
  selectedCoinMeta.value = meta || allCoins.value.find(c => c.yf_ticker === yfTicker) || null
  coinPredCache.value = {}
  coinPeriod.value = '1y'
  coinInterval.value = '1d'
  coinHorizon.value = '1yr'
  emit('update:selected', yfTicker)
  await loadCoinData()
  loadCoinPrediction()
}

function backToMarket() {
  selectedCoin.value = null
  selectedCoinMeta.value = null
  coinData.value = null
  coinPrediction.value = null
  emit('update:selected', '')
}

async function loadCoinData(retries = 2) {
  coinLoading.value = true
  try {
    const data = await fetchStock(selectedCoin.value, coinPeriod.value, coinInterval.value)
    if (!data.price && data.history?.length) {
      data.price = data.history[data.history.length - 1].close
    }
    coinData.value = data
  } catch {
    if (retries > 0) {
      await new Promise(r => setTimeout(r, 1500))
      return loadCoinData(retries - 1)
    }
    coinData.value = null
  } finally {
    coinLoading.value = false
  }
}

async function loadCoinPrediction(retries = 2) {
  const t = selectedCoin.value
  const h = coinHorizon.value
  const key = `${t}_${h}`

  if (coinPredCache.value[key]) {
    coinPrediction.value = coinPredCache.value[key]
    return
  }

  coinPredLoading.value = true
  try {
    const data = await fetchPrediction(t, h)
    coinPredCache.value[key] = data
    if (selectedCoin.value === t && coinHorizon.value === h) {
      coinPrediction.value = data
    }
  } catch {
    if (retries > 0) {
      await new Promise(r => setTimeout(r, 2000))
      return loadCoinPrediction(retries - 1)
    }
    coinPrediction.value = null
  } finally {
    if (selectedCoin.value === t && coinHorizon.value === h) {
      coinPredLoading.value = false
    }
  }
  preloadOtherHorizons(t, h)
}

async function preloadOtherHorizons(t, loadedH) {
  for (const h of preloadOrder) {
    if (h === loadedH) continue
    if (selectedCoin.value !== t) return
    const key = `${t}_${h}`
    if (coinPredCache.value[key]) continue
    try {
      const data = await fetchPrediction(t, h)
      if (selectedCoin.value === t) coinPredCache.value[key] = data
    } catch { /* skip */ }
  }
}

function changePeriod(p, i) {
  coinPeriod.value = p
  coinInterval.value = i
  loadCoinData()
}

function changeHorizon(h) {
  coinHorizon.value = h
  loadCoinPrediction()
}

function onSearchInput() {
  sugIdx.value = 0
  clearTimeout(searchTimer)
  const q = searchQuery.value.trim()
  if (!q) { suggestions.value = []; return }
  searchTimer = setTimeout(async () => {
    try { suggestions.value = await fetchCryptoSuggestions(q) }
    catch { suggestions.value = [] }
  }, 200)
}

function pickSuggestion() {
  if (suggestions.value.length && sugIdx.value >= 0 && sugIdx.value < suggestions.value.length) {
    openCoin(suggestions.value[sugIdx.value].ticker)
  }
}

function handleClickOutside(e) {
  if (searchBox.value && !searchBox.value.contains(e.target)) {
    showSuggestions.value = false
  }
}

async function loadMarkets() {
  try {
    const data = await fetchCryptoMarkets()
    allCoins.value = data.all || []
    gainers.value = data.gainers || []
    losers.value = data.losers || []
    marketCapList.value = data.market_cap || []
  } catch (e) {
    console.warn('Failed to load crypto markets:', e)
  } finally {
    marketLoading.value = false
  }
}

onMounted(() => {
  loadMarkets()
  refreshTimer = setInterval(loadMarkets, 5 * 60 * 1000)
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  clearInterval(refreshTimer)
  clearTimeout(searchTimer)
  document.removeEventListener('click', handleClickOutside)
})

defineExpose({ openCoin })
</script>
