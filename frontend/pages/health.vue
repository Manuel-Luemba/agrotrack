<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    
    <!-- Header -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-3xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
          <UIcon name="i-heroicons-heart" class="text-pink-500 w-8 h-8" />
          Sanidade Animal
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Gestão de vacinas, tratamentos e calendário profilático.</p>
      </div>
      <div class="flex gap-3">
         <UButton to="/animals" color="primary" icon="i-heroicons-plus" class="font-bold shadow-lg shadow-pink-500/20">Novo Registo</UButton>
      </div>
    </div>

    <!-- Quick Stats -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Total Vacinas</p>
          <h3 class="text-2xl font-black text-gray-900 dark:text-white">{{ vaccineCount }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Tratamentos</p>
          <h3 class="text-2xl font-black text-gray-900 dark:text-white">{{ treatmentCount }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-l-4 border-pink-500">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Última Atividade</p>
          <h3 class="text-sm font-bold text-gray-900 dark:text-white">{{ lastActivityDate }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Alertas Próximos</p>
          <h3 class="text-2xl font-black text-orange-500">0</h3>
       </UCard>
    </div>

    <!-- Health History -->
    <UCard class="rounded-[2.5rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
       <template #header>
          <div class="flex items-center justify-between">
             <h3 class="text-lg font-black tracking-tight">Histórico Clínico da Fazenda</h3>
             <USelectMenu v-model="filterType" :options="['Todos', 'Vacina', 'Tratamento', 'Exame']" size="xs" class="w-32" />
          </div>
       </template>

       <UTable :rows="filteredRecords" :columns="columns">
          <template #animal_uuid-data="{ row }">
             <NuxtLink :to="`/animals/${row.animal_uuid}`" class="font-bold text-primary-600 hover:underline text-sm">
                Ver Animal
             </NuxtLink>
          </template>

          <template #type-data="{ row }">
             <UBadge :color="row.type === 'Vacina' ? 'pink' : 'blue'" variant="soft" size="xs" class="rounded-full">
                {{ row.type }}
             </UBadge>
          </template>

          <template #name-data="{ row }">
             <span class="font-bold text-gray-900 dark:text-white">{{ row.name }}</span>
          </template>

          <template #date-data="{ row }">
             <span class="text-sm text-gray-500">{{ formatDate(row.date) }}</span>
          </template>

          <template #empty-state>
             <div class="py-12 text-center">
                <UIcon name="i-heroicons-heart" class="w-12 h-12 text-gray-200 mx-auto mb-3" />
                <p class="text-gray-400 italic">Sem registos sanitários na base de dados.</p>
             </div>
          </template>
       </UTable>
    </UCard>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useDatabase, type HealthRecord } from '~/shared/composables/useDatabase'

const db = useDatabase()
const records = ref<HealthRecord[]>([])
const filterType = ref('Todos')

const columns = [
  { key: 'date', label: 'Data' },
  { key: 'animal_uuid', label: 'Animal' },
  { key: 'type', label: 'Tipo' },
  { key: 'name', label: 'Nome/Medicamento' },
  { key: 'dosage', label: 'Dose' }
]

const loadRecords = async () => {
  if (!db) return
  records.value = await db.health_records.orderBy('date').reverse().toArray()
}

const filteredRecords = computed(() => {
  if (filterType.value === 'Todos') return records.value
  return records.value.filter(r => r.type === filterType.value)
})

const vaccineCount = computed(() => records.value.filter(r => r.type === 'Vacina').length)
const treatmentCount = computed(() => records.value.filter(r => r.type === 'Tratamento').length)

const lastActivityDate = computed(() => {
  if (records.value.length === 0) return 'Sem registos'
  return formatDate(records.value[0].date)
})

const formatDate = (date: string) => {
  return new Date(date).toLocaleDateString('pt-PT', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  })
}

onMounted(() => {
  loadRecords()
})
</script>
