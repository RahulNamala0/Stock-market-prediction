<template>
  <nav class="h-12 bg-[#0f1520] border-b border-[#1e2a3a] flex items-center px-4 gap-4 sticky top-0 z-50">
    <!-- Sidebar toggle -->
    <button @click="$emit('toggle-sidebar')"
            class="w-8 h-8 flex items-center justify-center rounded-md hover:bg-[#1e2a3a] transition-colors text-[#8892a4] hover:text-white">
      <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
        <path stroke-linecap="round" stroke-linejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5"/>
      </svg>
    </button>

    <!-- Logo (changes based on active context) -->
    <div class="flex items-center gap-2">
      <div v-if="activeTab === 'crypto'"
           class="w-7 h-7 rounded-lg bg-gradient-to-br from-amber-500 to-orange-600 flex items-center justify-center">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5">
          <path stroke-linecap="round" stroke-linejoin="round" d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
      </div>
      <div v-else
           class="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-500 to-blue-700 flex items-center justify-center">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5">
          <path stroke-linecap="round" stroke-linejoin="round" d="M2.25 18L9 11.25l4.306 4.307a11.95 11.95 0 015.814-5.519l2.74-1.22m0 0l-5.94-2.28m5.94 2.28l-2.28 5.941"/>
        </svg>
      </div>
      <span v-if="activeTab === 'crypto'" class="text-sm font-bold tracking-tight hidden sm:inline">
        <span class="text-amber-400">Crypto</span><span class="text-white">Vision</span>
      </span>
      <span v-else class="text-sm font-bold tracking-tight text-white hidden sm:inline">StockVision Pro</span>
    </div>

    <!-- Search with autocomplete -->
    <div class="flex-1 max-w-md mx-auto relative" ref="searchContainer">
      <div class="relative">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-[#5a6478]" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z"/>
        </svg>
        <input v-model="query"
               @input="onInput"
               @keydown.enter="selectCurrent"
               @keydown.down.prevent="moveDown"
               @keydown.up.prevent="moveUp"
               @keydown.escape="closeSuggestions"
               @focus="onFocus"
               type="text" :placeholder="activeTab === 'crypto' ? 'Search crypto (BTC, ETH, SOL...)' : 'Search ticker (e.g. AAPL, TSLA, NVDA)'"
               class="w-full h-8 pl-9 pr-3 rounded-lg bg-[#131a2a] border border-[#1e2a3a] text-sm text-[#e1e7ef]
                      placeholder-[#5a6478] focus:outline-none focus:border-blue-500/50 focus:ring-1 focus:ring-blue-500/20 transition-all" />
      </div>

      <!-- Suggestions dropdown -->
      <div v-if="showDropdown && suggestions.length"
           class="absolute top-full mt-1 left-0 right-0 bg-[#131a2a] border border-[#1e2a3a] rounded-lg shadow-xl overflow-hidden z-50">
        <button v-for="(item, i) in suggestions" :key="item.ticker"
                @mousedown.prevent="pickSuggestion(item)"
                :class="['w-full flex items-center gap-3 px-3 py-2.5 text-left transition-colors',
                         i === activeIndex ? 'bg-blue-500/15' : 'hover:bg-[#1a2236]']">
          <span class="text-xs font-bold text-blue-400 w-12 flex-shrink-0">{{ item.ticker }}</span>
          <span class="text-xs text-[#c0c8d8] truncate">{{ item.name }}</span>
        </button>
      </div>

      <!-- No results -->
      <div v-if="showDropdown && query.length >= 1 && !suggestions.length && !loading"
           class="absolute top-full mt-1 left-0 right-0 bg-[#131a2a] border border-[#1e2a3a] rounded-lg shadow-xl p-3 z-50">
        <p class="text-xs text-[#5a6478] text-center">No matches for "{{ query.toUpperCase() }}"</p>
      </div>
    </div>

    <!-- Account type selector (hidden on crypto tab) -->
    <div v-if="activeTab !== 'crypto'" class="hidden md:flex items-center">
      <select :value="accountType"
              @change="$emit('update:accountType', $event.target.value)"
              class="h-8 bg-[#131a2a] border border-[#1e2a3a] rounded-lg text-xs text-[#e1e7ef] pl-2.5 pr-7
                     focus:outline-none focus:border-blue-500/50 cursor-pointer appearance-none account-select">
        <option value="individual">Individual</option>
        <option value="roth_ira">Roth IRA</option>
        <option value="traditional_ira">Traditional IRA</option>
        <option value="401k">401(k)</option>
        <option value="hsa">HSA</option>
      </select>
    </div>

    <!-- Market status -->
    <div class="hidden md:flex items-center gap-2 text-xs">
      <template v-if="activeTab === 'crypto'">
        <div class="w-2 h-2 rounded-full bg-[#00d26a]"></div>
        <span class="text-[#8892a4]">24/7</span>
      </template>
      <template v-else>
        <div class="w-2 h-2 rounded-full" :class="marketOpen ? 'bg-[#00d26a]' : 'bg-[#ff4757]'"></div>
        <span class="text-[#8892a4]">{{ marketOpen ? 'Open' : 'Closed' }}</span>
      </template>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { fetchSuggestions } from '../api'

const props = defineProps({
  accountType: { type: String, default: 'individual' },
  activeTab: { type: String, default: 'dashboard' },
})
const emit = defineEmits(['toggle-sidebar', 'select-ticker', 'update:accountType'])

const query = ref('')
const suggestions = ref([])
const showDropdown = ref(false)
const activeIndex = ref(-1)
const loading = ref(false)
const searchContainer = ref(null)
let debounceTimer = null

const now = new Date()
const day = now.getUTCDay()
const hour = now.getUTCHours()
const marketOpen = day >= 1 && day <= 5 && hour >= 14 && hour < 21

function onInput() {
  const q = query.value.trim()
  activeIndex.value = -1

  if (q.length < 1) {
    suggestions.value = []
    showDropdown.value = false
    return
  }

  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(async () => {
    loading.value = true
    try {
      suggestions.value = await fetchSuggestions(q)
      showDropdown.value = true
    } catch {
      suggestions.value = []
    }
    loading.value = false
  }, 150)
}

function onFocus() {
  if (query.value.trim().length >= 1 && suggestions.value.length) {
    showDropdown.value = true
  }
}

function closeSuggestions() {
  showDropdown.value = false
  activeIndex.value = -1
}

function moveDown() {
  if (activeIndex.value < suggestions.value.length - 1) {
    activeIndex.value++
  }
}

function moveUp() {
  if (activeIndex.value > 0) {
    activeIndex.value--
  }
}

function selectCurrent() {
  if (activeIndex.value >= 0 && suggestions.value[activeIndex.value]) {
    pickSuggestion(suggestions.value[activeIndex.value])
  } else if (query.value.trim()) {
    emit('select-ticker', query.value.trim().toUpperCase())
    query.value = ''
    closeSuggestions()
  }
}

function pickSuggestion(item) {
  emit('select-ticker', item.ticker)
  query.value = ''
  suggestions.value = []
  closeSuggestions()
}

function handleClickOutside(e) {
  if (searchContainer.value && !searchContainer.value.contains(e.target)) {
    closeSuggestions()
  }
}

onMounted(() => document.addEventListener('click', handleClickOutside))
onBeforeUnmount(() => document.removeEventListener('click', handleClickOutside))
</script>

<style scoped>
.account-select {
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3E%3Cpath stroke='%235a6478' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='M6 8l4 4 4-4'/%3E%3C/svg%3E");
  background-position: right 0.4rem center;
  background-repeat: no-repeat;
  background-size: 1.1em;
}
</style>
