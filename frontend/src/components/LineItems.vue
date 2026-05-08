<template>
  <div class="card p-5">
    <h2 class="section-title mb-4">Line Items</h2>

    <!-- manual add row -->
    <div class="flex gap-2 items-end mb-4 p-3 bg-slate-50 rounded-lg border border-slate-200">
      <div class="flex-1">
        <label class="label">Description</label>
        <input v-model="manDesc" class="input-field" placeholder="Manual item description" />
      </div>
      <div class="w-20">
        <label class="label">Qty</label>
        <input v-model.number="manQty" type="number" min="0" class="input-field" />
      </div>
      <div class="w-24">
        <label class="label">Unit</label>
        <input v-model="manUnit" class="input-field" placeholder="pcs" />
      </div>
      <div class="w-32">
        <label class="label">Unit Price (€)</label>
        <input v-model.number="manPrice" type="number" min="0" step="0.01" class="input-field" />
      </div>
      <button @click="addManual" class="btn-primary self-end">+ Add</button>
    </div>

    <!-- items table -->
    <div class="rounded-lg border border-slate-200 overflow-hidden" v-if="store.items.length">
      <table class="w-full text-sm">
        <thead>
          <tr class="bg-slate-100 text-xs text-slate-500 uppercase tracking-wide">
            <th class="px-3 py-2 w-6"></th>
            <th class="px-3 py-2 text-left">Description</th>
            <th class="px-3 py-2 text-right">Qty</th>
            <th class="px-3 py-2 text-left">Unit</th>
            <th class="px-3 py-2 text-right">Unit Price</th>
            <th class="px-3 py-2 text-right">Line Total</th>
            <th class="px-3 py-2 text-right">Mult</th>
            <th class="px-3 py-2 w-8"></th>
          </tr>
        </thead>
        <tbody>
          <template v-for="item in store.items" :key="item.id">
            <!-- parent row -->
            <tr :class="['border-t border-slate-100', item.expanded ? 'bg-cobalt-50' : 'bg-white hover:bg-slate-50']"
                class="transition-colors">
              <td class="px-3 py-2 text-center">
                <button v-if="item.recipe?.length"
                  @click="item.expanded = !item.expanded"
                  class="text-cobalt-500 hover:text-cobalt-700 transition-colors text-xs font-bold w-5 h-5 rounded border border-cobalt-200 hover:border-cobalt-400 flex items-center justify-center">
                  {{ item.expanded ? '▼' : '▶' }}
                </button>
              </td>
              <td class="px-3 py-2 font-medium text-slate-800">{{ item.desc }}</td>
              <td class="px-3 py-2 text-right font-mono text-xs">{{ item.qty }}</td>
              <td class="px-3 py-2 text-slate-500 text-xs">{{ item.unit }}</td>
              <td class="px-3 py-2 text-right font-mono text-xs">€ {{ item.sellPrice.toFixed(4) }}</td>
              <td class="px-3 py-2 text-right font-mono text-sm font-semibold text-cobalt-700">
                € {{ item.lineTotal.toFixed(2) }}
              </td>
              <td class="px-3 py-2 text-right text-xs text-slate-400">
                {{ item.mult !== 1 ? `×${item.mult.toFixed(2)}` : '—' }}
              </td>
              <td class="px-3 py-2 text-center">
                <button @click="store.removeItem(item.id)"
                  class="text-slate-300 hover:text-red-400 transition-colors text-lg leading-none">×</button>
              </td>
            </tr>
            <!-- ingredient child rows -->
            <template v-if="item.expanded && item.recipe?.length">
              <tr v-for="(ing, j) in item.recipe" :key="j" class="ing-row border-t border-indigo-100">
                <td class="px-3 py-1.5"></td>
                <td class="px-3 py-1.5 text-indigo-700">
                  <span class="mr-1 text-indigo-300">↳</span>
                  <span class="font-medium">{{ ing.name }}</span>
                  <span v-if="ing.supplier" class="ml-2 text-indigo-400 text-xs">{{ ing.supplier }}</span>
                </td>
                <td class="px-3 py-1.5 text-right font-mono text-xs text-indigo-500">{{ ing.mg_per_capsule }} mg</td>
                <td class="px-3 py-1.5 text-xs text-indigo-400">capsule</td>
                <td class="px-3 py-1.5 text-right font-mono text-xs text-indigo-500">€ {{ ing.price_per_kg.toFixed(2) }}/kg</td>
                <td class="px-3 py-1.5 text-right font-mono text-xs text-indigo-600">
                  € {{ ((ing.mg_per_capsule / 1_000_000) * ing.price_per_kg).toFixed(6) }}
                </td>
                <td class="px-3 py-1.5 text-xs text-amber-600" colspan="2">
                  <span v-if="ing.qty_kg">{{ ing.qty_kg }} kg</span>
                  <span v-if="ing.option" class="ml-2">⚠ {{ ing.option }}</span>
                </td>
              </tr>
            </template>
          </template>
        </tbody>
      </table>
    </div>
    <div v-else class="text-sm text-slate-400 italic">No items yet. Add one from the Recipe Builder or manually above.</div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useQuoteStore } from '@/stores/quote'

const store    = useQuoteStore()
const manDesc  = ref('')
const manQty   = ref(1)
const manUnit  = ref('pcs')
const manPrice = ref(null)

function addManual() {
  if (!manDesc.value || !manPrice.value) return
  store.addItem({ desc: manDesc.value, qty: manQty.value, unitPrice: manPrice.value, unit: manUnit.value })
  manDesc.value = ''; manQty.value = 1; manUnit.value = 'pcs'; manPrice.value = null
}
</script>
