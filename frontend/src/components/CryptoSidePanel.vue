<template>
  <aside :class="['bg-[#0f1520] border-r border-[#1e2a3a] flex flex-col overflow-hidden transition-all duration-300 ease-in-out',
                   collapsed ? 'w-0 opacity-0' : 'w-72 opacity-100']">
    <div class="flex-1 overflow-y-auto p-3 space-y-1 sidebar-scroll" v-show="!collapsed">

      <!-- Crypto info card -->
      <section class="pb-1">
        <div class="bg-gradient-to-br from-amber-500/10 to-[#0f1520] border border-amber-500/20 rounded-xl p-3">
          <div class="flex items-center gap-2 mb-1.5">
            <svg class="w-4 h-4 text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            <span class="text-[9px] font-semibold tracking-widest uppercase text-amber-400">Crypto Markets</span>
            <div class="ml-auto flex items-center gap-1">
              <div class="w-1.5 h-1.5 rounded-full bg-[#00d26a]"></div>
              <span class="text-[8px] text-[#5a6478]">24/7</span>
            </div>
          </div>
          <p class="text-[10px] text-[#8892a4] leading-relaxed">
            Crypto markets trade around the clock. Click any coin to view charts, AI predictions, and signals.
          </p>
        </div>
      </section>

      <div class="border-t border-[#1e2a3a]"></div>

      <!-- Top by Market Cap -->
      <section>
        <button @click="sections.mcap = !sections.mcap"
                class="w-full flex items-center justify-between py-2 px-1">
          <h3 class="text-[10px] font-semibold tracking-widest uppercase text-amber-400 flex items-center gap-1.5">
            <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20"><path d="M10 2a1 1 0 011 1v1.323l3.954 1.582 1.599-.8a1 1 0 01.894 1.79l-1.233.616 1.738 5.42a1 1 0 01-.285 1.05A3.989 3.989 0 0114 15a3.989 3.989 0 01-3.667-1.019 1 1 0 01-.285-1.05l1.715-5.349L10 6.917l-1.763.665 1.715 5.349a1 1 0 01-.285 1.05A3.989 3.989 0 016 15a3.989 3.989 0 01-3.667-1.019 1 1 0 01-.285-1.05l1.738-5.42-1.233-.617a1 1 0 01.894-1.788l1.599.799L9 4.323V3a1 1 0 011-1z"/></svg>
            Top Coins
            <span v-if="marketCap.length" class="text-[8px] text-amber-400/60">({{ marketCap.length }})</span>
          </h3>
          <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform duration-200', sections.mcap ? 'rotate-0' : '-rotate-90']"
               fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
        </button>
        <div v-show="sections.mcap">
          <div v-if="loading" class="space-y-1 pb-2">
            <div v-for="i in 5" :key="i" class="h-10 bg-[#131a2a] rounded-lg animate-pulse"></div>
          </div>
          <div v-else class="space-y-0.5 pb-2">
            <button v-for="coin in marketCap" :key="coin.symbol"
                    @click="$emit('select', coin.yf_ticker, coin)"
                    :class="['w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-left transition-all duration-150',
                             coin.yf_ticker === selected ? 'bg-amber-500/10 border border-amber-500/30' : 'hover:bg-[#131a2a] border border-transparent']">
              <div class="min-w-0 flex items-center gap-2">
                <span class="text-[8px] text-[#3d4a5c] font-mono w-3">#{{ coin.market_cap_rank }}</span>
                <img :src="coin.image" class="w-5 h-5 rounded-full flex-shrink-0" :alt="coin.symbol" />
                <div>
                  <div class="text-xs font-semibold text-[#e1e7ef]">{{ coin.symbol }}</div>
                  <div class="text-[10px] text-[#5a6478] truncate max-w-[90px]">{{ coin.name }}</div>
                </div>
              </div>
              <div class="text-right flex-shrink-0 ml-2">
                <div class="text-xs font-mono font-medium text-[#e1e7ef]">${{ formatPrice(coin.current_price) }}</div>
                <div :class="['text-[10px] font-mono', (coin.price_change_pct_24h ?? 0) >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]']">
                  {{ (coin.price_change_pct_24h ?? 0) >= 0 ? '+' : '' }}{{ (coin.price_change_pct_24h ?? 0).toFixed(2) }}%
                </div>
              </div>
            </button>
          </div>
        </div>
      </section>

      <div class="border-t border-[#1e2a3a]"></div>

      <!-- Gainers -->
      <section>
        <button @click="sections.gainers = !sections.gainers"
                class="w-full flex items-center justify-between py-2 px-1">
          <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#00d26a] flex items-center gap-1.5">
            <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/></svg>
            Top Gainers
            <span v-if="gainers.length" class="text-[8px] text-[#00d26a]/60">({{ gainers.length }})</span>
          </h3>
          <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform duration-200', sections.gainers ? 'rotate-0' : '-rotate-90']"
               fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
        </button>
        <div v-show="sections.gainers">
          <div v-if="loading" class="space-y-1 pb-2">
            <div v-for="i in 4" :key="i" class="h-10 bg-[#131a2a] rounded-lg animate-pulse"></div>
          </div>
          <div v-else class="space-y-0.5 pb-2">
            <button v-for="coin in gainers" :key="coin.symbol"
                    @click="$emit('select', coin.yf_ticker, coin)"
                    :class="['w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-left transition-all duration-150',
                             coin.yf_ticker === selected ? 'bg-amber-500/10 border border-amber-500/30' : 'hover:bg-[#131a2a] border border-transparent']">
              <div class="min-w-0 flex items-center gap-2">
                <img :src="coin.image" class="w-5 h-5 rounded-full flex-shrink-0" :alt="coin.symbol" />
                <div>
                  <div class="text-xs font-semibold text-[#e1e7ef]">{{ coin.symbol }}</div>
                  <div class="text-[10px] text-[#5a6478] truncate max-w-[90px]">{{ coin.name }}</div>
                </div>
              </div>
              <div class="text-right flex-shrink-0 ml-2">
                <div class="text-xs font-mono font-medium text-[#e1e7ef]">${{ formatPrice(coin.current_price) }}</div>
                <div class="text-[10px] font-mono text-[#00d26a]">+{{ (coin.price_change_pct_24h ?? 0).toFixed(2) }}%</div>
              </div>
            </button>
          </div>
        </div>
      </section>

      <div class="border-t border-[#1e2a3a]"></div>

      <!-- Losers -->
      <section>
        <button @click="sections.losers = !sections.losers"
                class="w-full flex items-center justify-between py-2 px-1">
          <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#ff4757] flex items-center gap-1.5">
            <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 17h8m0 0V9m0 8l-8-8-4 4-6-6"/></svg>
            Top Losers
            <span v-if="losers.length" class="text-[8px] text-[#ff4757]/60">({{ losers.length }})</span>
          </h3>
          <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform duration-200', sections.losers ? 'rotate-0' : '-rotate-90']"
               fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
        </button>
        <div v-show="sections.losers">
          <div v-if="loading" class="space-y-1 pb-2">
            <div v-for="i in 4" :key="i" class="h-10 bg-[#131a2a] rounded-lg animate-pulse"></div>
          </div>
          <div v-else class="space-y-0.5 pb-2">
            <button v-for="coin in losers" :key="coin.symbol"
                    @click="$emit('select', coin.yf_ticker, coin)"
                    :class="['w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-left transition-all duration-150',
                             coin.yf_ticker === selected ? 'bg-amber-500/10 border border-amber-500/30' : 'hover:bg-[#131a2a] border border-transparent']">
              <div class="min-w-0 flex items-center gap-2">
                <img :src="coin.image" class="w-5 h-5 rounded-full flex-shrink-0" :alt="coin.symbol" />
                <div>
                  <div class="text-xs font-semibold text-[#e1e7ef]">{{ coin.symbol }}</div>
                  <div class="text-[10px] text-[#5a6478] truncate max-w-[90px]">{{ coin.name }}</div>
                </div>
              </div>
              <div class="text-right flex-shrink-0 ml-2">
                <div class="text-xs font-mono font-medium text-[#e1e7ef]">${{ formatPrice(coin.current_price) }}</div>
                <div class="text-[10px] font-mono text-[#ff4757]">{{ (coin.price_change_pct_24h ?? 0).toFixed(2) }}%</div>
              </div>
            </button>
          </div>
        </div>
      </section>

    </div>
  </aside>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue'
