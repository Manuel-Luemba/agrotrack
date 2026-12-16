<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    
    <!-- SaaS Header: Tenant Info -->
    <div class="flex items-center gap-2 mb-2">
       <UBadge color="primary" variant="soft" size="xs" class="rounded-full font-black uppercase tracking-widest px-3">
          SaaS Multi-Tenant Mode
       </UBadge>
       <span class="text-[10px] font-bold text-gray-400 uppercase">Tenant ID: AT-99234 (Fazenda Principal)</span>
    </div>

    <!-- Main Header -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
      <div>
        <h1 class="text-4xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
          <UIcon name="i-heroicons-sparkles" class="text-indigo-500 w-10 h-10" />
          Centro de Reprodução
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Monitorização de ciclos, diagnósticos de gestação e previsão de partos.</p>
      </div>
      <div class="flex gap-3">
         <UButton color="white" icon="i-heroicons-printer" class="font-bold">Exportar Mapa</UButton>
         <UButton to="/animals" color="indigo" icon="i-heroicons-plus" class="font-bold shadow-lg shadow-indigo-500/20">Novo Ciclo</UButton>
      </div>
    </div>

    <!-- Reproduction Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-emerald-500">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Fêmeas Prenhas</p>
          <h3 class="text-3xl font-black text-emerald-600 dark:text-emerald-400">{{ pregnantCount }}</h3>
          <p class="text-[10px] text-gray-400 mt-2 font-bold">Taxa de Sucesso: {{ successRate }}%</p>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Diagnósticos Pendentes</p>
          <h3 class="text-3xl font-black text-orange-500">{{ pendingCount }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-indigo-500">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Partos Previstos (30d)</p>
          <h3 class="text-3xl font-black text-indigo-600 dark:text-indigo-400">{{ upcomingBirths }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Total de Ciclos</p>
          <h3 class="text-3xl font-black text-gray-900 dark:text-white">{{ records.length }}</h3>
       </UCard>
    </div>

    <!-- Birth Calendar / List -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
       <!-- Detailed List -->
       <div class="lg:col-span-2">
          <UCard class="rounded-[2.5rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
             <template #header>
                <div class="flex items-center justify-between">
                   <h3 class="text-lg font-black tracking-tight">Histórico de Atividade Reprodutiva</h3>
                   <USelectMenu v-model="statusFilter" :options="['Todos', 'Pendente', 'Prenha', 'Vazia', 'Aborto']" size="xs" class="w-32" />
                </div>
             </template>

             <UTable :rows="filteredRecords" :columns="columns">
                <template #animal_uuid-data="{ row }">
                   <NuxtLink :to="`/animals/${row.animal_uuid}`" class="font-bold text-indigo-600 hover:underline text-sm">
                      Ver Matriz
                   </NuxtLink>
                </template>
                
                <template #status-data="{ row }">
                   <UBadge :color="statusColor(row.status)" variant="soft" size="xs" class="rounded-full px-3">
                      {{ row.status }}
                   </UBadge>
                </template>

                <template #expected_birth_date-data="{ row }">
                   <span v-if="row.status === 'Prenha'" class="text-sm font-black text-indigo-600">
                      {{ formatDate(row.expected_birth_date) }}
                   </span>
                   <span v-else class="text-gray-400 italic text-xs">Aguardando Conf.</span>
                </template>
             </UTable>
          </UCard>
       </div>

       <!-- Side Insights -->
       <div class="space-y-6">
          <UCard class="rounded-[2rem] bg-indigo-900 text-white border-0 shadow-xl overflow-hidden relative">
             <UIcon name="i-heroicons-sparkles" class="absolute -right-4 -top-4 w-32 h-32 text-white/10 rotate-12" />
             <div class="relative z-10">
                <h4 class="text-lg font-black mb-2">Dica de Manejo</h4>
                <p class="text-xs text-indigo-200 leading-relaxed">As fêmeas com parto previsto para os próximos 15 dias devem ser movidas para o piquete de maternidade para monitorização 24/7.</p>
                <UButton color="white" variant="link" size="xs" class="mt-4 p-0 text-white font-bold underline">Ler mais sobre protocolos</UButton>
             </div>
          </UCard>

          <UCard class="rounded-[2rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
             <h4 class="text-sm font-black uppercase tracking-widest text-gray-400 mb-4">Top Reprodutores (Parceiros)</h4>
             <div class="space-y-3">
                <div v-for="p in topPartners" :key="p.tag" class="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800/50 rounded-xl">
                   <span class="font-bold text-sm">{{ p.tag }}</span>
                   <UBadge color="gray" variant="soft" size="xs">{{ p.count }} cobrições</UBadge>
                </div>
             </div>
          </UCard>
       </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useDatabase, type ReproductionRecord } from '~/shared/composables/useDatabase'

const db = useDatabase()
const records = ref<ReproductionRecord[]>([])
const statusFilter = ref('Todos')

const columns = [
  { key: 'date', label: 'Data Evento' },
  { key: 'animal_uuid', label: 'Matriz' },
  { key: 'type', label: 'Tipo' },
  { key: 'status', label: 'Estado' },
  { key: 'expected_birth_date', label: 'Prev. Parto' }
]

const loadRecords = async () => {
  if (!db) return
  records.value = await db.reproduction.orderBy('date').reverse().toArray()
}

const filteredRecords = computed(() => {
  if (statusFilter.value === 'Todos') return records.value
  return records.value.filter(r => r.status === statusFilter.value)
})

const pregnantCount = computed(() => records.value.filter(r => r.status === 'Prenha').length)
const pendingCount = computed(() => records.value.filter(r => r.status === 'Pendente').length)
const successRate = computed(() => {
  if (records.value.length === 0) return 0
  const totals = records.value.filter(r => r.status !== 'Pendente').length
  if (totals === 0) return 0
  return Math.round((pregnantCount.value / totals) * 100)
})

const upcomingBirths = computed(() => {
  const next30Days = new Date()
  next30Days.setDate(next30Days.getDate() + 30)
  return records.value.filter(r => 
    r.status === 'Prenha' && 
    r.expected_birth_date && 
    new Date(r.expected_birth_date) <= next30Days
  ).length
})

const topPartners = computed(() => {
  const counts: Record<string, number> = {}
  records.value.forEach(r => {
    if (r.partner_tag) counts[r.partner_tag] = (counts[r.partner_tag] || 0) + 1
  })
  return Object.entries(counts)
    .map(([tag, count]) => ({ tag, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 3)
})

const statusColor = (status: string) => {
  switch (status) {
    case 'Prenha': return 'emerald'
    case 'Vazia': return 'red'
    case 'Aborto': return 'orange'
    default: return 'gray'
  }
}

const formatDate = (date?: string) => {
  if (!date) return 'N/A'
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
