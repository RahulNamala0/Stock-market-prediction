<template>
  <div v-if="metrics && Object.keys(metrics).length > 0">
    <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#5a6478] mb-3">Key Metrics</h3>
    <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-6 gap-2">
      <div v-for="(value, label) in metrics" :key="label"
           class="bg-[#0f1520] border border-[#1e2a3a] rounded-lg p-3 text-center">
        <div class="text-[10px] text-[#5a6478] uppercase tracking-wider mb-1">{{ label }}</div>
        <div class="text-sm font-semibold font-mono text-[#e1e7ef]">{{ formatValue(label, value) }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({ metrics: Object })

function formatValue(label, value) {
  if (value == null) return 'N/A'
  const lbl = label.toLowerCase()
  if (lbl.includes('margin') || lbl.includes('yield')) return (value * 100).toFixed(2) + '%'
  if (lbl.includes('cap') || lbl.includes('revenue')) return formatLarge(value)
  if (lbl.includes('volume')) return value.toLocaleString()
  if (typeof value === 'number') return value >= 100 ? '$' + value.toLocaleString('en-US', { maximumFractionDigits: 2 }) : value.toFixed(2)
  return value
}

function formatLarge(n) {
  if (n >= 1e12) return '$' + (n / 1e12).toFixed(2) + 'T'
  if (n >= 1e9) return '$' + (n / 1e9).toFixed(2) + 'B'
  if (n >= 1e6) return '$' + (n / 1e6).toFixed(2) + 'M'
  return '$' + n.toLocaleString()
}
</script>
