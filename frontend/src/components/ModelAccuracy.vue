<template>
  <div class="max-w-5xl mx-auto py-6 px-4 space-y-6">
    <!-- Header -->
    <div>
      <h2 class="text-xl font-bold text-white">Model Accuracy Test</h2>
      <p class="text-sm text-[#5a6478] mt-1">
        See how well the AI model would have predicted prices in the past.
        We train on older data and compare predictions against what actually happened.
      </p>
    </div>

    <!-- Controls -->
    <div class="bg-[#1a1f2e] rounded-xl border border-[#2a3040] p-4">
      <div class="flex flex-wrap items-end gap-4">
        <div class="flex-1 min-w-[140px] relative" ref="searchBox">
          <label class="block text-xs font-medium text-[#5a6478] mb-1.5">Ticker</label>
          <input
            v-model="tickerInput"
            @input="onSearchInput"
            @keydown.enter="selectCurrentOrRun"
            @keydown.down.prevent="sugIdx = Math.min(sugIdx + 1, suggestions.length - 1)"
            @keydown.up.prevent="sugIdx = Math.max(sugIdx - 1, 0)"
            @keydown.escape="showSuggestions = false"
            @focus="onSearchFocus"
            class="w-full bg-[#0d1117] border border-[#2a3040] text-white rounded-lg px-3 py-2 text-sm
                   focus:outline-none focus:border-blue-500/50 placeholder-[#3a4050]"
            placeholder="e.g. AAPL, VOO, TSLA"
          />
          <div v-if="showSuggestions && suggestions.length"
               class="absolute top-full mt-1 left-0 right-0 bg-[#131a2a] border border-[#2a3040] rounded-lg shadow-xl overflow-hidden z-50 max-h-52 overflow-y-auto">
            <button v-for="(item, i) in suggestions" :key="item.ticker"
                    @mousedown.prevent="pickSuggestion(item)"
                    :class="['w-full flex items-center gap-3 px-3 py-2 text-left transition-colors',
                             i === sugIdx ? 'bg-blue-500/15' : 'hover:bg-[#1a2236]']">
              <span class="text-xs font-bold text-blue-400 w-14 flex-shrink-0">{{ item.ticker }}</span>
              <span class="text-xs text-[#c0c8d8] truncate">{{ item.name }}</span>
            </button>
          </div>
        </div>

        <div>
          <label class="block text-xs font-medium text-[#5a6478] mb-1.5">Test Window</label>
          <div class="flex gap-1">
            <button
              v-for="w in windows" :key="w.value"
              @click="selectedWindow = w.value"
              :class="['px-3 py-2 text-xs font-medium rounded-lg transition-all border',
                       selectedWindow === w.value
                         ? 'bg-blue-500/20 text-blue-400 border-blue-500/40'
                         : 'bg-[#0d1117] text-[#5a6478] border-[#2a3040] hover:text-[#8892a4] hover:border-[#3a4050]']"
            >
              {{ w.label }}
            </button>
          </div>
        </div>

        <button
          @click="runBacktest"
          :disabled="loading || !tickerInput.trim()"
          :class="['px-5 py-2 rounded-lg text-sm font-semibold transition-all',
                   loading || !tickerInput.trim()
                     ? 'bg-[#2a3040] text-[#5a6478] cursor-not-allowed'
                     : 'bg-blue-600 hover:bg-blue-500 text-white']"
        >
          <span v-if="loading" class="flex items-center gap-2">
            <span class="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></span>
            Running...
          </span>
          <span v-else>Run Backtest</span>
        </button>
      </div>
    </div>

    <!-- Error -->
    <div v-if="error" class="bg-red-500/10 border border-red-500/30 rounded-xl p-4">
      <p class="text-sm text-red-400">{{ error }}</p>
    </div>

    <!-- Results -->
    <template v-if="result && !loading">
      <!-- Summary bar -->
      <div class="bg-[#1a1f2e] rounded-xl border border-[#2a3040] p-4 flex flex-wrap items-center gap-4">
        <div class="flex items-center gap-2">
          <span class="text-sm font-bold text-white">{{ result.ticker }}</span>
          <span :class="['text-xs font-medium px-2 py-0.5 rounded-full',
                         result.overall_direction_correct
                           ? 'bg-emerald-500/20 text-emerald-400'
                           : 'bg-red-500/20 text-red-400']">
            {{ result.overall_direction_correct ? 'Direction Correct' : 'Direction Missed' }}
          </span>
        </div>
        <span class="text-xs text-[#5a6478]">
          Tested {{ result.test_days }} trading days
          <template v-if="result.n_folds > 1"> across {{ result.n_folds }} walk-forward folds</template>
          from {{ result.cutoff_date }}
        </span>
        <span class="text-xs text-[#5a6478]">
          Cutoff: ${{ result.cutoff_price }} &rarr;
          Predicted: ${{ result.end_predicted }} |
          Actual: ${{ result.end_actual }}
        </span>
      </div>

      <!-- Metrics Grid -->
      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        <div v-for="m in metricCards" :key="m.key"
             :class="['bg-[#1a1f2e] rounded-xl border p-4 text-center', m.borderClass]">
          <div :class="['text-2xl font-bold', m.textClass]">{{ m.display }}</div>
          <div class="text-xs text-[#5a6478] mt-1 font-medium">{{ m.label }}</div>
        </div>
      </div>

      <!-- Chart -->
      <div class="bg-[#1a1f2e] rounded-xl border border-[#2a3040] p-4">
        <h3 class="text-xs font-semibold tracking-wider uppercase text-[#5a6478] mb-3">
          Predicted vs Actual Prices
        </h3>
        <div class="h-[400px]">
          <canvas ref="canvas"></canvas>
        </div>
      </div>

      <!-- Beginner Explanations -->
      <div class="bg-[#1a1f2e] rounded-xl border border-[#2a3040] p-5 space-y-4">
        <h3 class="text-sm font-bold text-white flex items-center gap-2">
          <span class="text-blue-400">&#9432;</span>
          What Do These Metrics Mean?
        </h3>
        <div class="grid sm:grid-cols-2 gap-4 text-xs text-[#8892a4] leading-relaxed">
          <div>
            <span class="font-semibold text-white">MAPE (Mean Absolute % Error)</span><br/>
            The average percentage the prediction was off. Lower is better.
            Under 5% is excellent, 5-10% is good, over 15% is poor.
          </div>
          <div>
            <span class="font-semibold text-white">MAE (Mean Absolute Error)</span><br/>
            The average dollar amount the prediction was off per day. For a $200 stock, $5 MAE
            means predictions were about $5 off on average.
          </div>
          <div>
            <span class="font-semibold text-white">RMSE (Root Mean Squared Error)</span><br/>
            Similar to MAE but penalizes big misses more heavily.
            If RMSE is much larger than MAE, there were some very wrong days.
          </div>
          <div>
            <span class="font-semibold text-white">5-Day Direction Accuracy</span><br/>
            How often the model correctly predicted whether the price would go up or down
            over 5-day (weekly) periods. Above 55% is meaningful, above 60% is strong.
          </div>
          <div>
            <span class="font-semibold text-white">Hit Rate</span><br/>
            The percentage of days where the actual price fell inside the model's
            confidence band (the shaded area). 80%+ is good.
          </div>
          <div>
            <span class="font-semibold text-white">Max Error</span><br/>
            The single worst day — the biggest gap between predicted and actual price.
            Helps you understand the model's worst-case scenario.
          </div>
        </div>
      </div>
    </template>

    <!-- Empty state -->
    <div v-if="!result && !loading && !error" class="text-center py-16">
      <div class="text-4xl mb-3 opacity-30">&#128202;</div>
      <p class="text-sm text-[#5a6478]">
        Enter a ticker and click <strong class="text-[#8892a4]">Run Backtest</strong> to test model accuracy.
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { Chart, registerables } from 'chart.js'
import { fetchBacktest, fetchSuggestions } from '../api'

