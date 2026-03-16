<template>
  <aside :class="['bg-[#0f1520] border-r border-[#1e2a3a] flex flex-col overflow-hidden transition-all duration-300 ease-in-out',
                   collapsed ? 'w-0 opacity-0' : 'w-72 opacity-100']">
    <div class="flex-1 overflow-y-auto p-3 space-y-1 sidebar-scroll" v-show="!collapsed">

      <!-- ── Account Info Card ── -->
      <section v-if="profile" class="pb-1">
        <div class="bg-gradient-to-br from-[#131a2a] to-[#0f1520] border border-[#1e2a3a] rounded-xl p-3">
          <div class="flex items-center justify-between mb-1.5">
            <span class="text-[9px] font-semibold tracking-widest uppercase text-[#5a6478]">{{ profile.label }}</span>
            <div class="flex items-center gap-1.5">
              <span :class="['text-[7px] font-bold px-1.5 py-0.5 rounded', riskBadge]">{{ riskLabel }}</span>
              <span class="text-[7px] font-bold px-1.5 py-0.5 rounded bg-blue-500/15 text-blue-400">{{ strategyLabel }}</span>
            </div>
          </div>
          <p class="text-[10px] text-[#8892a4] leading-relaxed">{{ profile.description }}</p>
        </div>
        <div class="mt-2 bg-amber-500/5 border border-amber-500/15 rounded-lg p-2.5">
          <div class="flex items-start gap-2">
            <svg class="w-3.5 h-3.5 text-amber-400 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/></svg>
            <p class="text-[10px] text-amber-200/80 leading-relaxed">{{ profile.tip }}</p>
          </div>
        </div>
      </section>

      <div v-if="profile" class="border-t border-[#1e2a3a]"></div>

      <!-- ── AI Picks (account-aware) ── -->
      <section>
        <button @click="sections.recs = !sections.recs"
                class="w-full flex items-center justify-between py-2 px-1">
          <h3 class="text-[10px] font-semibold tracking-widest uppercase text-emerald-500 flex items-center gap-1.5">
            <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20"><path d="M10 2a1 1 0 011 1v1.323l3.954 1.582 1.599-.8a1 1 0 01.894 1.79l-1.233.616 1.738 5.42a1 1 0 01-.285 1.05A3.989 3.989 0 0114 15a3.989 3.989 0 01-3.667-1.019 1 1 0 01-.285-1.05l1.715-5.349L10 6.917l-1.763.665 1.715 5.349a1 1 0 01-.285 1.05A3.989 3.989 0 016 15a3.989 3.989 0 01-3.667-1.019 1 1 0 01-.285-1.05l1.738-5.42-1.233-.617a1 1 0 01.894-1.788l1.599.799L9 4.323V3a1 1 0 011-1z"/></svg>
            Recommended For You
            <span v-if="recommendations.length" class="text-[8px] text-emerald-400/60">({{ recommendations.length }})</span>
          </h3>
          <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform duration-200', sections.recs ? 'rotate-0' : '-rotate-90']"
               fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
        </button>

        <div v-show="sections.recs">
          <div v-if="recsLoading" class="space-y-1 pb-2">
            <div v-for="i in 4" :key="i" class="h-10 bg-[#131a2a] rounded-lg animate-pulse"></div>
            <p class="text-[9px] text-[#3d4a5c] mt-2 text-center">Scanning stocks &amp; ETFs for your {{ profile?.label || 'account' }}...</p>
          </div>
          <template v-else-if="recommendations.length">
            <div class="space-y-0.5 pb-2">
              <button v-for="rec in recommendations" :key="rec.ticker"
                      @click="selectRec(rec)"
                      :class="['w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-left transition-all duration-150',
                               rec.ticker === selected && showingReason === rec.ticker ? 'bg-emerald-500/10 border border-emerald-500/30' :
                               rec.ticker === selected ? 'bg-blue-500/10 border border-blue-500/30' :
                               'hover:bg-[#131a2a] border border-transparent']">
                <div class="min-w-0">
                  <div class="flex items-center gap-1.5">
                    <div class="text-xs font-semibold text-[#e1e7ef]">{{ rec.ticker }}</div>
                    <div v-if="rec.is_etf" class="etf-badge">ETF</div>
                    <div class="text-[8px] font-bold px-1 py-0 rounded bg-emerald-500/15 text-emerald-400">+{{ rec.score }}</div>
                  </div>
                  <div class="text-[10px] text-[#5a6478] truncate max-w-[120px]">{{ rec.name }}</div>
                </div>
                <div class="text-right flex-shrink-0 ml-2">
                  <div class="text-xs font-mono font-medium text-[#e1e7ef]">${{ rec.price?.toFixed(2) }}</div>
                  <div :class="['text-[10px] font-mono', rec.momentum_20d >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]']">
                    {{ rec.momentum_20d >= 0 ? '+' : '' }}{{ rec.momentum_20d }}%
                  </div>
                </div>
              </button>
            </div>
            <transition name="slide">
              <div v-if="activeRec" class="mb-2 bg-[#131a2a] border border-emerald-500/20 rounded-xl p-3 space-y-2">
                <div class="flex items-center justify-between">
                  <h4 class="text-[10px] font-semibold tracking-widest uppercase text-emerald-400">Why {{ activeRec.ticker }}?</h4>
                  <button @click="activeRec = null; showingReason = ''" class="text-[#5a6478] hover:text-white text-xs">x</button>
                </div>
                <ul class="space-y-1.5">
                  <li v-for="(reason, i) in activeRec.reasons" :key="i" class="flex items-start gap-2 text-[11px] text-[#c0c8d8]">
                    <span class="text-emerald-400 mt-0.5 flex-shrink-0">&#x2713;</span>
                    <span>{{ reason }}</span>
                  </li>
                </ul>
                <div class="flex items-center gap-3 pt-1 text-[10px] text-[#5a6478] font-mono">
                  <span>RSI: {{ activeRec.rsi }}</span>
                  <span>Vol: {{ activeRec.volatility }}%</span>
                </div>
              </div>
            </transition>
          </template>
          <p v-else class="text-[9px] text-[#3d4a5c] text-center py-2">No recommendations yet</p>
        </div>
      </section>

      <div class="border-t border-[#1e2a3a]"></div>

      <!-- ── Top ETFs ── -->
      <section>
        <button @click="sections.etfs = !sections.etfs"
                class="w-full flex items-center justify-between py-2 px-1">
          <h3 class="text-[10px] font-semibold tracking-widest uppercase text-cyan-400 flex items-center gap-1.5">
            <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M4 4a2 2 0 00-2 2v4a2 2 0 002 2V6h10a2 2 0 00-2-2H4zm2 6a2 2 0 012-2h8a2 2 0 012 2v4a2 2 0 01-2 2H8a2 2 0 01-2-2v-4zm6 4a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"/></svg>
            Top ETFs
            <span v-if="etfs.length" class="text-[8px] text-cyan-400/60">({{ etfs.length }})</span>
          </h3>
          <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform duration-200', sections.etfs ? 'rotate-0' : '-rotate-90']"
               fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
        </button>
        <div v-show="sections.etfs">
          <div v-if="etfLoading" class="space-y-1 pb-2">
            <div v-for="i in 5" :key="i" class="h-9 bg-[#131a2a] rounded-lg animate-pulse"></div>
            <p class="text-[9px] text-[#3d4a5c] mt-2 text-center">Loading ETFs...</p>
          </div>
          <div v-else class="space-y-0.5 pb-2">
            <button v-for="stock in etfs" :key="stock.ticker"
                    @click="$emit('select', stock.ticker)"
                    :class="['w-full flex items-center justify-between px-3 py-2 rounded-lg text-left transition-all duration-150',
                             stock.ticker === selected ? 'bg-blue-500/10 border border-blue-500/30' : 'hover:bg-[#131a2a] border border-transparent']">
              <div class="min-w-0">
                <div class="flex items-center gap-1.5">
                  <div class="text-xs font-semibold text-[#e1e7ef] truncate">{{ stock.ticker }}</div>
                  <div class="etf-badge">ETF</div>
                </div>
                <div class="text-[10px] text-[#5a6478] truncate max-w-[120px]">{{ stock.name }}</div>
              </div>
              <div class="text-right flex-shrink-0 ml-2">
                <div class="text-xs font-mono font-medium text-[#e1e7ef]">${{ stock.price?.toFixed(2) }}</div>
                <div :class="['text-[10px] font-mono font-semibold', stock.day_change >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]']">
                  {{ stock.day_change >= 0 ? '+' : '' }}{{ stock.day_change?.toFixed(2) }}%
                </div>
              </div>
            </button>
            <p v-if="!etfs.length" class="text-[9px] text-[#3d4a5c] text-center py-2">No data yet</p>
          </div>
        </div>
      </section>

      <div class="border-t border-[#1e2a3a]"></div>

      <!-- ── Top Gainers ── -->
      <section>
        <button @click="sections.gainers = !sections.gainers"
                class="w-full flex items-center justify-between py-2 px-1">
          <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#00d26a] flex items-center gap-1.5">
            <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M12 7a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0V8.414l-4.293 4.293a1 1 0 01-1.414 0L8 10.414l-4.293 4.293a1 1 0 01-1.414-1.414l5-5a1 1 0 011.414 0L11 10.586 14.586 7H12z" clip-rule="evenodd"/></svg>
            Top Gainers Today
            <span v-if="gainers.length" class="text-[8px] text-[#00d26a]/60">({{ gainers.length }})</span>
          </h3>
          <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform duration-200', sections.gainers ? 'rotate-0' : '-rotate-90']"
               fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
        </button>
        <div v-show="sections.gainers">
          <div v-if="perfLoading" class="space-y-1 pb-2">
            <div v-for="i in 5" :key="i" class="h-9 bg-[#131a2a] rounded-lg animate-pulse"></div>
          </div>
          <div v-else class="space-y-0.5 pb-2">
            <button v-for="stock in gainers" :key="stock.ticker"
                    @click="$emit('select', stock.ticker)"
                    :class="['w-full flex items-center justify-between px-3 py-2 rounded-lg text-left transition-all duration-150',
                             stock.ticker === selected ? 'bg-blue-500/10 border border-blue-500/30' : 'hover:bg-[#131a2a] border border-transparent']">
              <div class="min-w-0">
                <div class="flex items-center gap-1.5">
                  <div class="text-xs font-semibold text-[#e1e7ef] truncate">{{ stock.ticker }}</div>
                  <div v-if="stock.is_etf" class="etf-badge">ETF</div>
                </div>
                <div class="text-[10px] text-[#5a6478] truncate max-w-[120px]">{{ stock.name }}</div>
              </div>
              <div class="text-right flex-shrink-0 ml-2">
                <div class="text-xs font-mono font-medium text-[#e1e7ef]">${{ stock.price?.toFixed(2) }}</div>
                <div class="text-[10px] font-mono font-semibold text-[#00d26a]">+{{ stock.day_change?.toFixed(2) }}%</div>
              </div>
            </button>
            <p v-if="!gainers.length" class="text-[9px] text-[#3d4a5c] text-center py-2">No data yet</p>
          </div>
        </div>
      </section>

      <div class="border-t border-[#1e2a3a]"></div>

      <!-- ── Largest by Market Cap ── -->
      <section>
        <button @click="sections.cap = !sections.cap"
                class="w-full flex items-center justify-between py-2 px-1">
          <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#5a6478] flex items-center gap-1.5">
            <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20"><path d="M2 11a1 1 0 011-1h2a1 1 0 011 1v5a1 1 0 01-1 1H3a1 1 0 01-1-1v-5zm6-4a1 1 0 011-1h2a1 1 0 011 1v9a1 1 0 01-1 1H9a1 1 0 01-1-1V7zm6-3a1 1 0 011-1h2a1 1 0 011 1v12a1 1 0 01-1 1h-2a1 1 0 01-1-1V4z"/></svg>
            Largest by Market Cap
            <span v-if="marketCap.length" class="text-[8px] text-[#5a6478]/60">({{ marketCap.length }})</span>
          </h3>
          <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform duration-200', sections.cap ? 'rotate-0' : '-rotate-90']"
               fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
        </button>
        <div v-show="sections.cap">
          <div v-if="perfLoading" class="space-y-1 pb-2">
            <div v-for="i in 5" :key="i" class="h-9 bg-[#131a2a] rounded-lg animate-pulse"></div>
          </div>
          <div v-else class="space-y-0.5 pb-2">
            <button v-for="stock in marketCap" :key="stock.ticker"
                    @click="$emit('select', stock.ticker)"
                    :class="['w-full flex items-center justify-between px-3 py-2 rounded-lg text-left transition-all duration-150',
                             stock.ticker === selected ? 'bg-blue-500/10 border border-blue-500/30' : 'hover:bg-[#131a2a] border border-transparent']">
              <div class="min-w-0">
                <div class="flex items-center gap-1.5">
                  <div class="text-xs font-semibold text-[#e1e7ef] truncate">{{ stock.ticker }}</div>
                  <div v-if="stock.is_etf" class="etf-badge">ETF</div>
                </div>
                <div class="text-[10px] text-[#5a6478] truncate max-w-[120px]">{{ stock.name }}</div>
              </div>
              <div class="text-right flex-shrink-0 ml-2">
                <div class="text-xs font-mono font-medium text-[#e1e7ef]">${{ stock.price?.toFixed(2) }}</div>
                <div :class="['text-[10px] font-mono font-semibold', stock.day_change >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]']">
                  {{ stock.day_change >= 0 ? '+' : '' }}{{ stock.day_change?.toFixed(2) }}%
                </div>
              </div>
            </button>
            <p v-if="!marketCap.length" class="text-[9px] text-[#3d4a5c] text-center py-2">No data yet</p>
          </div>
        </div>
      </section>

      <div class="border-t border-[#1e2a3a]"></div>

      <!-- ── Top Losers ── -->
      <section>
        <button @click="sections.losers = !sections.losers"
                class="w-full flex items-center justify-between py-2 px-1">
          <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#ff4757] flex items-center gap-1.5">
            <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M12 13a1 1 0 100 2h5a1 1 0 001-1V9a1 1 0 10-2 0v2.586l-4.293-4.293a1 1 0 00-1.414 0L8 9.586 3.707 5.293a1 1 0 00-1.414 1.414l5 5a1 1 0 001.414 0L11 9.414 14.586 13H12z" clip-rule="evenodd"/></svg>
            Top Losers Today
            <span v-if="losers.length" class="text-[8px] text-[#ff4757]/60">({{ losers.length }})</span>
          </h3>
          <svg :class="['w-3.5 h-3.5 text-[#5a6478] transition-transform duration-200', sections.losers ? 'rotate-0' : '-rotate-90']"
               fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
        </button>
        <div v-show="sections.losers">
          <div v-if="perfLoading" class="space-y-1 pb-2">
            <div v-for="i in 5" :key="i" class="h-9 bg-[#131a2a] rounded-lg animate-pulse"></div>
          </div>
          <div v-else class="space-y-0.5 pb-2">
            <button v-for="stock in losers" :key="stock.ticker"
                    @click="$emit('select', stock.ticker)"
                    :class="['w-full flex items-center justify-between px-3 py-2 rounded-lg text-left transition-all duration-150',
                             stock.ticker === selected ? 'bg-blue-500/10 border border-blue-500/30' : 'hover:bg-[#131a2a] border border-transparent']">
              <div class="min-w-0">
                <div class="flex items-center gap-1.5">
                  <div class="text-xs font-semibold text-[#e1e7ef] truncate">{{ stock.ticker }}</div>
                  <div v-if="stock.is_etf" class="etf-badge">ETF</div>
                </div>
                <div class="text-[10px] text-[#5a6478] truncate max-w-[120px]">{{ stock.name }}</div>
              </div>
              <div class="text-right flex-shrink-0 ml-2">
                <div class="text-xs font-mono font-medium text-[#e1e7ef]">${{ stock.price?.toFixed(2) }}</div>
                <div class="text-[10px] font-mono font-semibold text-[#ff4757]">{{ stock.day_change?.toFixed(2) }}%</div>
              </div>
            </button>
            <p v-if="!losers.length" class="text-[9px] text-[#3d4a5c] text-center py-2">No data yet</p>
          </div>
        </div>
      </section>

    </div>

    <!-- Footer -->
    <div class="border-t border-[#1e2a3a] px-3 py-2 text-center" v-show="!collapsed">
      <p class="text-[9px] text-[#3d4a5c]">Data: Yahoo Finance &bull; Forecast: Prophet + Monte Carlo</p>
    </div>
  </aside>
