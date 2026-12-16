import { ref } from 'vue'
import { useDatabase, type Weight } from '~/shared/composables/useDatabase'

export const useWeights = () => {
  const db = useDatabase()
  const animalWeights = ref<Weight[]>([])
  const isLoading = ref(false)

  const loadWeights = async (animalUuid: string) => {
    if (!db) return
    isLoading.value = true
    try {
      animalWeights.value = await db.weights
        .where('animal_uuid')
        .equals(animalUuid)
        .sortBy('date')
      // Inverter para mostrar os mais recentes primeiro na UI se necessário
      animalWeights.value.reverse()
    } finally {
      isLoading.value = false
    }
  }

  const addWeight = async (weightData: Omit<Weight, 'id'>) => {
    if (!db) return
    await db.weights.add(weightData as Weight)
    await loadWeights(weightData.animal_uuid)
  }

  const deleteWeight = async (id: number, animalUuid: string) => {
    if (!db) return
    await db.weights.delete(id)
    await loadWeights(animalUuid)
  }

  /**
   * Calcula o Ganho Médio Diário entre as duas últimas pesagens
   * Retorna o valor em kg/dia
   */
  const calculateGMD = (weights: Weight[]) => {
    if (weights.length < 2) return 0
    
    // Sort by date ascending to get chronological order
    const sorted = [...weights].sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
    
    const last = sorted[sorted.length - 1]
    const previous = sorted[sorted.length - 2]
    
    const weightDiff = last.weight - previous.weight
    const dateDiff = (new Date(last.date).getTime() - new Date(previous.date).getTime()) / (1000 * 60 * 60 * 24)
    
    if (dateDiff <= 0) return 0
    return weightDiff / dateDiff
  }

  const calculateSlaughterDate = (weights: Weight[], targetWeight = 450) => {
    if (weights.length < 2) return null
    const gmd = calculateGMD(weights)
    if (gmd <= 0) return null

    const sorted = [...weights].sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
    const lastWeight = sorted[sorted.length - 1]

    if (lastWeight.weight >= targetWeight) return 'Meta Atingida!'

    const weightNeeded = targetWeight - lastWeight.weight
    const daysNeeded = weightNeeded / gmd

    const targetDate = new Date(lastWeight.date)
    targetDate.setDate(targetDate.getDate() + daysNeeded)

    return targetDate.toLocaleDateString('pt-AO', { month: 'long', year: 'numeric' })
  }

  return {
    animalWeights,
    isLoading,
    loadWeights,
    addWeight,
    deleteWeight,
    calculateGMD,
    calculateSlaughterDate
  }
}
