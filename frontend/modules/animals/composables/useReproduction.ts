import { ref } from 'vue'
import { useDatabase, type ReproductionRecord } from '~/shared/composables/useDatabase'

export const useReproduction = () => {
  const db = useDatabase()
  const reproRecords = ref<ReproductionRecord[]>([])
  const isLoading = ref(false)

  const loadReproRecords = async (animalUuid: string) => {
    if (!db) return
    isLoading.value = true
    try {
      reproRecords.value = await db.reproduction
        .where('animal_uuid')
        .equals(animalUuid)
        .sortBy('date')
      reproRecords.value.reverse()
    } finally {
      isLoading.value = false
    }
  }

  const addReproRecord = async (record: Omit<ReproductionRecord, 'id'>) => {
    if (!db) return
    
    // Calcular data prevista de parto (Média de 283 dias para bovinos, por exemplo)
    // No futuro isto pode ser dinâmico por espécie
    const date = new Date(record.date)
    date.setDate(date.getDate() + 283) 
    record.expected_birth_date = date.toISOString().split('T')[0]
    
    await db.reproduction.add(record as ReproductionRecord)
    await loadReproRecords(record.animal_uuid)
  }

  const updateReproStatus = async (id: number, status: ReproductionRecord['status'], animalUuid: string) => {
    if (!db) return
    await db.reproduction.update(id, { status })
    await loadReproRecords(animalUuid)
  }

  return {
    reproRecords,
    isLoading,
    loadReproRecords,
    addReproRecord,
    updateReproStatus
  }
}