</template>

<script setup>
import { ref, reactive, watch, onMounted, computed } from 'vue'
import { fetchTopPerformers, fetchRecommendations, fetchTopETFs } from '../api'

const props = defineProps({
  collapsed: Boolean,
  selected: String,
  accountType: { type: String, default: 'individual' },
})
const emit = defineEmits(['select'])

const sections = reactive({
  recs: true,
  etfs: true,
  gainers: true,
  cap: false,
  losers: false,
})

const perfLoading = ref(true)
const recsLoading = ref(true)
const etfLoading = ref(true)
const gainers = ref([])
const marketCap = ref([])
const losers = ref([])
const etfs = ref([])
const recommendations = ref([])
const profile = ref(null)
const activeRec = ref(null)
const showingReason = ref('')

const riskBadge = computed(() => {
  const r = profile.value?.risk
  if (r === 'higher') return 'bg-red-500/15 text-red-400'
  if (r === 'low_to_moderate') return 'bg-emerald-500/15 text-emerald-400'
  return 'bg-amber-500/15 text-amber-400'
})

const riskLabel = computed(() => {
  const map = { higher: 'Higher Risk', moderate: 'Moderate Risk', low_to_moderate: 'Lower Risk' }
  return map[profile.value?.risk] || 'Moderate Risk'
})

