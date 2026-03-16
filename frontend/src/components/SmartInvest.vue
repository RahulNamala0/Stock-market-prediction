<template>
  <div class="space-y-6">
    <!-- Header + Input -->
    <div class="bg-gradient-to-br from-[#0f1520] to-[#131a2a] border border-[#1e2a3a] rounded-2xl p-6">
      <div class="flex-1 mb-2">
        <h2 class="text-xl font-bold text-white mb-1">Smart Portfolio Builder</h2>
        <p class="text-sm text-[#8892a4]">
          AI builds an optimized portfolio for your
          <span class="text-blue-400 font-medium">{{ profileLabel }}</span> account based on live market data.
        </p>
      </div>

      <!-- Inputs row -->
      <div class="flex flex-wrap items-end gap-3">
        <div>
          <label class="text-[9px] font-semibold tracking-widest uppercase text-[#5a6478] block mb-1">Amount</label>
          <div class="relative">
            <span class="absolute left-3 top-1/2 -translate-y-1/2 text-[#5a6478] font-mono text-sm">$</span>
            <input v-model.number="amount" type="number" min="10" step="50"
                   placeholder="500"
                   @keydown.enter="calculate"
                   class="w-36 h-10 pl-7 pr-3 rounded-lg bg-[#0a0f18] border border-[#1e2a3a] text-sm text-white
                          font-mono focus:outline-none focus:border-blue-500/50 focus:ring-1 focus:ring-blue-500/20" />
          </div>
        </div>
        <div>
          <label class="text-[9px] font-semibold tracking-widest uppercase text-[#5a6478] block mb-1">
            Positions <span class="text-[#3d4a5c]">(0 = auto)</span>
          </label>
          <div class="flex items-center gap-2">
            <button @click="positions = Math.max(0, positions - 1)"
                    class="w-8 h-10 rounded-lg bg-[#0a0f18] border border-[#1e2a3a] text-[#8892a4] hover:text-white hover:border-[#3d4a5c] text-lg font-mono transition-colors">-</button>
            <div class="w-10 h-10 rounded-lg bg-[#0a0f18] border border-[#1e2a3a] flex items-center justify-center">
              <span class="text-sm font-mono text-white">{{ positions || 'Auto' }}</span>
            </div>
            <button @click="positions = Math.min(15, positions + 1)"
                    class="w-8 h-10 rounded-lg bg-[#0a0f18] border border-[#1e2a3a] text-[#8892a4] hover:text-white hover:border-[#3d4a5c] text-lg font-mono transition-colors">+</button>
          </div>
        </div>
        <button @click="calculate"
                :disabled="!amount || amount < 10 || loading"
                :class="['h-10 px-6 rounded-lg text-sm font-semibold transition-all',
                         amount && amount >= 10 && !loading
                           ? 'bg-blue-500 hover:bg-blue-600 text-white'
                           : 'bg-[#1e2a3a] text-[#5a6478] cursor-not-allowed']">
          <span v-if="loading" class="flex items-center gap-2">
            <div class="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
            Building...
          </span>
          <span v-else>Build Portfolio</span>
        </button>
      </div>

      <!-- Quick amount presets -->
      <div class="flex flex-wrap gap-2 mt-4">
        <button v-for="preset in presets" :key="preset"
                @click="amount = preset; calculate()"
                :class="['px-3 py-1.5 rounded-lg text-xs font-mono transition-all border',
                         amount === preset
                           ? 'bg-blue-500/15 text-blue-400 border-blue-500/30'
                           : 'bg-[#0a0f18] text-[#8892a4] border-[#1e2a3a] hover:border-[#3d4a5c]']">
          ${{ preset.toLocaleString() }}
        </button>
      </div>
    </div>

    <!-- Loading state -->
    <div v-if="loading" class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
      <div v-for="i in 8" :key="i" class="h-44 bg-[#0f1520] border border-[#1e2a3a] rounded-xl animate-pulse"></div>
    </div>

    <!-- Results -->
    <template v-if="!loading && allocations.length">
      <!-- Summary bar -->
      <div class="flex items-center justify-between bg-[#0f1520] border border-[#1e2a3a] rounded-xl px-5 py-3">
        <div class="flex items-center gap-6">
          <div>
            <div class="text-[9px] font-semibold tracking-widest uppercase text-[#5a6478]">Total Invested</div>
            <div class="text-lg font-bold font-mono text-white">${{ result.total?.toLocaleString() }}</div>
          </div>
          <div>
            <div class="text-[9px] font-semibold tracking-widest uppercase text-[#5a6478]">Positions</div>
            <div class="text-lg font-bold font-mono text-white">{{ allocations.length }}</div>
          </div>
          <div>
            <div class="text-[9px] font-semibold tracking-widest uppercase text-[#5a6478]">Strategy</div>
            <div class="text-sm font-semibold text-blue-400">{{ strategyLabel }}</div>
          </div>
        </div>
        <div v-if="result.tip" class="hidden lg:flex items-start gap-2 max-w-md">
          <svg class="w-4 h-4 text-amber-400 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/></svg>
          <p class="text-[10px] text-amber-200/70 leading-relaxed">{{ result.tip }}</p>
        </div>
      </div>

      <!-- Allocation boxes grid -->
      <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        <button v-for="alloc in allocations" :key="alloc.ticker"
                @click="$emit('select-stock', alloc.ticker)"
                class="group bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-4 text-left
                       hover:border-blue-500/40 hover:bg-blue-500/5 transition-all duration-200 relative overflow-hidden">
          <!-- Percentage bar background -->
          <div class="absolute bottom-0 left-0 h-1 bg-gradient-to-r from-blue-500/40 to-cyan-500/40 transition-all"
               :style="{ width: alloc.pct + '%' }"></div>

          <!-- Header -->
          <div class="flex items-center justify-between mb-3">
            <div class="flex items-center gap-1.5">
              <span class="text-sm font-bold text-white group-hover:text-blue-400 transition-colors">{{ alloc.ticker }}</span>
              <span v-if="alloc.is_etf" class="etf-badge">ETF</span>
            </div>
            <span class="text-[8px] font-bold px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-400">+{{ alloc.score }}</span>
          </div>

          <!-- Company name -->
          <div class="text-[10px] text-[#5a6478] truncate mb-3">{{ alloc.name }}</div>

          <!-- Allocation amount -->
          <div class="mb-2">
            <div class="text-xl font-bold font-mono text-white">${{ alloc.amount.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) }}</div>
            <div class="text-[10px] text-[#5a6478] font-mono">{{ alloc.pct }}% of portfolio</div>
          </div>

          <!-- Shares + Price -->
          <div class="flex items-center justify-between text-[10px]">
            <span class="text-[#8892a4] font-mono">~{{ alloc.shares }} shares</span>
            <span class="text-[#5a6478] font-mono">@ ${{ alloc.price?.toFixed(2) }}</span>
          </div>

          <!-- Momentum -->
          <div class="flex items-center justify-between mt-2 pt-2 border-t border-[#1e2a3a]/50">
            <span class="text-[9px] text-[#5a6478]">20d momentum</span>
            <span :class="['text-[10px] font-mono font-semibold', alloc.momentum_20d >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]']">
              {{ alloc.momentum_20d >= 0 ? '+' : '' }}{{ alloc.momentum_20d }}%
            </span>
          </div>

          <!-- Click hint -->
          <div class="absolute top-3 right-3 opacity-0 group-hover:opacity-100 transition-opacity">
            <svg class="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
            </svg>
          </div>
        </button>
      </div>

      <!-- Pie chart visual -->
      <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5">
        <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#5a6478] mb-4">Allocation Breakdown</h3>
        <div class="flex flex-wrap gap-3">
          <div v-for="alloc in allocations" :key="alloc.ticker + '-bar'"
               class="flex items-center gap-2">
            <div class="w-3 h-3 rounded-sm" :style="{ background: getColor(alloc.ticker) }"></div>
            <span class="text-xs text-[#e1e7ef] font-medium">{{ alloc.ticker }}</span>
            <span class="text-xs text-[#5a6478] font-mono">${{ alloc.amount.toFixed(0) }}</span>
            <span class="text-[10px] text-[#3d4a5c] font-mono">({{ alloc.pct }}%)</span>
          </div>
        </div>
        <!-- Bar chart -->
        <div class="flex h-6 rounded-lg overflow-hidden mt-3 border border-[#1e2a3a]">
          <div v-for="alloc in allocations" :key="alloc.ticker + '-segment'"
               :style="{ width: alloc.pct + '%', background: getColor(alloc.ticker) }"
               class="relative group/seg cursor-pointer transition-opacity hover:opacity-80"
               @click="$emit('select-stock', alloc.ticker)">
            <div class="absolute inset-0 flex items-center justify-center opacity-0 group-hover/seg:opacity-100 transition-opacity">
              <span class="text-[8px] font-bold text-white drop-shadow">{{ alloc.ticker }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Disclaimer -->
      <p class="text-[9px] text-[#3d4a5c] text-center leading-relaxed">
        This is AI-generated guidance, not financial advice. Always do your own research before investing.
        Past performance does not guarantee future results.
      </p>
    </template>

    <!-- Empty state -->
    <div v-if="!loading && !allocations.length && hasSearched" class="flex flex-col items-center justify-center py-16">
      <svg class="w-12 h-12 text-[#3d4a5c] mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
      </svg>
      <p class="text-sm text-[#5a6478]">Enter an amount and click Build Portfolio</p>
    </div>

    <!-- Welcome state -->
    <div v-if="!loading && !allocations.length && !hasSearched" class="space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5 text-center">
          <div class="w-10 h-10 rounded-xl bg-blue-500/10 flex items-center justify-center mx-auto mb-3">
            <svg class="w-5 h-5 text-blue-400" fill="currentColor" viewBox="0 0 20 20"><path d="M10 2a1 1 0 011 1v1.323l3.954 1.582 1.599-.8a1 1 0 01.894 1.79l-1.233.616 1.738 5.42a1 1 0 01-.285 1.05A3.989 3.989 0 0114 15a3.989 3.989 0 01-3.667-1.019 1 1 0 01-.285-1.05l1.715-5.349L10 6.917l-1.763.665 1.715 5.349a1 1 0 01-.285 1.05A3.989 3.989 0 016 15a3.989 3.989 0 01-3.667-1.019 1 1 0 01-.285-1.05l1.738-5.42-1.233-.617a1 1 0 01.894-1.788l1.599.799L9 4.323V3a1 1 0 011-1z"/></svg>
          </div>
          <h3 class="text-sm font-semibold text-white mb-1">AI-Powered</h3>
          <p class="text-[11px] text-[#8892a4]">Uses technical analysis, momentum, and market signals to pick the best allocations</p>
        </div>
        <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5 text-center">
          <div class="w-10 h-10 rounded-xl bg-emerald-500/10 flex items-center justify-center mx-auto mb-3">
            <svg class="w-5 h-5 text-emerald-400" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M4 4a2 2 0 00-2 2v4a2 2 0 002 2V6h10a2 2 0 00-2-2H4zm2 6a2 2 0 012-2h8a2 2 0 012 2v4a2 2 0 01-2 2H8a2 2 0 01-2-2v-4zm6 4a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"/></svg>
          </div>
          <h3 class="text-sm font-semibold text-white mb-1">Account-Aware</h3>
          <p class="text-[11px] text-[#8892a4]">Optimized for your account type — Roth IRA, 401(k), taxable, or HSA</p>
        </div>
        <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5 text-center">
          <div class="w-10 h-10 rounded-xl bg-amber-500/10 flex items-center justify-center mx-auto mb-3">
            <svg class="w-5 h-5 text-amber-400" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M12 7a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0V8.414l-4.293 4.293a1 1 0 01-1.414 0L8 10.414l-4.293 4.293a1 1 0 01-1.414-1.414l5-5a1 1 0 011.414 0L11 10.586 14.586 7H12z" clip-rule="evenodd"/></svg>
          </div>
          <h3 class="text-sm font-semibold text-white mb-1">Diversified</h3>
          <p class="text-[11px] text-[#8892a4]">Automatically spreads across stocks &amp; ETFs for balanced risk</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { fetchAllocation } from '../api'

const props = defineProps({ accountType: { type: String, default: 'individual' } })
const emit = defineEmits(['select-stock'])

const amount = ref(null)
const positions = ref(0)
const loading = ref(false)
const allocations = ref([])
const result = ref({})
const hasSearched = ref(false)

watch(() => props.accountType, () => {
  if (allocations.value.length && amount.value >= 10) {
    calculate()
  }
})

const presets = [100, 500, 1000, 2500, 5000, 10000]

const COLORS = [
  '#3b82f6', '#22d3ee', '#10b981', '#f59e0b', '#ef4444',
  '#8b5cf6', '#ec4899', '#14b8a6', '#f97316', '#6366f1',
]

const profileLabels = {
  individual: 'Individual', roth_ira: 'Roth IRA', traditional_ira: 'Traditional IRA',
  '401k': '401(k)', hsa: 'HSA',
}
const profileLabel = computed(() => profileLabels[props.accountType] || 'Individual')

const strategyLabels = {
  growth: 'Growth', aggressive_growth: 'Aggressive Growth',
  income: 'Income Focus', steady_growth: 'Steady Growth',
}
const strategyLabel = computed(() => strategyLabels[result.value?.strategy] || 'Growth')

function getColor(ticker) {
  const idx = allocations.value.findIndex(a => a.ticker === ticker)
  return COLORS[idx % COLORS.length]
}

async function calculate() {
  if (!amount.value || amount.value < 10) return
  loading.value = true
  hasSearched.value = true
  try {
    const data = await fetchAllocation(amount.value, props.accountType, positions.value)
    allocations.value = data.allocations || []
    result.value = data
  } catch {
    allocations.value = []
  }
  loading.value = false
}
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
</style>
