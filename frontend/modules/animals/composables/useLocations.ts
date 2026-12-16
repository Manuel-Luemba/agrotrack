import { ref } from 'vue'
import { useDatabase, type Location } from '~/shared/composables/useDatabase'

export const useLocations = () => {
  const db = useDatabase()
  const locations = ref<Location[]>([])
  const isLoading = ref(false)

  const loadLocations = async () => {
    if (!db) return
    isLoading.value = true
    try {
      locations.value = await db.locations.toArray()
    } finally {
      isLoading.value = false
    }
  }

  const addLocation = async (record: Omit<Location, 'id'>) => {
    if (!db) return
    await db.locations.add(record as Location)
    await loadLocations()
  }

  const updateLocation = async (id: number, updates: Partial<Location>) => {
    if (!db) return
    await db.locations.update(id, updates)
    await loadLocations()
  }

  const deleteLocation = async (id: number) => {
    if (!db) return
    await db.locations.delete(id)
    await loadLocations()
  }

  return {
    locations,
    isLoading,
    loadLocations,
    addLocation,
    updateLocation,
    deleteLocation
  }
}