const strategyLabel = computed(() => {
  const map = {
    growth: 'Growth', aggressive_growth: 'Aggressive Growth',
    income: 'Income Focus', steady_growth: 'Steady Growth',
  }
  return map[profile.value?.strategy] || 'Growth'
})

function selectRec(rec) {
  if (showingReason.value === rec.ticker) {
    activeRec.value = null
    showingReason.value = ''
    emit('select', rec.ticker)
  } else {
    activeRec.value = rec
    showingReason.value = rec.ticker
    emit('select', rec.ticker)
  }
}

async function loadPerformers() {
  try {
    const data = await fetchTopPerformers()
    gainers.value = data.top_gainers || []
    marketCap.value = data.top_market_cap || []
    losers.value = data.top_losers || []
  } catch { /* empty */ }
  perfLoading.value = false
}

async function loadRecs() {
  recsLoading.value = true
  activeRec.value = null
  showingReason.value = ''
  try {
    const data = await fetchRecommendations(props.accountType)
    recommendations.value = data.picks || []
    profile.value = data.profile || null
  } catch { /* empty */ }
  recsLoading.value = false
  if (!recommendations.value.length) {
    setTimeout(() => loadRecs(), 10000)
  }
}

async function loadETFs() {
  try {
    const data = await fetchTopETFs()
    etfs.value = data || []
  } catch { /* empty */ }
  etfLoading.value = false
  if (!etfs.value.length) {
    setTimeout(async () => {
      etfLoading.value = true
      await loadETFs()
    }, 10000)
  }
}

watch(() => props.accountType, () => {
  loadRecs()
})

onMounted(() => {
  loadPerformers()
  loadRecs()
  loadETFs()
})
</script>

<style scoped>
.etf-badge {
  font-size: 7px;
  font-weight: 700;
  letter-spacing: 0.05em;
  padding: 1px 4px;
  border-radius: 3px;
  background: rgba(34, 211, 238, 0.12);
  color: #22d3ee;
  flex-shrink: 0;
}
.sidebar-scroll::-webkit-scrollbar {
  width: 4px;
}
.sidebar-scroll::-webkit-scrollbar-track {
  background: transparent;
}
.sidebar-scroll::-webkit-scrollbar-thumb {
  background: #1e2a3a;
  border-radius: 2px;
}
.slide-enter-active, .slide-leave-active {
  transition: all 0.2s ease;
}
.slide-enter-from, .slide-leave-to {
  opacity: 0;
  max-height: 0;
  overflow: hidden;
}
.slide-enter-to, .slide-leave-from {
  opacity: 1;
  max-height: 300px;
}
</style>
