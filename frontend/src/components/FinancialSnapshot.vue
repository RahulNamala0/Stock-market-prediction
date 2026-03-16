<template>
  <div v-if="hasData" class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5">
    <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#5a6478] mb-4">Financial Snapshot</h3>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <!-- Valuation -->
      <div v-if="financials?.valuation">
        <h4 class="text-xs font-semibold text-[#8892a4] mb-2">Valuation</h4>
        <div v-for="(value, label) in financials.valuation" :key="label"
             class="flex justify-between py-1.5 border-b border-[#1e2a3a]/30 text-xs">
          <span class="text-[#5a6478]">{{ label }}</span>
          <span class="text-[#e1e7ef] font-mono font-medium">{{ fmt(label, value) }}</span>
        </div>
      </div>

      <!-- Profitability -->
      <div v-if="financials?.profitability">
        <h4 class="text-xs font-semibold text-[#8892a4] mb-2">Profitability</h4>
        <div v-for="(value, label) in financials.profitability" :key="label"
             class="flex justify-between py-1.5 border-b border-[#1e2a3a]/30 text-xs">
          <span class="text-[#5a6478]">{{ label }}</span>
          <span class="text-[#e1e7ef] font-mono font-medium">{{ fmt(label, value) }}</span>
        </div>
      </div>

      <!-- Dividends & Risk -->
      <div v-if="financials?.dividends">
        <h4 class="text-xs font-semibold text-[#8892a4] mb-2">Dividends & Risk</h4>
        <div v-for="(value, label) in financials.dividends" :key="label"
             class="flex justify-between py-1.5 border-b border-[#1e2a3a]/30 text-xs">
          <span class="text-[#5a6478]">{{ label }}</span>
          <span class="text-[#e1e7ef] font-mono font-medium">{{ fmt(label, value) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({ financials: Object })

const hasData = computed(() => {
  if (!props.financials) return false
  return Object.values(props.financials).some(section => section && Object.keys(section).length > 0)
})

function fmt(label, value) {
  if (value == null) return 'N/A'
  const l = label.toLowerCase()
  if (l.includes('margin') || l.includes('yield') || l.includes('roe') || l.includes('roa') || l.includes('payout'))
    return (value * 100).toFixed(2) + '%'
  if (l.includes('cap') || l.includes('enterprise') || l.includes('revenue') || l.includes('income'))
    return fmtLarge(value)
  if (l.includes('52-wk') || l.includes('rate'))
    return '$' + value.toFixed(2)
  return value.toFixed(2)
}

function fmtLarge(n) {
  if (n >= 1e12) return '$' + (n / 1e12).toFixed(2) + 'T'
  if (n >= 1e9) return '$' + (n / 1e9).toFixed(2) + 'B'
  if (n >= 1e6) return '$' + (n / 1e6).toFixed(2) + 'M'
  return '$' + n.toLocaleString()
}
</script>
