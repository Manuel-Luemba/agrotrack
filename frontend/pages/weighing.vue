<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    
    <!-- Header -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-3xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
          <UIcon name="i-heroicons-scale" class="text-emerald-500 w-8 h-8" />
          Controlo de Pesagens
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Histórico global de monitorização de crescimento dos animais.</p>
      </div>
      <UButton to="/animals" color="primary" icon="i-heroicons-plus" class="font-bold shadow-lg shadow-primary-500/20">Nova Pesagem</UButton>
    </div>

    <!-- Stats Overview -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-2">Total de Pesagens</p>
          <h3 class="text-3xl font-black text-gray-900 dark:text-white">{{ allWeights.length }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-2">Peso Médio Registado</p>
          <h3 class="text-3xl font-black text-emerald-600 dark:text-emerald-400">{{ avgWeight.toFixed(1) }} <span class="text-sm">kg</span></h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-2">Monitorizados</p>
          <h3 class="text-3xl font-black text-gray-900 dark:text-white">{{ uniqueAnimals }} <span class="text-sm text-gray-400">animais</span></h3>
       </UCard>
    </div>

    <!-- Global History Table -->
    <UCard class="rounded-[2.5rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
       <template #header>
          <h3 class="text-lg font-black tracking-tight">Últimas Atividades de Campo</h3>
       </template>

       <UTable :rows="allWeights" :columns="columns" :ui="{ td: { padding: 'py-4 px-6' }, th: { padding: 'py-3 px-6' } }">
          <template #animal_uuid-data="{ row }">
             <div class="flex items-center gap-3">
                <UAvatar icon="i-heroicons-identification" size="xs" color="gray" variant="soft" />
                <NuxtLink :to="`/animals/${row.animal_uuid}`" class="font-bold text-primary-600 hover:underline text-sm">
                   Ver Ficha Animal
                </NuxtLink>
             </div>
          </template>
          
          <template #weight-data="{ row }">
             <span class="font-black text-gray-900 dark:text-white">{{ row.weight }} kg</span>
          </template>

          <template #date-data="{ row }">
             <span class="text-sm text-gray-500 font-medium">{{ formatDate(row.date) }}</span>
          </template>

          <template #empty-state>
             <div class="py-12 text-center">
                <UIcon name="i-heroicons-scale" class="w-12 h-12 text-gray-200 mx-auto mb-3" />
                <p class="text-gray-400 italic">Nenhuma pesagem registada no sistema.</p>
             </div>
          </template>
       </UTable>
    </UCard>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useDatabase, type Weight } from '~/shared/composables/useDatabase'

const db = useDatabase()
const allWeights = ref<Weight[]>([])

const columns = [
  { key: 'date', label: 'Data' },
  { key: 'animal_uuid', label: 'Identificação' },
  { key: 'weight', label: 'Peso Registado' },
  { key: 'notes', label: 'Notas' }
]

const loadAllWeights = async () => {
  if (!db) return
  allWeights.value = await db.weights.orderBy('date').reverse().toArray()
}

const avgWeight = computed(() => {
  if (allWeights.value.length === 0) return 0
  const sum = allWeights.value.reduce((acc, w) => acc + w.weight, 0)
  return sum / allWeights.value.length
})

const uniqueAnimals = computed(() => {
  const ids = new Set(allWeights.value.map(w => w.animal_uuid))
  return ids.size
})

const formatDate = (date: string) => {
  return new Date(date).toLocaleDateString('pt-PT', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  })
}

onMounted(() => {
  loadAllWeights()
})
</script>
