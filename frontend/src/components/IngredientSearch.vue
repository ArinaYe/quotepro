<template>
  <div class="relative" ref="wrapper">
    <input
      ref="inputEl"
      v-model="query"
      @input="onInput"
      @keydown.down.prevent="moveActive(1)"
      @keydown.up.prevent="moveActive(-1)"
      @keydown.enter.prevent="pickActive"
      @keydown.esc="close"
      @focus="if(results.length) open = true"
      :placeholder="placeholder"
      class="input-field pr-8"
    />
    <span v-if="query" @click="clear"
      class="absolute right-2 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 cursor-pointer text-lg leading-none">×</span>

    <div v-if="open && results.length" class="search-dropdown fade-slide mt-1">
      <!-- header -->
      <div class="flex items-center justify-between px-3 py-2 bg-slate-50 border-b border-slate-200 text-xs text-slate-500 shrink-0">
        <span><b class="text-cobalt-700">{{ results.length }}</b> result{{ results.length !== 1 ? 's' : '' }}</span>
        <span>↑↓ navigate &nbsp;·&nbsp; Enter / click to select &nbsp;·&nbsp; Esc to close</span>
      </div>
      <!-- table -->
      <div class="overflow-y-auto">
        <table>
          <thead>
            <tr>
              <th style="width:38%">Ingredient</th>
              <th style="width:18%">Supplier</th>
              <th style="width:12%;text-align:right">Qty (kg)</th>
              <th style="width:12%;text-align:right">€ / kg</th>
              <th style="width:20%">Option</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(item, idx) in results"
              :key="idx"
              :class="['cursor-pointer', idx === activeIdx ? 'active' : item.option ? 'opt-row' : '']"
              @mouseenter="activeIdx = idx"
              @click="pick(item)"
            >
              <td class="font-medium">{{ item.name }}</td>
              <td class="muted">{{ item.supplier }}</td>
              <td class="muted" style="text-align:right">{{ item.qty_kg }}</td>
              <td style="text-align:right">
                <span v-if="item.price_valid" class="font-mono">€ {{ item.price_per_kg.toFixed(2) }}</span>
                <span v-else class="text-amber-600 text-xs">—</span>
              </td>
              <td class="muted text-xs">{{ item.option }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { searchCatalogue } from '@/utils/api'
import { useDebounceFn, onClickOutside } from '@vueuse/core'

const props = defineProps({ placeholder: { type: String, default: 'Search ingredient…' } })
const emit  = defineEmits(['select'])

const query     = ref('')
const results   = ref([])
const open      = ref(false)
const activeIdx = ref(0)
const wrapper   = ref(null)
const inputEl   = ref(null)

onClickOutside(wrapper, () => { open.value = false })

const doSearch = useDebounceFn(async () => {
  if (!query.value.trim()) { results.value = []; open.value = false; return }
  results.value = await searchCatalogue(query.value)
  activeIdx.value = 0
  open.value = results.value.length > 0
}, 180)

function onInput() { doSearch() }

function moveActive(dir) {
  if (!open.value) return
  activeIdx.value = Math.max(0, Math.min(results.value.length - 1, activeIdx.value + dir))
}

function pickActive() { if (results.value[activeIdx.value]) pick(results.value[activeIdx.value]) }

function pick(item) {
  emit('select', item)
  query.value = item.name
  open.value  = false
}

function close() { open.value = false }
function clear() { query.value = ''; results.value = []; open.value = false; emit('select', null) }

defineExpose({ focus: () => inputEl.value?.focus() })
</script>
