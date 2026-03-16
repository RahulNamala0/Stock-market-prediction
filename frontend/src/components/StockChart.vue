<template>
  <div>
    <div class="flex items-center justify-between mb-2">
      <h3 class="text-xs font-semibold tracking-wider uppercase text-[#5a6478]">Price Chart</h3>
      <div v-if="lastBar" class="flex gap-3 text-[10px] font-mono text-[#8892a4]">
        <span>O <span class="text-[#e1e7ef]">{{ lastBar.open?.toFixed(2) }}</span></span>
        <span>H <span class="text-[#e1e7ef]">{{ lastBar.high?.toFixed(2) }}</span></span>
        <span>L <span class="text-[#e1e7ef]">{{ lastBar.low?.toFixed(2) }}</span></span>
        <span>C <span class="text-[#e1e7ef]">{{ lastBar.close?.toFixed(2) }}</span></span>
        <span>V <span class="text-[#e1e7ef]">{{ (lastBar.volume || 0).toLocaleString() }}</span></span>
      </div>
    </div>
    <div ref="chartContainer" class="w-full h-[380px] rounded-lg overflow-hidden"></div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onBeforeUnmount, computed, nextTick } from 'vue'
import { createChart, CandlestickSeries, HistogramSeries } from 'lightweight-charts'

const props = defineProps({ data: Array, ticker: String })
const chartContainer = ref(null)
let chart = null
let candleSeries = null
let volumeSeries = null

const lastBar = computed(() => {
  if (!props.data || props.data.length === 0) return null
  return props.data[props.data.length - 1]
})

function renderChart() {
  if (!chartContainer.value || !props.data || props.data.length === 0) return

  if (chart) {
    chart.remove()
    chart = null
  }

  chart = createChart(chartContainer.value, {
    width: chartContainer.value.clientWidth,
    height: 380,
    layout: {
      background: { color: 'transparent' },
      textColor: '#8892a4',
      fontFamily: "'JetBrains Mono', monospace",
      fontSize: 10,
    },
    grid: {
      vertLines: { color: 'rgba(30,42,58,0.5)' },
      horzLines: { color: 'rgba(30,42,58,0.5)' },
    },
    crosshair: {
      mode: 0,
      vertLine: { color: 'rgba(59,130,246,0.3)', width: 1, style: 2 },
      horzLine: { color: 'rgba(59,130,246,0.3)', width: 1, style: 2 },
    },
    rightPriceScale: {
      borderColor: '#1e2a3a',
      scaleMargins: { top: 0.1, bottom: 0.25 },
    },
    timeScale: {
      borderColor: '#1e2a3a',
      timeVisible: true,
      secondsVisible: false,
    },
  })

  candleSeries = chart.addSeries(CandlestickSeries, {
    upColor: '#00d26a',
    downColor: '#ff4757',
    borderUpColor: '#00d26a',
    borderDownColor: '#ff4757',
    wickUpColor: '#00d26a',
    wickDownColor: '#ff4757',
  })

  candleSeries.setData(props.data.map(d => ({
    time: d.time,
    open: d.open,
    high: d.high,
    low: d.low,
    close: d.close,
  })))

  volumeSeries = chart.addSeries(HistogramSeries, {
    priceFormat: { type: 'volume' },
    priceScaleId: 'vol',
  })

  chart.priceScale('vol').applyOptions({
    scaleMargins: { top: 0.82, bottom: 0 },
  })

  volumeSeries.setData(props.data.map(d => ({
    time: d.time,
    value: d.volume,
    color: d.close >= d.open ? 'rgba(0,210,106,0.25)' : 'rgba(255,71,87,0.25)',
  })))

  chart.timeScale().fitContent()
}

const resizeObserver = ref(null)

onMounted(() => {
  nextTick(() => renderChart())
  resizeObserver.value = new ResizeObserver(() => {
    if (chart && chartContainer.value) {
      chart.applyOptions({ width: chartContainer.value.clientWidth })
    }
  })
  if (chartContainer.value) resizeObserver.value.observe(chartContainer.value)
})

watch(() => [props.data, props.ticker], () => {
  nextTick(() => renderChart())
}, { deep: true })

onBeforeUnmount(() => {
  if (resizeObserver.value) resizeObserver.value.disconnect()
  if (chart) { chart.remove(); chart = null }
})
</script>
