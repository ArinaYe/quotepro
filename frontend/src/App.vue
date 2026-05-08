<template>
  <div class="min-h-screen bg-slate-50">

    <!-- header -->
    <header class="bg-cobalt-700 text-white px-6 py-4 flex items-center justify-between shadow-md sticky top-0 z-40">
      <div class="flex items-center gap-3">
        <span class="font-display text-2xl tracking-tight">QuotePro</span>
        <span class="text-cobalt-300 text-sm font-mono hidden sm:block">{{ store.quoteNumber }}</span>
      </div>
      <div class="flex items-center gap-3 text-sm text-cobalt-200">
        <span class="hidden md:block">{{ today }}</span>
        <span v-if="catalogueCount" class="bg-cobalt-800 rounded-full px-3 py-0.5 text-xs font-medium">
          {{ catalogueCount }} ingredients
        </span>
      </div>
    </header>

    <!-- client details bar -->
    <div class="bg-white border-b border-slate-200 px-6 py-3">
      <div class="max-w-7xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-3">
        <div>
          <label class="label">Client Name</label>
          <input v-model="store.client.name" class="input-field" placeholder="Jane Smith" />
        </div>
        <div>
          <label class="label">Company</label>
          <input v-model="store.client.company" class="input-field" placeholder="Acme GmbH" />
        </div>
        <div>
          <label class="label">Email</label>
          <input v-model="store.client.email" class="input-field" placeholder="jane@acme.com" />
        </div>
        <div>
          <label class="label">Phone</label>
          <input v-model="store.client.phone" class="input-field" placeholder="+49 …" />
        </div>
      </div>
    </div>

    <!-- main content -->
    <main class="max-w-7xl mx-auto px-4 py-6 flex gap-6 items-start">

      <!-- left: scrollable content -->
      <div class="flex-1 flex flex-col gap-6 min-w-0">
        <RecipeBuilder />
        <LineItems />
      </div>

      <!-- right: sticky sidebar -->
      <aside class="w-72 shrink-0 sticky top-20">
        <Sidebar @export-pdf="onExportPdf" @save-json="onSaveJson" />
      </aside>
    </main>

    <!-- toast -->
    <transition name="toast">
      <div v-if="toast" class="fixed bottom-6 right-6 bg-cobalt-700 text-white px-5 py-3 rounded-xl shadow-xl text-sm font-medium z-50">
        {{ toast }}
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useQuoteStore } from '@/stores/quote'
import { api, exportPdf } from '@/utils/api'
import RecipeBuilder from '@/components/RecipeBuilder.vue'
import LineItems     from '@/components/LineItems.vue'
import Sidebar       from '@/components/Sidebar.vue'

const store          = useQuoteStore()
const catalogueCount = ref(null)
const toast          = ref('')
const today          = new Date().toLocaleDateString('de-DE', { day:'2-digit', month:'short', year:'numeric' })

onMounted(async () => {
  try {
    const r = await api.get('/catalogue/count')
    catalogueCount.value = r.data.count
  } catch { catalogueCount.value = null }
})

function showToast(msg) {
  toast.value = msg
  setTimeout(() => toast.value = '', 2800)
}

async function onExportPdf() {
  try {
    await exportPdf(store.toExportData())
    showToast('✅ PDF exported!')
  } catch { showToast('❌ PDF export failed — is the backend running?') }
}

function onSaveJson() {
  const data = JSON.stringify(store.toExportData(), null, 2)
  const blob = new Blob([data], { type: 'application/json' })
  const url  = URL.createObjectURL(blob)
  const a    = document.createElement('a')
  a.href = url; a.download = `${store.quoteNumber}.json`; a.click()
  URL.revokeObjectURL(url)
  showToast('✅ JSON saved!')
}
</script>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all .25s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(10px); }
</style>
