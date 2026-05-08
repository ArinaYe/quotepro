<template>
  <div class="flex flex-col gap-4">

    <!-- pricing rules -->
    <div class="card p-5">
      <h2 class="section-title mb-4">Pricing Rules</h2>

      <label class="label">Tax Rate (%)</label>
      <input v-model.number="store.taxRate" type="number" min="0" max="50" step="0.5"
             class="input-field mb-3" @change="store.rebuildPrices()" />

      <label class="label">Discount on Total (%)</label>
      <input v-model.number="store.discountPct" type="number" min="0" max="100"
             class="input-field mb-4" />

      <!-- margin rule -->
      <div class="flex items-center gap-2 mb-2">
        <input type="checkbox" v-model="store.useMargin" id="margin"
               class="accent-cobalt-700 w-4 h-4" @change="store.rebuildPrices()" />
        <label for="margin" class="text-sm font-medium text-slate-700">Apply Margin Rule</label>
      </div>
      <div v-if="store.useMargin" class="mb-4">
        <label class="label">Target Margin (%)</label>
        <input v-model.number="store.marginPct" type="number" min="0" max="90"
               class="input-field" @change="store.rebuildPrices()" />
      </div>

      <!-- tiered pricing -->
      <div class="flex items-center justify-between mb-2">
        <div class="flex items-center gap-2">
          <input type="checkbox" v-model="store.useTiered" id="tiered"
                 class="accent-cobalt-700 w-4 h-4" @change="store.rebuildPrices()" />
          <label for="tiered" class="text-sm font-medium text-slate-700">Tiered Pricing</label>
        </div>
        <button v-if="store.useTiered" @click="showTiers = !showTiers" class="btn-ghost text-xs">
          {{ showTiers ? 'Hide' : 'Edit Tiers' }}
        </button>
      </div>
      <div v-if="store.useTiered && showTiers" class="bg-slate-50 rounded-lg p-3 border border-slate-200 mb-3">
        <div class="text-xs text-slate-500 mb-2 grid grid-cols-3 gap-2 font-semibold uppercase tracking-wide">
          <span>Min Bottles</span><span>Multiplier</span><span></span>
        </div>
        <div v-for="(tier, i) in store.tiers" :key="i" class="grid grid-cols-3 gap-2 mb-1.5 items-center">
          <input v-model.number="tier[0]" type="number" class="input-field text-xs py-1" @change="store.rebuildPrices()" />
          <input v-model.number="tier[1]" type="number" step="0.01" class="input-field text-xs py-1" @change="store.rebuildPrices()" />
          <button @click="removeTier(i)" class="text-slate-300 hover:text-red-400 text-lg">×</button>
        </div>
        <button @click="addTier" class="btn-ghost text-xs mt-1">+ Add tier</button>
      </div>
    </div>

    <!-- summary -->
    <div class="card p-5">
      <h2 class="section-title mb-4">Summary</h2>
      <div class="space-y-2 text-sm">
        <div class="flex justify-between text-slate-600">
          <span>Subtotal</span>
          <span class="font-mono">€ {{ fmt(store.subtotal) }}</span>
        </div>
        <div class="flex justify-between text-slate-500">
          <span>Discount ({{ store.discountPct }}%)</span>
          <span class="font-mono text-slate-400">- € {{ fmt(store.discountAmt) }}</span>
        </div>
        <div class="flex justify-between text-slate-500">
          <span>Tax ({{ store.taxRate }}%)</span>
          <span class="font-mono">€ {{ fmt(store.taxAmt) }}</span>
        </div>
        <div class="border-t border-slate-200 pt-2 flex justify-between font-bold text-cobalt-700 text-base">
          <span>TOTAL</span>
          <span class="font-mono">€ {{ fmt(store.total) }}</span>
        </div>
      </div>
    </div>

    <!-- notes -->
    <div class="card p-5">
      <label class="label">Notes</label>
      <textarea v-model="store.notes" class="input-field resize-none" rows="4"
                placeholder="Add any notes or terms…" />
    </div>

    <!-- actions -->
    <button @click="$emit('export-pdf')" class="btn-primary w-full py-3 text-base">
      📄 Export PDF
    </button>
    <button @click="$emit('save-json')" class="btn-secondary w-full">
      💾 Save JSON
    </button>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useQuoteStore } from '@/stores/quote'

const store     = useQuoteStore()
const showTiers = ref(false)

defineEmits(['export-pdf', 'save-json'])

function fmt(n) { return Number(n).toLocaleString('de-DE', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) }
function addTier()      { store.tiers.push([0, 1.0]); store.rebuildPrices() }
function removeTier(i)  { store.tiers.splice(i, 1);   store.rebuildPrices() }
</script>
