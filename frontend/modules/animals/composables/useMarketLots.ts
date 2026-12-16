import { ref } from 'vue'
import { useDatabase, type MarketLot } from '~/shared/composables/useDatabase'

export const useMarketLots = () => {
  const db = useDatabase()
  const lots = ref<MarketLot[]>([])
  const isLoading = ref(false)

  const loadLots = async () => {
    if (!db) return
    isLoading.value = true
    try {
      lots.value = await db.market_lots.toArray()
    } finally {
      isLoading.value = false
    }
  }

  const addLot = async (lotData: Omit<MarketLot, 'id'>) => {
    if (!db) return
    await db.market_lots.add(lotData as MarketLot)
    await loadLots()
  }

  const updateLot = async (id: number, updates: Partial<MarketLot>) => {
    if (!db) return
    await db.market_lots.update(id, updates)
    await loadLots()
  }

  const deleteLot = async (id: number) => {
    if (!db) return
    await db.market_lots.delete(id)
    await loadLots()
  }

  return {
    lots,
    isLoading,
    loadLots,
    addLot,
    updateLot,
    deleteLot
  }
}
