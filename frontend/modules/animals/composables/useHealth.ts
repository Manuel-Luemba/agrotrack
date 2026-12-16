import { ref } from 'vue'
import { useDatabase, type HealthRecord } from '~/shared/composables/useDatabase'

export const useHealth = () => {
  const db = useDatabase()
  const healthRecords = ref<HealthRecord[]>([])
  const isLoading = ref(false)

  const loadHealthRecords = async (animalUuid: string) => {
    if (!db) return
    isLoading.value = true
    try {
      healthRecords.value = await db.health_records
        .where('animal_uuid')
        .equals(animalUuid)
        .sortBy('date')
      healthRecords.value.reverse() // Recentes primeiro
    } finally {
      isLoading.value = false
    }
  }

  const addHealthRecord = async (record: Omit<HealthRecord, 'id'>) => {
    if (!db) return
    await db.health_records.add(record as HealthRecord)
    await loadHealthRecords(record.animal_uuid)
  }

  const deleteRecord = async (id: number, animalUuid: string) => {
    if (!db) return
    await db.health_records.delete(id)
    await loadHealthRecords(animalUuid)
  }

  return {
    healthRecords,
    isLoading,
    loadHealthRecords,
    addHealthRecord,
    deleteRecord
  }
}