import { fetchCryptoMarkets } from '../api'

defineProps({
  collapsed: { type: Boolean, default: false },
  selected: { type: String, default: '' },
})
defineEmits(['select'])

const loading = ref(true)
const marketCap = ref([])
const gainers = ref([])
const losers = ref([])

const sections = reactive({ mcap: true, gainers: true, losers: false })

let refreshTimer = null

function formatPrice(val) {
  if (val == null) return '0.00'
  if (val >= 1) return val.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  if (val >= 0.01) return val.toFixed(4)
  return val.toFixed(6)
}

async function load() {
  try {
    const data = await fetchCryptoMarkets()
    marketCap.value = data.market_cap || []
    gainers.value = data.gainers || []
    losers.value = data.losers || []
  } catch { /* ignore */ }
  finally { loading.value = false }
}

onMounted(() => {
  load()
  refreshTimer = setInterval(load, 5 * 60 * 1000)
})

onBeforeUnmount(() => clearInterval(refreshTimer))
</script>

<style scoped>
.sidebar-scroll::-webkit-scrollbar { width: 4px; }
.sidebar-scroll::-webkit-scrollbar-track { background: transparent; }
.sidebar-scroll::-webkit-scrollbar-thumb { background: #1e2a3a; border-radius: 4px; }
.sidebar-scroll::-webkit-scrollbar-thumb:hover { background: #2d3a4a; }
</style>
