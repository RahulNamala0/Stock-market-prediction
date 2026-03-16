<template>
  <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5">
    <h3 class="text-[10px] font-semibold tracking-widest uppercase text-[#5a6478] mb-4">About the Company</h3>

    <div class="space-y-2">
      <div v-for="row in infoRows" :key="row.label" class="flex justify-between py-1.5 border-b border-[#1e2a3a]/50 text-sm">
        <span class="text-[#5a6478]">{{ row.label }}</span>
        <span v-if="row.link" class="text-blue-400 hover:text-blue-300">
          <a :href="row.value" target="_blank" class="transition-colors">{{ row.value }}</a>
        </span>
        <span v-else class="text-[#e1e7ef] font-medium">{{ row.value }}</span>
      </div>
    </div>

    <!-- Description -->
    <div v-if="company?.description" class="mt-4">
      <button @click="showDesc = !showDesc"
              class="text-xs text-blue-400 hover:text-blue-300 transition-colors flex items-center gap-1">
        <span>{{ showDesc ? 'Hide' : 'Show' }} Description</span>
        <svg :class="['w-3 h-3 transition-transform', showDesc ? 'rotate-180' : '']" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5"/>
        </svg>
      </button>
      <p v-if="showDesc" class="mt-2 text-xs text-[#8892a4] leading-relaxed">
        {{ company.description }}
      </p>
    </div>

    <!-- Officers -->
    <div v-if="company?.officers?.length > 0" class="mt-4">
      <h4 class="text-[10px] font-semibold tracking-widest uppercase text-[#5a6478] mb-2">Leadership</h4>
      <div v-for="off in company.officers" :key="off.name" class="py-1 text-xs">
        <span class="text-[#e1e7ef] font-medium">{{ off.name }}</span>
        <span class="text-[#5a6478]"> — {{ off.title }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({ company: Object })
const showDesc = ref(false)

const infoRows = computed(() => {
  if (!props.company) return []
  const rows = []
  if (props.company.sector) rows.push({ label: 'Sector', value: props.company.sector })
  if (props.company.industry) rows.push({ label: 'Industry', value: props.company.industry })
  if (props.company.exchange) rows.push({ label: 'Exchange', value: props.company.exchange })
  if (props.company.country) rows.push({ label: 'Country', value: props.company.country })
  if (props.company.employees) rows.push({ label: 'Employees', value: props.company.employees.toLocaleString() })
  if (props.company.website) rows.push({ label: 'Website', value: props.company.website, link: true })
  return rows
})
</script>
