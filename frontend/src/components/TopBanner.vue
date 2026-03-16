<template>
  <div class="bg-[#0c1018] border-b border-[#1e2a3a] overflow-hidden h-8 flex items-center">
    <div class="flex animate-scroll whitespace-nowrap gap-8 px-4" :style="{ animationDuration: `${items.length * 4}s` }">
      <template v-for="pass in 2" :key="pass">
        <div v-for="item in items" :key="`${pass}-${item.symbol}`"
             class="inline-flex items-center gap-2 text-xs font-mono">
          <span class="text-[#8892a4] font-medium">{{ item.name }}</span>
          <span class="text-[#e1e7ef] font-semibold">${{ item.price?.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}</span>
          <span :class="item.change >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]'" class="font-medium">
            {{ item.change >= 0 ? '+' : '' }}{{ item.change_pct?.toFixed(2) }}%
          </span>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { fetchMarketBanner } from '../api'

const items = ref([])

onMounted(async () => {
  try {
    items.value = await fetchMarketBanner()
  } catch {
    items.value = []
  }
})
</script>

<style scoped>
@keyframes scroll {
  0% { transform: translateX(0); }
  100% { transform: translateX(-50%); }
}
.animate-scroll {
  animation: scroll linear infinite;
}
</style>
