<template>
  <div class="space-y-3">
    <!-- Main signal row -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3">
      <div :class="['rounded-xl border-2 p-5 text-center', recStyle.border, recStyle.bg]">
        <div :class="['text-2xl font-extrabold tracking-tight', recStyle.text]">{{ prediction.recommendation }}</div>
        <div class="text-[10px] uppercase tracking-widest text-[#5a6478] mt-1 font-semibold">AI Signal</div>
        <div v-if="prediction.analysis" class="text-[10px] font-mono mt-1" :class="recStyle.text">
          Score: {{ prediction.analysis.score > 0 ? '+' : '' }}{{ prediction.analysis.score }}
        </div>
      </div>

      <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5 text-center">
        <div class="text-lg font-bold font-mono text-[#e1e7ef]">
          ${{ prediction.predicted_price?.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}
        </div>
        <div class="text-[10px] uppercase tracking-widest text-[#5a6478] mt-1 font-semibold">
          Predicted ({{ horizonLabel }})
        </div>
      </div>

      <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5 text-center">
        <div :class="['text-lg font-bold font-mono', prediction.change_pct >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]']">
          {{ prediction.change_pct >= 0 ? '+' : '' }}{{ prediction.change_pct?.toFixed(2) }}%
        </div>
        <div class="text-[10px] uppercase tracking-widest text-[#5a6478] mt-1 font-semibold">Expected Change</div>
      </div>

      <div class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-5 text-center">
        <div :class="['text-lg font-bold font-mono', confColor]">{{ prediction.confidence }}%</div>
        <div class="text-[10px] uppercase tracking-widest text-[#5a6478] mt-1 font-semibold">Confidence</div>
      </div>
    </div>

    <!-- Buy/Sell Timing Card -->
    <div v-if="timing" class="bg-[#0f1520] border rounded-xl p-4"
         :class="timingBorder">
      <div class="flex items-center justify-between mb-3">
        <div class="flex items-center gap-2">
          <div :class="['w-2.5 h-2.5 rounded-full', timingDot]"></div>
          <h4 class="text-sm font-bold" :class="timingColor">{{ timing.action }}</h4>
        </div>
        <div v-if="timing.potential_gain" class="text-[10px] font-mono text-[#5a6478]">
          Potential: <span class="text-[#00d26a] font-semibold">+{{ timing.potential_gain }}%</span>
        </div>
      </div>

      <p class="text-xs text-[#c0c8d8] leading-relaxed mb-3">{{ timing.strategy }}</p>

      <div class="grid grid-cols-2 gap-3">
        <div v-if="timing.buy_date" class="bg-[#0a0f18] rounded-lg p-3 border border-[#1e2a3a]">
          <div class="text-[9px] uppercase tracking-widest text-[#5a6478] mb-1 font-semibold">Best Buy Point</div>
          <div class="text-sm font-bold font-mono text-[#00d26a]">${{ timing.buy_price }}</div>
          <div class="text-[10px] text-[#5a6478] font-mono">{{ formatDate(timing.buy_date) }}</div>
        </div>
        <div v-if="timing.sell_date" class="bg-[#0a0f18] rounded-lg p-3 border border-[#1e2a3a]">
          <div class="text-[9px] uppercase tracking-widest text-[#5a6478] mb-1 font-semibold">Best Sell Point</div>
          <div class="text-sm font-bold font-mono text-[#ff4757]">${{ timing.sell_price }}</div>
          <div class="text-[10px] text-[#5a6478] font-mono">{{ formatDate(timing.sell_date) }}</div>
        </div>
      </div>
    </div>

    <!-- Today's Investment Guide -->
    <div v-if="currentPrice > 0" class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-4">
      <div class="flex items-center justify-between mb-3">
        <div class="flex items-center gap-2">
          <div class="w-7 h-7 rounded-lg bg-emerald-500/10 flex items-center justify-center">
            <svg class="w-3.5 h-3.5 text-emerald-400" fill="currentColor" viewBox="0 0 20 20"><path d="M4 4a2 2 0 00-2 2v4a2 2 0 002 2V6h10a2 2 0 00-2-2H4zm2 6a2 2 0 012-2h8a2 2 0 012 2v4a2 2 0 01-2 2H8a2 2 0 01-2-2v-4zm6 4a2 2 0 100-4 2 2 0 000 4z"/></svg>
          </div>
          <h4 class="text-xs font-bold text-white">Invest Today</h4>
        </div>
        <div class="text-right">
          <div class="text-[9px] uppercase tracking-widest text-[#5a6478] font-semibold">Current Price</div>
          <div class="text-sm font-bold font-mono text-white">${{ currentPrice.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) }}</div>
        </div>
      </div>

      <!-- Sell signal: don't suggest investing -->
      <div v-if="isSellSignal" class="bg-red-500/5 rounded-lg p-3 border border-red-500/20">
        <div class="flex items-center gap-2 mb-1">
          <svg class="w-4 h-4 text-[#ff4757]" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/></svg>
          <span class="text-xs font-bold text-[#ff4757]">Not Recommended to Buy</span>
        </div>
        <p class="text-[10px] text-[#c0c8d8] leading-relaxed">
          The AI predicts a {{ Math.abs(prediction.change_pct).toFixed(1) }}% decline. At ${{ currentPrice.toFixed(2) }} per share, wait for a lower entry point before investing.
        </p>
      </div>

      <!-- Buy/Hold signal: show investment suggestions -->
      <template v-else>
        <div class="bg-[#0a0f18] rounded-lg p-3 border border-[#1e2a3a] mb-3">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-[9px] uppercase tracking-widest text-[#5a6478] font-semibold mb-0.5">AI Suggested Investment</div>
              <div class="text-lg font-bold font-mono" :class="isBuySignal ? 'text-[#00d26a]' : 'text-[#fbbf24]'">
                ${{ suggestedAmount.toLocaleString() }}
              </div>
            </div>
            <div class="text-right">
              <div class="text-[10px] text-[#5a6478] font-mono">~{{ suggestedShares }} share{{ suggestedShares === 1 ? '' : 's' }}</div>
              <div v-if="isBuySignal && prediction.change_pct > 0" class="text-[10px] font-mono text-[#00d26a]">
                est. return +${{ suggestedReturn }}
              </div>
            </div>
          </div>
          <p class="text-[10px] text-[#8892a4] mt-2 leading-relaxed">{{ suggestedReason }}</p>
        </div>

        <div class="text-[9px] uppercase tracking-widest text-[#5a6478] font-semibold mb-2">If You Invest...</div>
        <div class="grid grid-cols-2 md:grid-cols-4 gap-2">
          <div v-for="tier in investTiers" :key="tier.amount"
               class="bg-[#0a0f18] rounded-lg p-2.5 border border-[#1e2a3a] hover:border-[#3d4a5c] transition-colors">
            <div class="text-xs font-bold font-mono text-white mb-1">${{ tier.amount.toLocaleString() }}</div>
            <div class="text-[10px] text-[#8892a4] font-mono">~{{ tier.shares }} share{{ tier.shares === 1 ? '' : 's' }}</div>
            <div class="text-[10px] font-mono mt-1"
                 :class="prediction.change_pct >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]'">
              {{ prediction.change_pct >= 0 ? '+' : '-' }}${{ tier.expectedReturn }}
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- Beginner Guide -->
    <div class="bg-gradient-to-r from-blue-500/5 to-cyan-500/5 border border-blue-500/15 rounded-xl p-4">
      <div class="flex items-start gap-3">
        <div class="w-8 h-8 rounded-lg bg-blue-500/15 flex items-center justify-center flex-shrink-0 mt-0.5">
          <svg class="w-4 h-4 text-blue-400" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/></svg>
        </div>
        <div>
          <h4 class="text-xs font-semibold text-blue-400 mb-1">What This Means</h4>
          <p class="text-[11px] text-[#c0c8d8] leading-relaxed">{{ beginnerExplain }}</p>
          <p v-if="beginnerAction" class="text-[11px] text-[#8892a4] leading-relaxed mt-1.5">{{ beginnerAction }}</p>
        </div>
      </div>
    </div>

    <!-- Technical signals breakdown -->
    <div v-if="prediction.analysis?.signals" class="bg-[#0f1520] border border-[#1e2a3a] rounded-xl p-4">
      <div class="flex items-center justify-between mb-3">
        <h4 class="text-[10px] font-semibold tracking-widest uppercase text-[#5a6478]">Technical Analysis</h4>
        <div class="flex items-center gap-3 text-[10px] font-mono text-[#5a6478]">
          <span v-if="prediction.analysis.volatility">Vol: {{ prediction.analysis.volatility }}%</span>
          <span v-if="prediction.analysis.momentum_5d != null">
            5d: <span :class="prediction.analysis.momentum_5d >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]'">
              {{ prediction.analysis.momentum_5d >= 0 ? '+' : '' }}{{ prediction.analysis.momentum_5d }}%
            </span>
          </span>
          <span v-if="prediction.analysis.momentum_20d != null">
            20d: <span :class="prediction.analysis.momentum_20d >= 0 ? 'text-[#00d26a]' : 'text-[#ff4757]'">
              {{ prediction.analysis.momentum_20d >= 0 ? '+' : '' }}{{ prediction.analysis.momentum_20d }}%
            </span>
          </span>
        </div>
      </div>

      <div class="grid grid-cols-2 md:grid-cols-4 gap-x-6 gap-y-2">
        <div v-for="(sig, key) in prediction.analysis.signals" :key="key"
             class="flex items-start gap-2 py-1.5 border-b border-[#1e2a3a]/30">
          <div :class="['w-2 h-2 rounded-full mt-1 flex-shrink-0', biasColor(sig.bias)]"></div>
          <div class="min-w-0">
            <div class="text-[10px] text-[#5a6478] uppercase tracking-wide">{{ formatKey(key) }}</div>
            <div class="text-xs text-[#e1e7ef] font-medium truncate">{{ sig.signal }}</div>
            <div class="text-[10px] font-mono text-[#5a6478]">{{ sig.value }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({ prediction: Object })

const horizonLabels = { '1mo': '1 Month', '3mo': '3 Months', '6mo': '6 Months', '1yr': '1 Year', '2yr': '2 Years', '5yr': '5 Years' }
const horizonLabel = computed(() => horizonLabels[props.prediction?.horizon] || props.prediction?.horizon)

const timing = computed(() => props.prediction?.timing)

const isBuyAction = computed(() => timing.value?.action === 'BUY NOW')
const isSellAction = computed(() => timing.value?.action === 'SELL NOW')

const timingColor = computed(() => {
  if (isBuyAction.value) return 'text-[#00d26a]'
  if (isSellAction.value) return 'text-[#ff4757]'
  return 'text-[#fbbf24]'
})

const timingDot = computed(() => {
  if (isBuyAction.value) return 'bg-[#00d26a] animate-pulse'
  if (isSellAction.value) return 'bg-[#ff4757] animate-pulse'
  return 'bg-[#fbbf24]'
})

const timingBorder = computed(() => {
  if (isBuyAction.value) return 'border-[#00d26a]/30'
  if (isSellAction.value) return 'border-[#ff4757]/30'
  return 'border-[#fbbf24]/30'
})

const beginnerExplain = computed(() => {
  const r = props.prediction?.recommendation
  const pct = props.prediction?.change_pct
  const conf = props.prediction?.confidence
  if (r === 'STRONG BUY')
    return `Our AI is very confident this investment will grow. The model predicts a +${pct?.toFixed(1)}% increase with ${conf}% confidence. This is one of the strongest buy signals.`
  if (r === 'BUY')
    return `The AI sees positive growth ahead — a predicted +${pct?.toFixed(1)}% gain. The fundamentals and technicals look favorable for entering a position.`
  if (r === 'HOLD')
    return `The AI suggests waiting. The price may move sideways for now. If you already own this, keep holding. If not, watch for a better entry point.`
  if (r === 'SELL')
    return `The model predicts a potential decline of ${pct?.toFixed(1)}%. Consider taking profits if you own this, or wait for a lower price to buy.`
  if (r === 'STRONG SELL')
    return `Strong warning — the AI predicts a ${pct?.toFixed(1)}% decline. If you hold this, consider reducing your position. Not a good time to buy.`
  return 'Analyzing this investment for you...'
})

const beginnerAction = computed(() => {
  const r = props.prediction?.recommendation
  if (r === 'STRONG BUY' || r === 'BUY')
    return 'Tip: For long-term growth, consider adding this to your portfolio gradually (dollar-cost averaging) rather than buying all at once.'
  if (r === 'HOLD')
    return 'Tip: "Hold" means patience. Great investors know that sometimes the best move is no move at all.'
  if (r === 'SELL' || r === 'STRONG SELL')
    return 'Tip: Never panic sell. Review your overall portfolio strategy before making changes.'
  return null
})

const currentPrice = computed(() => props.prediction?.current_price || 0)

const isBuySignal = computed(() => {
  const r = props.prediction?.recommendation
  return r === 'STRONG BUY' || r === 'BUY'
})

const isSellSignal = computed(() => {
  const r = props.prediction?.recommendation
  return r === 'STRONG SELL' || r === 'SELL'
})

const suggestedAmount = computed(() => {
  const price = currentPrice.value
  if (!price) return 0
  const r = props.prediction?.recommendation
  const conf = props.prediction?.confidence || 50
  const pct = Math.abs(props.prediction?.change_pct || 0)

  if (r === 'STRONG SELL' || r === 'SELL') {
    return 0
  }
  if (r === 'HOLD') {
    return Math.max(50, Math.round(price * 0.5 / 50) * 50)
  }

  let multiplier = 1
  if (conf > 70 && pct > 20) multiplier = 3
  else if (conf > 60 && pct > 10) multiplier = 2
  else if (conf > 40) multiplier = 1.5

  const raw = price * multiplier
  return Math.max(100, Math.round(raw / 50) * 50)
})

const suggestedShares = computed(() => {
  if (!currentPrice.value || !suggestedAmount.value) return 0
  const s = suggestedAmount.value / currentPrice.value
  return s >= 1 ? Math.floor(s) : parseFloat(s.toFixed(2))
})

const suggestedReturn = computed(() => {
  const pct = props.prediction?.change_pct || 0
  return Math.abs(Math.round(suggestedAmount.value * pct / 100))
})

const suggestedReason = computed(() => {
  const r = props.prediction?.recommendation
  const price = currentPrice.value
  const conf = props.prediction?.confidence || 0

  if (r === 'STRONG BUY')
    return `Strong buy signal with ${conf}% confidence. At $${price.toFixed(2)} per share, this is a high-conviction entry point. Consider investing more than usual.`
  if (r === 'BUY')
    return `Positive outlook with ${conf}% confidence. At $${price.toFixed(2)} per share, a good time to start or add to a position gradually.`
  if (r === 'HOLD')
    return `Market is neutral. At $${price.toFixed(2)} per share, consider a small position or wait for a better entry. Dollar-cost average if you believe long-term.`
  return `The AI suggests caution at $${price.toFixed(2)} per share. Consider waiting for a pullback before investing.`
})

const investTiers = computed(() => {
  const price = currentPrice.value
  if (!price) return []
  const pct = props.prediction?.change_pct || 0

  const amounts = price > 500
    ? [100, 500, 1000, 5000]
    : price > 100
      ? [50, 200, 500, 2000]
      : [25, 100, 250, 1000]

  return amounts.map(amt => {
    const shares = amt / price
    const expectedReturn = Math.round(amt * pct / 100)
    return {
      amount: amt,
      shares: shares >= 1 ? Math.floor(shares) : parseFloat(shares.toFixed(2)),
      expectedReturn: Math.abs(expectedReturn),
    }
  })
})

const recStyle = computed(() => {
  const r = props.prediction?.recommendation
  if (r === 'STRONG BUY') return { border: 'border-[#00d26a]', bg: 'bg-[#00d26a]/10', text: 'text-[#00d26a]' }
  if (r === 'BUY') return { border: 'border-[#00d26a]', bg: 'bg-[#00d26a]/5', text: 'text-[#00d26a]' }
  if (r === 'STRONG SELL') return { border: 'border-[#ff4757]', bg: 'bg-[#ff4757]/10', text: 'text-[#ff4757]' }
  if (r === 'SELL') return { border: 'border-[#ff4757]', bg: 'bg-[#ff4757]/5', text: 'text-[#ff4757]' }
  return { border: 'border-[#fbbf24]', bg: 'bg-[#fbbf24]/5', text: 'text-[#fbbf24]' }
})

const confColor = computed(() => {
  const c = props.prediction?.confidence
  if (c >= 60) return 'text-[#00d26a]'
  if (c >= 35) return 'text-[#fbbf24]'
  return 'text-[#ff4757]'
})

function biasColor(bias) {
  if (bias === 'bullish') return 'bg-[#00d26a]'
  if (bias === 'slightly_bullish') return 'bg-[#00d26a]/50'
  if (bias === 'bearish') return 'bg-[#ff4757]'
  if (bias === 'slightly_bearish') return 'bg-[#ff4757]/50'
  return 'bg-[#5a6478]'
}

function formatKey(key) {
  return key.replace(/_/g, ' ')
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}
</script>
