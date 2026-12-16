import { ref } from 'vue'
import { useDatabase, type InventoryItem } from '~/shared/composables/useDatabase'

export const useInventory = () => {
  const db = useDatabase()
  const inventory = ref<InventoryItem[]>([])
  const isLoading = ref(false)

  const loadInventory = async () => {
    if (!db) return
    isLoading.value = true
    try {
      inventory.value = await db.inventory.toArray()
    } finally {
      isLoading.value = false
    }
  }

  const addInventoryItem = async (record: Omit<InventoryItem, 'id'>) => {
    if (!db) return
    await db.inventory.add(record as InventoryItem)
    await loadInventory()
  }

  const updateInventoryItem = async (id: number, updates: Partial<InventoryItem>) => {
    if (!db) return
    await db.inventory.update(id, updates)
    await loadInventory()
  }

  const deleteInventoryItem = async (id: number) => {
    if (!db) return
    await db.inventory.delete(id)
    await loadInventory()
  }

  // Helper to consume items automatically when vaccinating/feeding
  const consumeItem = async (name: string, amount: number) => {
    if (!db) return false
    const item = await db.inventory.where('name').equals(name).first()
    if (item && item.id) {
      if (item.quantity >= amount) {
        await db.inventory.update(item.id, { quantity: item.quantity - amount })
        await loadInventory()
        return true
      }
    }
    return false // Not enough stock or item not found
  }

  return {
    inventory,
    isLoading,
    loadInventory,
    addInventoryItem,
    updateInventoryItem,
    deleteInventoryItem,
    consumeItem
  }
}
