<template>
  <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5">
    <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#5a6478] mb-4">Latest News & Trends</h3>

    <div v-if="!news || news.length === 0" class="py-8 text-center text-sm text-[#5a6478]">
      No recent news available
    </div>

    <div v-else class="space-y-0 divide-y divide-[#1e2a3a]/50">
      <a v-for="(item, i) in news.slice(0, 10)" :key="i"
         :href="item.link" target="_blank"
         class="block py-3 group transition-colors">
        <div class="text-sm text-[#e1e7ef] font-medium group-hover:text-blue-400 transition-colors leading-snug">
          {{ item.title }}
        </div>
        <div class="flex items-center gap-2 mt-1">
          <span class="text-[10px] text-[#5a6478]">{{ item.publisher }}</span>
          <span v-if="item.published" class="text-[10px] text-[#3d4a5c]">{{ formatDate(item.published) }}</span>
        </div>
        <p v-if="item.summary" class="text-xs text-[#5a6478] mt-1 line-clamp-2">
          {{ item.summary }}
        </p>
      </a>
    </div>
  </div>
</template>

<script setup>
defineProps({ news: Array })

function formatDate(dateStr) {
  if (!dateStr) return ''
  try {
    const d = new Date(dateStr)
    if (isNaN(d)) return dateStr
    const now = new Date()
    const diffH = Math.floor((now - d) / 3600000)
    if (diffH < 1) return 'Just now'
    if (diffH < 24) return `${diffH}h ago`
    if (diffH < 48) return 'Yesterday'
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  } catch {
    return dateStr
  }
}
</script>
