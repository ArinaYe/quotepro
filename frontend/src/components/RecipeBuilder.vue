<template>
  <div class="card p-5">
    <h2 class="section-title mb-4">Recipe Builder</h2>

    <!-- product + bottle params -->
    <div class="grid grid-cols-3 gap-3 mb-4">
      <div>
        <label class="label">Product name</label>
        <input v-model="productName" class="input-field" placeholder="e.g. Immune Booster" />
      </div>
      <div>
        <label class="label">Capsules / bottle</label>
        <input v-model.number="capsPerBottle" type="number" min="1" class="input-field" />
      </div>
      <div>
        <label class="label">Bottles ordered</label>
        <input v-model.number="bottlesOrdered" type="number" min="1" class="input-field" />
      </div>
    </div>

    <!-- ingredient search row -->
    <div class="flex gap-2 items-end mb-3 p-3 bg-slate-50 rounded-lg border border-slate-200">
      <div class="flex-1">
        <label class="label">Search ingredient</label>
        <IngredientSearch @select="onSelect" placeholder="Type to search…" />
      </div>
      <div class="w-28">
        <label class="label">mg / capsule</label>
        <input v-model.number="mgPerCap" type="number" min="0" class="input-field" placeholder="e.g. 300" />
      </div>
      <div class="w-28">
        <label class="label">€ / kg</label>
        <input v-model.number="pricePerKg" type="number" min="0" step="0.01" class="input-field" />
      </div>
      <button @click="addIngredient" class="btn-primary whitespace-nowrap self-end">+ Add</button>
    </div>

    <!-- ingredients table -->
    <div class="rounded-lg border border-slate-200 overflow-hidden mb-3" v-if="ingredients.length">
      <table class="w-full text-sm">
        <thead>
          <tr class="bg-slate-100 text-xs text-slate-500 uppercase tracking-wide">
            <th class="px-3 py-2 text-left">Ingredient</th>
            <th class="px-3 py-2 text-left">Supplier</th>
            <th class="px-3 py-2 text-right">mg / cap</th>
            <th class="px-3 py-2 text-right">€ / kg</th>
            <th class="px-3 py-2 text-right">Qty (kg)</th>
            <th class="px-3 py-2 text-left">Option</th>
            <th class="px-3 py-2 text-right">Cost / cap</th>
            <th class="px-3 py-2 w-8"></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(ing, i) in ingredients" :key="i"
              :class="['border-t border-slate-100', i % 2 === 0 ? 'bg-white' : 'bg-slate-50']">
            <td class="px-3 py-2 font-medium text-slate-800">{{ ing.name }}</td>
            <td class="px-3 py-2 text-slate-500 text-xs">{{ ing.supplier }}</td>
            <td class="px-3 py-2 text-right font-mono text-xs">{{ ing.mg_per_capsule }}</td>
            <td class="px-3 py-2 text-right font-mono text-xs">€ {{ ing.price_per_kg.toFixed(2) }}</td>
            <td class="px-3 py-2 text-right text-slate-500 text-xs">{{ ing.qty_kg }}</td>
            <td class="px-3 py-2 text-xs text-amber-700">{{ ing.option }}</td>
            <td class="px-3 py-2 text-right font-mono text-xs text-cobalt-700">
              € {{ costPerCap(ing).toFixed(6) }}
            </td>
            <td class="px-3 py-2 text-center">
              <button @click="removeIngredient(i)" class="text-slate-300 hover:text-red-400 transition-colors text-lg leading-none">×</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else class="text-sm text-slate-400 italic mb-3">No ingredients added yet.</div>

    <!-- totals + add to quote -->
    <div class="flex items-center justify-between gap-4">
      <div class="flex gap-4">
        <div class="bg-slate-50 rounded-lg px-4 py-2 border border-slate-200">
          <div class="text-xs text-slate-500 mb-0.5">RM cost / capsule</div>
          <div class="font-mono text-sm text-cobalt-700 font-semibold">€ {{ totalCostPerCap.toFixed(6) }}</div>
        </div>
        <div class="bg-slate-50 rounded-lg px-4 py-2 border border-slate-200">
          <div class="text-xs text-slate-500 mb-0.5">RM cost / bottle</div>
          <div class="font-mono text-sm text-cobalt-700 font-semibold">€ {{ totalCostPerBottle.toFixed(4) }}</div>
        </div>
        <div class="bg-cobalt-50 rounded-lg px-4 py-2 border border-cobalt-200">
          <div class="text-xs text-cobalt-600 mb-0.5">Total RM cost</div>
          <div class="font-mono text-sm text-cobalt-800 font-bold">€ {{ totalRM.toFixed(2) }}</div>
        </div>
      </div>
      <button @click="addToQuote" :disabled="!ingredients.length"
              class="btn-primary disabled:opacity-40 disabled:cursor-not-allowed px-6">
        Add to Quote →
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import IngredientSearch from './IngredientSearch.vue'
import { useQuoteStore } from '@/stores/quote'

const store          = useQuoteStore()
const productName    = ref('')
const capsPerBottle  = ref(60)
const bottlesOrdered = ref(100)
const mgPerCap       = ref(null)
const pricePerKg     = ref(null)
const selectedItem   = ref(null)
const ingredients    = ref([])

function onSelect(item) {
  selectedItem.value = item
  if (item) {
    if (item.price_valid) pricePerKg.value = item.price_per_kg
    else pricePerKg.value = null
  }
}

function costPerCap(ing) {
  return (ing.mg_per_capsule / 1_000_000) * ing.price_per_kg
}

const totalCostPerCap    = computed(() => ingredients.value.reduce((s, i) => s + costPerCap(i), 0))
const totalCostPerBottle = computed(() => totalCostPerCap.value * capsPerBottle.value)
const totalRM            = computed(() => totalCostPerBottle.value * bottlesOrdered.value)

function addIngredient() {
  if (!selectedItem.value || !mgPerCap.value || !pricePerKg.value) {
    alert('Please select an ingredient and fill in mg/capsule and €/kg.')
    return
  }
  ingredients.value.push({
    name:           selectedItem.value.name,
    supplier:       selectedItem.value.supplier || '',
    mg_per_capsule: mgPerCap.value,
    price_per_kg:   pricePerKg.value,
    qty_kg:         selectedItem.value.qty_kg || '',
    option:         selectedItem.value.option || '',
  })
  mgPerCap.value     = null
  pricePerKg.value   = null
  selectedItem.value = null
}

function removeIngredient(i) { ingredients.value.splice(i, 1) }

function addToQuote() {
  if (!ingredients.value.length) return
  const name = productName.value.trim() || 'Custom Supplement'
  const desc = `${name} (${capsPerBottle.value} caps/bottle, ${ingredients.value.length} ingredients)`
  store.addItem({
    desc,
    qty: bottlesOrdered.value,
    unitPrice: totalCostPerBottle.value,
    unit: 'bottle',
    recipe: ingredients.value.map(i => ({ ...i })),
  })
  // reset
  productName.value   = ''
  capsPerBottle.value = 60
  bottlesOrdered.value = 100
  ingredients.value   = []
}
</script>