Chart.register(...registerables)

const props = defineProps({
  ticker: String,
})

const windows = [
  { value: '1mo', label: '1 Month' },
  { value: '3mo', label: '3 Months' },
  { value: '6mo', label: '6 Months' },
]

const tickerInput = ref(props.ticker || 'AAPL')
const selectedWindow = ref('3mo')
const loading = ref(false)
const error = ref('')
const result = ref(null)
const canvas = ref(null)
const searchBox = ref(null)
const suggestions = ref([])
const showSuggestions = ref(false)
const sugIdx = ref(-1)
let chartInstance = null
let debounceTimer = null

watch(() => props.ticker, (t) => {
  if (t) tickerInput.value = t
})

function onSearchInput() {
  const q = tickerInput.value.trim()
  sugIdx.value = -1
  if (q.length < 1) { suggestions.value = []; showSuggestions.value = false; return }
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(async () => {
    try {
      suggestions.value = await fetchSuggestions(q)
      showSuggestions.value = true
    } catch { suggestions.value = [] }
  }, 150)
}

function onSearchFocus() {
  if (tickerInput.value.trim().length >= 1 && suggestions.value.length) showSuggestions.value = true
}

function pickSuggestion(item) {
  tickerInput.value = item.ticker
  suggestions.value = []
  showSuggestions.value = false
  runBacktest()
}

function selectCurrentOrRun() {
  if (sugIdx.value >= 0 && suggestions.value[sugIdx.value]) {
    pickSuggestion(suggestions.value[sugIdx.value])
  } else {
    showSuggestions.value = false
    runBacktest()
  }
}

function handleClickOutside(e) {
  if (searchBox.value && !searchBox.value.contains(e.target)) showSuggestions.value = false
}

function gradeColor(val, thresholds) {
  if (val <= thresholds[0]) return { text: 'text-emerald-400', border: 'border-emerald-500/30' }
  if (val <= thresholds[1]) return { text: 'text-yellow-400', border: 'border-yellow-500/30' }
  return { text: 'text-red-400', border: 'border-red-500/30' }
}

