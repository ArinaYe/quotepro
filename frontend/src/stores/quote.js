import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

let quoteCounter = parseInt(localStorage.getItem('qp_counter') || '0') + 1
localStorage.setItem('qp_counter', quoteCounter)

export const useQuoteStore = defineStore('quote', () => {
  const quoteNumber = ref(`Q-${String(quoteCounter).padStart(4, '0')}`)
  const client = ref({ name: '', company: '', email: '', phone: '' })
  const items   = ref([])
  const taxRate     = ref(19)
  const discountPct = ref(0)
  const marginPct   = ref(30)
  const useMargin   = ref(false)
  const useTiered   = ref(false)
  const tiers       = ref([[0, 1.4], [500, 1.25], [1000, 1.1], [5000, 0.95]])
  const notes       = ref('')

  function tieredMult(qty) {
    if (!useTiered.value) return 1
    let m = 1
    for (const [min, mult] of [...tiers.value].sort((a,b) => a[0]-b[0]))
      if (qty >= min) m = mult
    return m
  }

  function addItem({ desc, qty, unitPrice, unit, recipe = [] }) {
    const mult = tieredMult(qty)
    let sellPrice = unitPrice * mult
    if (useMargin.value) sellPrice = (unitPrice / (1 - marginPct.value / 100)) * mult
    items.value.push({
      id: Date.now(),
      desc, qty, unit, unitPrice, sellPrice, mult,
      lineTotal: sellPrice * qty,
      recipe,
      expanded: false,
    })
  }

  function removeItem(id) { items.value = items.value.filter(i => i.id !== id) }

  function rebuildPrices() {
    items.value = items.value.map(item => {
      const mult = tieredMult(item.qty)
      let sellPrice = item.unitPrice * mult
      if (useMargin.value) sellPrice = (item.unitPrice / (1 - marginPct.value / 100)) * mult
      return { ...item, mult, sellPrice, lineTotal: sellPrice * item.qty }
    })
  }

  const subtotal    = computed(() => items.value.reduce((s, i) => s + i.lineTotal, 0))
  const discountAmt = computed(() => subtotal.value * discountPct.value / 100)
  const afterDisc   = computed(() => subtotal.value - discountAmt.value)
  const taxAmt      = computed(() => afterDisc.value * taxRate.value / 100)
  const total       = computed(() => afterDisc.value + taxAmt.value)

  function toExportData() {
    return {
      quote_number: quoteNumber.value,
      client_name: client.value.name,
      company: client.value.company,
      email: client.value.email,
      phone: client.value.phone,
      items: items.value.map(i => ({
        desc: i.desc, qty: i.qty, unit: i.unit,
        unit_price: i.unitPrice, sell_price: i.sellPrice,
        line_total: i.lineTotal, mult: i.mult,
        recipe: i.recipe,
      })),
      subtotal: subtotal.value,
      discount_pct: discountPct.value,
      discount_amt: discountAmt.value,
      tax_rate: taxRate.value,
      tax_amt: taxAmt.value,
      total: total.value,
      notes: notes.value,
    }
  }

  return {
    quoteNumber, client, items, taxRate, discountPct,
    marginPct, useMargin, useTiered, tiers, notes,
    addItem, removeItem, rebuildPrices,
    subtotal, discountAmt, afterDisc, taxAmt, total,
    toExportData,
  }
})
