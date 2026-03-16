<template>
  <div>
    <div class="flex items-center justify-between mb-2">
      <h3 class="text-xs font-semibold tracking-wider uppercase text-[#5a6478]">AI Forecast</h3>
      <div class="flex gap-1">
        <button v-for="h in horizons" :key="h.value"
                @click="$emit('change-horizon', h.value)"
                :class="['px-2 py-0.5 text-[10px] font-medium rounded transition-all relative',
                         horizon === h.value
                           ? 'bg-blue-500/20 text-blue-400 border border-blue-500/40'
                           : cachedHorizons.includes(h.value)
                             ? 'text-[#8892a4] hover:text-[#c0c8d4] border border-transparent'
                             : 'text-[#5a6478] hover:text-[#8892a4] border border-transparent']">
          {{ h.label }}
          <span v-if="cachedHorizons.includes(h.value) && horizon !== h.value"
                class="absolute -top-0.5 -right-0.5 w-1.5 h-1.5 bg-green-500 rounded-full"></span>
        </button>
      </div>
    </div>

    <div v-if="loading" class="h-[380px] flex items-center justify-center">
      <div class="flex flex-col items-center gap-2">
        <div class="w-6 h-6 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
        <span class="text-xs text-[#5a6478]">Running prediction model...</span>
      </div>
    </div>

    <div v-show="!loading" class="h-[380px]">
      <canvas ref="canvas"></canvas>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const props = defineProps({
  ticker: String,
  prediction: Object,
  horizon: String,
  loading: Boolean,
  cachedHorizons: { type: Array, default: () => [] },
})
defineEmits(['change-horizon'])

const canvas = ref(null)
let chartInstance = null

const horizons = [
  { label: '1M', value: '1mo' },
  { label: '3M', value: '3mo' },
  { label: '6M', value: '6mo' },
  { label: '1Y', value: '1yr' },
  { label: '2Y', value: '2yr' },
  { label: '5Y', value: '5yr' },
]

function renderChart() {
  if (!canvas.value || !props.prediction?.forecast || props.loading) return

  if (chartInstance) {
    chartInstance.destroy()
    chartInstance = null
  }

  const hist = props.prediction.recent_history || []
  const forecast = props.prediction.forecast || []

  const histLabels = hist.map(d => d.time)
  const histPrices = hist.map(d => d.close)
  const foreLabels = forecast.map(d => d.time)
  const forePredicted = forecast.map(d => d.predicted)
  const foreUpper = forecast.map(d => d.upper)
  const foreLower = forecast.map(d => d.lower)

  const allLabels = [...histLabels, ...foreLabels]
  const nullPad = new Array(histLabels.length).fill(null)
  const histPad = new Array(foreLabels.length).fill(null)

  // Connect historical line to prediction line at the junction
  const lastHistPrice = histPrices[histPrices.length - 1]
  const connectedPredicted = [lastHistPrice, ...forePredicted]
  const connectedUpper = [lastHistPrice, ...foreUpper]
  const connectedLower = [lastHistPrice, ...foreLower]
  const connectedNullPad = new Array(histLabels.length - 1).fill(null)

  const datasets = [
    {
      label: 'Historical',
      data: [...histPrices, ...histPad],
      borderColor: '#58a6ff',
      backgroundColor: 'transparent',
      borderWidth: 1.5,
      pointRadius: 0,
      tension: 0.2,
      fill: false,
      order: 2,
    },
    {
      label: 'Upper Bound',
      data: [...connectedNullPad, ...connectedUpper],
      borderColor: 'transparent',
      backgroundColor: 'transparent',
      borderWidth: 0,
      pointRadius: 0,
      tension: 0.3,
      fill: false,
      order: 10,
    },
    {
      label: 'Predicted',
      data: [...connectedNullPad, ...connectedPredicted],
      borderColor: '#00d26a',
      backgroundColor: 'transparent',
      borderWidth: 2,
      pointRadius: 0,
      tension: 0.3,
      fill: false,
      order: 1,
    },
    {
      label: 'Lower Bound',
      data: [...connectedNullPad, ...connectedLower],
      borderColor: 'transparent',
      backgroundColor: 'rgba(0, 210, 106, 0.08)',
      borderWidth: 0,
      pointRadius: 0,
      tension: 0.3,
      fill: '-2',  // fill between Lower Bound and Upper Bound
      order: 10,
    },
  ]

  chartInstance = new Chart(canvas.value.getContext('2d'), {
    type: 'line',
    data: { labels: allLabels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#131a2a',
          titleColor: '#8892a4',
          bodyColor: '#e1e7ef',
          borderColor: '#1e2a3a',
          borderWidth: 1,
          titleFont: { family: "'JetBrains Mono', monospace", size: 10 },
          bodyFont: { family: "'JetBrains Mono', monospace", size: 11 },
          padding: 10,
          filter: (item) => item.parsed.y !== null && item.dataset.label !== 'Upper Bound' && item.dataset.label !== 'Lower Bound',
          callbacks: {
            label: (item) => {
              const val = item.parsed.y
              if (val == null) return ''
              return `${item.dataset.label}: $${val.toFixed(2)}`
            }
          }
        },
      },
      scales: {
        x: {
          grid: { color: 'rgba(30,42,58,0.3)', drawBorder: false },
          ticks: {
            color: '#5a6478',
            font: { size: 9, family: "'JetBrains Mono', monospace" },
            maxTicksLimit: 8,
            maxRotation: 0,
          },
        },
        y: {
          position: 'right',
          grid: { color: 'rgba(30,42,58,0.3)', drawBorder: false },
          ticks: {
            color: '#5a6478',
            font: { size: 9, family: "'JetBrains Mono', monospace" },
            callback: v => '$' + v.toFixed(0),
          },
        },
      },
    },
  })
}

watch(() => props.loading, (newVal) => {
  if (!newVal && props.prediction) {
    nextTick(() => renderChart())
  }
})

watch(() => [props.prediction, props.ticker, props.horizon], () => {
  if (!props.loading) {
    nextTick(() => renderChart())
  }
}, { deep: true })

onMounted(() => {
  if (!props.loading && props.prediction) {
    nextTick(() => renderChart())
  }
})

onBeforeUnmount(() => {
  if (chartInstance) chartInstance.destroy()
})
</script>