function gradeColorReverse(val, thresholds) {
  if (val >= thresholds[1]) return { text: 'text-emerald-400', border: 'border-emerald-500/30' }
  if (val >= thresholds[0]) return { text: 'text-yellow-400', border: 'border-yellow-500/30' }
  return { text: 'text-red-400', border: 'border-red-500/30' }
}

const metricCards = computed(() => {
  if (!result.value) return []
  const m = result.value.metrics
  const mapeG = gradeColor(m.mape, [5, 10])
  const maeG = gradeColor(m.mae, [5, 15])
  const rmseG = gradeColor(m.rmse, [10, 25])
  const dirG = gradeColorReverse(m.direction_accuracy, [50, 55])
  const hitG = gradeColorReverse(m.hit_rate, [70, 85])
  const maxG = gradeColor(m.max_error_pct, [10, 20])
  return [
    { key: 'mape', label: 'MAPE', display: m.mape.toFixed(1) + '%', textClass: mapeG.text, borderClass: mapeG.border },
    { key: 'mae', label: 'MAE', display: '$' + m.mae.toFixed(2), textClass: maeG.text, borderClass: maeG.border },
    { key: 'rmse', label: 'RMSE', display: '$' + m.rmse.toFixed(2), textClass: rmseG.text, borderClass: rmseG.border },
    { key: 'dir', label: '5-Day Dir.', display: m.direction_accuracy.toFixed(1) + '%', textClass: dirG.text, borderClass: dirG.border },
    { key: 'hit', label: 'Hit Rate', display: m.hit_rate.toFixed(1) + '%', textClass: hitG.text, borderClass: hitG.border },
    { key: 'max', label: 'Max Error', display: m.max_error_pct.toFixed(1) + '%', textClass: maxG.text, borderClass: maxG.border },
  ]
})

async function runBacktest() {
  const t = tickerInput.value.trim().toUpperCase()
  if (!t) return
  tickerInput.value = t
  loading.value = true
  error.value = ''
  result.value = null
  destroyChart()

  try {
    result.value = await fetchBacktest(t, selectedWindow.value)
  } catch (e) {
    error.value = e.response?.data?.detail || 'Failed to run backtest. Make sure the ticker is valid and has enough history.'
  } finally {
    loading.value = false
  }
  if (result.value) {
    await nextTick()
    drawChart()
  }
}

function destroyChart() {
  if (chartInstance) { chartInstance.destroy(); chartInstance = null }
}

function drawChart() {
  destroyChart()
  if (!canvas.value || !result.value?.series?.length) return

  const series = result.value.series
  const labels = series.map(s => s.time)
  const predicted = series.map(s => s.predicted)
  const actual = series.map(s => s.actual)
  const upper = series.map(s => s.upper)
  const lower = series.map(s => s.lower)

  const ctx = canvas.value.getContext('2d')
  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Actual Price',
          data: actual,
          borderColor: '#22c55e',
          backgroundColor: 'transparent',
          borderWidth: 2,
          pointRadius: 0,
          tension: 0.3,
          order: 1,
        },
        {
          label: 'Predicted Price',
          data: predicted,
          borderColor: '#3b82f6',
          backgroundColor: 'transparent',
          borderWidth: 2,
          borderDash: [5, 3],
          pointRadius: 0,
          tension: 0.3,
          order: 2,
        },
        {
          label: 'Upper Bound',
          data: upper,
          borderColor: 'transparent',
          backgroundColor: 'rgba(59,130,246,0.08)',
          fill: '+1',
          pointRadius: 0,
          tension: 0.3,
          order: 3,
        },
        {
          label: 'Lower Bound',
          data: lower,
          borderColor: 'transparent',
          backgroundColor: 'transparent',
          fill: false,
          pointRadius: 0,
          tension: 0.3,
          order: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: {
          labels: { color: '#8892a4', font: { size: 11 }, usePointStyle: true, pointStyleWidth: 12 },
        },
        tooltip: {
          backgroundColor: '#1a1f2e',
          titleColor: '#fff',
          bodyColor: '#8892a4',
          borderColor: '#2a3040',
          borderWidth: 1,
          callbacks: {
            label: (ctx) => {
              if (ctx.dataset.label === 'Upper Bound' || ctx.dataset.label === 'Lower Bound') return null
              return `${ctx.dataset.label}: $${ctx.parsed.y.toFixed(2)}`
            },
          },
        },
      },
      scales: {
        x: {
          ticks: {
            color: '#5a6478', font: { size: 10 },
            maxTicksLimit: 12,
          },
          grid: { color: '#1e2330' },
        },
        y: {
          ticks: {
            color: '#5a6478', font: { size: 10 },
            callback: (v) => '$' + v.toFixed(0),
          },
          grid: { color: '#1e2330' },
        },
      },
    },
  })
}

onMounted(() => document.addEventListener('click', handleClickOutside))
onBeforeUnmount(() => {
  destroyChart()
  document.removeEventListener('click', handleClickOutside)
})
</script>
