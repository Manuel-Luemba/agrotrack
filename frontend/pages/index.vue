<template>
  <div class="space-y-10 pb-12">
    <!-- Header Hero Section -->
    <section class="relative overflow-hidden rounded-3xl bg-gradient-to-br from-primary-600 via-primary-700 to-primary-900 p-8 lg:p-12 text-white shadow-2xl shadow-primary-500/20">
      <div class="absolute right-0 top-0 translate-x-1/4 -translate-y-1/4 opacity-10 pointer-events-none">
        <UIcon name="i-heroicons-globe-europe-africa" class="w-96 h-96" />
      </div>
      
      <div class="relative z-10 max-w-3xl">
        <UBadge color="white" variant="soft" size="sm" class="rounded-full font-black text-[10px] uppercase tracking-widest mb-6">AgroTrack v1.0 Enterprise</UBadge>
        <h1 class="text-4xl lg:text-6xl font-black tracking-tighter leading-tight mb-4">
          Bem-vindo ao Painel de <span class="text-primary-300">Alta Performance</span>
        </h1>
        <p class="text-lg text-primary-100 font-medium opacity-90 mb-8 max-w-xl">
          Controle total da sua exploração pecuária com sincronização em tempo real e inteligência de dados offline-first.
        </p>
        <div class="flex flex-wrap gap-4">
          <UButton to="/animals" size="xl" color="white" class="font-bold rounded-2xl px-8 shadow-lg shadow-white/10" icon="i-heroicons-identification">Ver Animais</UButton>
          <UButton color="white" variant="ghost" size="xl" class="font-bold rounded-2xl px-8 border border-white/20 hover:bg-white/10" icon="i-heroicons-presentation-chart-line">Relatórios</UButton>
        </div>
      </div>
    </section>

    <!-- Quick Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      <UCard v-for="stat in stats" :key="stat.label" class="group hover:shadow-xl transition-all duration-300 rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden relative">
        <div class="p-2">
          <div class="flex items-center justify-between mb-4">
            <div :class="stat.bg" class="p-3 rounded-2xl transition-transform group-hover:scale-110">
              <UIcon :name="stat.icon" :class="stat.color" class="w-6 h-6" />
            </div>
            <UBadge v-if="stat.trend" :color="stat.trendColor" variant="subtle" size="xs" class="rounded-full font-bold">
              {{ stat.trend }}
            </UBadge>
          </div>
          <p class="text-sm font-bold text-gray-400 dark:text-gray-500 uppercase tracking-widest">{{ stat.label }}</p>
          <div class="flex items-baseline gap-2 mt-1">
            <ClientOnly>
              <h3 class="text-3xl font-black text-gray-900 dark:text-white tracking-tight">{{ stat.value }}</h3>
              <template #fallback>
                <h3 class="text-3xl font-black text-gray-900 dark:text-white tracking-tight">--</h3>
              </template>
            </ClientOnly>
            <span class="text-xs font-bold text-gray-400">{{ stat.unit }}</span>
          </div>
        </div>
        <!-- Decorative subtle gradient on hover -->
        <div class="absolute inset-0 bg-gradient-to-br from-transparent to-primary-500/5 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none"></div>
      </UCard>
    </div>

    <!-- Active Modules / Shortcuts -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Detailed Composition -->
      <div class="lg:col-span-2 space-y-6">
        <div class="flex items-center justify-between px-2">
          <h2 class="text-2xl font-black tracking-tighter text-gray-900 dark:text-white">Composição do Plantel</h2>
          <div class="flex gap-2">
             <UBadge color="gray" variant="soft" class="rounded-full">{{ speciesDistribution.length }} Espécies Ativas</UBadge>
          </div>
        </div>
        
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-6">
          <!-- Species List -->
          <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
             <template #header>
                <div class="flex items-center gap-2">
                   <UIcon name="i-heroicons-tag" class="text-primary-500" />
                   <span class="font-bold text-xs uppercase tracking-wider text-gray-400">Distribuição por Espécie</span>
                </div>
             </template>
             <div class="space-y-4">
                <div v-for="[species, count] in speciesDistribution" :key="species" class="flex items-center justify-between group">
                   <div class="flex items-center gap-3">
                      <div class="w-8 h-8 rounded-lg bg-gray-100 dark:bg-gray-800 flex items-center justify-center group-hover:bg-primary-500/10 transition-colors">
                         <UIcon name="i-heroicons-globe-alt" class="text-gray-400 group-hover:text-primary-500" />
                      </div>
                      <span class="font-bold text-gray-700 dark:text-gray-300">{{ species }}</span>
                   </div>
                   <div class="flex items-center gap-4">
                      <div class="w-24 bg-gray-100 dark:bg-gray-800 h-1.5 rounded-full overflow-hidden hidden sm:block">
                         <div class="bg-primary-500 h-full" :style="{ width: (count / animals.length * 100) + '%' }"></div>
                      </div>
                      <span class="font-black text-gray-900 dark:text-white">{{ count }}</span>
                   </div>
                </div>
                <div v-if="speciesDistribution.length === 0" class="text-center py-4 text-gray-400 text-sm italic">
                   Sem animais registados.
                </div>
             </div>
          </UCard>

          <!-- Breed List -->
          <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
             <template #header>
                <div class="flex items-center gap-2">
                   <UIcon name="i-heroicons-sparkles" class="text-orange-500" />
                   <span class="font-bold text-xs uppercase tracking-wider text-gray-400">Top Raças</span>
                </div>
             </template>
             <div class="space-y-4">
                <div v-for="[breed, count] in breedDistribution" :key="breed" class="flex items-center justify-between">
                   <span class="font-bold text-gray-700 dark:text-gray-300 truncate pr-4 text-sm">{{ breed }}</span>
                   <UBadge color="orange" variant="soft" size="xs" class="rounded-lg font-black">{{ count }}</UBadge>
                </div>
                <div v-if="breedDistribution.length === 0" class="text-center py-4 text-gray-400 text-sm italic">
                   Aguardando dados...
                </div>
             </div>
          </UCard>
        </div>
      </div>

      <!-- Sidebar (Alerts & Actions) -->
      <div class="space-y-6">
        <!-- Drought & Weather Alert (Angola) -->
        <UCard class="rounded-3xl border-0 ring-1 ring-yellow-100 dark:ring-yellow-900 shadow-sm overflow-hidden relative bg-gradient-to-br from-yellow-50 to-orange-50 dark:from-yellow-950/30 dark:to-orange-950/30">
          <div class="absolute right-0 top-0 translate-x-1/4 -translate-y-1/4 opacity-10 pointer-events-none">
            <UIcon name="i-heroicons-sun" class="w-32 h-32 text-yellow-500" />
          </div>
          <h3 class="text-xl font-black tracking-tighter text-gray-900 dark:text-white mb-6 flex items-center gap-2">
            <UIcon name="i-heroicons-sun-solid" class="text-yellow-500 w-5 h-5" />
            Clima & Pastos (Cacimbo)
          </h3>
          <div class="space-y-3">
             <div class="flex items-start gap-3 p-3 bg-white dark:bg-gray-900 rounded-xl border border-yellow-100 dark:border-yellow-900/50 shadow-sm">
                <div class="p-2 bg-yellow-100 dark:bg-yellow-900/50 rounded-lg">
                   <UIcon name="i-heroicons-exclamation-triangle" class="text-yellow-600 w-4 h-4" />
                </div>
                <div>
                   <p class="text-sm font-bold text-gray-900 dark:text-white">Alerta de Seca Prolongada</p>
                   <p class="text-xs text-gray-500 mt-1">Previsão de 45 dias sem precipitação. Recomendada a ativação da suplementação alimentar e rotação de piquetes.</p>
                </div>
             </div>
             <UButton block size="sm" color="yellow" variant="soft" class="font-bold rounded-xl mt-2" icon="i-heroicons-map">Monitorizar Reservas Hídricas</UButton>
          </div>
        </UCard>

        <!-- Smart Alerts -->
        <UCard class="rounded-3xl border-0 ring-1 ring-red-100 dark:ring-red-900 shadow-sm overflow-hidden relative bg-gradient-to-br from-red-50 to-orange-50 dark:from-red-950/30 dark:to-orange-950/30">
          <div class="absolute right-0 top-0 translate-x-1/4 -translate-y-1/4 opacity-10 pointer-events-none">
            <UIcon name="i-heroicons-bell-alert" class="w-32 h-32 text-red-500" />
          </div>
          <h3 class="text-xl font-black tracking-tighter text-gray-900 dark:text-white mb-6 flex items-center gap-2">
            <UIcon name="i-heroicons-bell-alert-solid" class="text-red-500 w-5 h-5" />
            Alertas Inteligentes
          </h3>
          <div class="space-y-3">
             <div class="flex items-start gap-3 p-3 bg-white dark:bg-gray-900 rounded-xl border border-red-100 dark:border-red-900/50 shadow-sm">
                <div class="p-2 bg-red-100 dark:bg-red-900/50 rounded-lg">
                   <UIcon name="i-heroicons-heart" class="text-red-500 w-4 h-4" />
                </div>
                <div>
                   <p class="text-sm font-bold text-gray-900 dark:text-white">Vacinas em Atraso</p>
                   <p class="text-xs text-gray-500">12 animais precisam de reforço de Febre Aftosa.</p>
                </div>
             </div>
             
             <div v-if="upcomingBirthsCount > 0" class="flex items-start gap-3 p-3 bg-white dark:bg-gray-900 rounded-xl border border-orange-100 dark:border-orange-900/50 shadow-sm">
                <div class="p-2 bg-orange-100 dark:bg-orange-900/50 rounded-lg">
                   <UIcon name="i-heroicons-sparkles" class="text-orange-500 w-4 h-4" />
                </div>
                <div>
                   <p class="text-sm font-bold text-gray-900 dark:text-white">Partos Próximos</p>
                   <p class="text-xs text-gray-500">{{ upcomingBirthsCount }} fêmeas com parto previsto para os próximos 15 dias.</p>
                </div>
             </div>
          </div>
        </UCard>

        <!-- Quick Action Panel -->
        <UCard class="rounded-3xl border-0 bg-gray-900 text-white shadow-2xl p-2">
          <h3 class="text-xl font-black tracking-tighter mb-6 flex items-center gap-2">
            <UIcon name="i-heroicons-bolt-solid" class="text-yellow-400 w-5 h-5" />
            Ações Rápidas
          </h3>
          <div class="space-y-3">
            <UButton block size="lg" color="emerald" class="rounded-2xl font-bold py-4 shadow-lg shadow-emerald-500/20" icon="i-heroicons-paper-airplane" @click="shareToWhatsApp">Enviar Relatório (WhatsApp)</UButton>
            <UButton to="/animals" block size="lg" color="primary" class="rounded-2xl font-bold py-4 shadow-lg shadow-primary-500/20 mt-2" icon="i-heroicons-plus">Novo Animal</UButton>
            <UButton block size="lg" variant="ghost" color="white" class="rounded-2xl font-bold py-4 text-white/70 hover:text-white hover:bg-white/10" icon="i-heroicons-arrow-path" @click="syncWithServer">Forçar Sincronização</UButton>
          </div>
          <div class="mt-8 p-4 bg-white/5 rounded-2xl border border-white/10">
            <p class="text-[10px] font-black text-gray-500 uppercase tracking-widest mb-3">Estado do Sistema</p>
            <div class="flex items-center justify-between text-xs font-bold">
              <span class="flex items-center gap-2">
                <span class="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></span>
                Servidor Conetado
              </span>
              <span class="text-gray-400">v1.1.0 Pro</span>
            </div>
          </div>
        </UCard>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAnimals } from '../modules/animals/composables/useAnimals'
import { useDatabase } from '~/shared/composables/useDatabase'
import { computed, onMounted, ref } from 'vue'

const { animals, pendingSyncCount, loadLocalAnimals, syncWithServer } = useAnimals()
const db = useDatabase()
const upcomingBirthsCount = ref(0)

const stats = computed(() => [
  { 
    label: 'Total Animais', 
    value: animals.value.length, 
    unit: 'Cabeças', 
    icon: 'i-heroicons-identification', 
    bg: 'bg-primary-50 dark:bg-primary-950/30', 
    color: 'text-primary-500',
    trend: '+12%',
    trendColor: 'primary'
  },
  { 
    label: 'A Sincronizar', 
    value: pendingSyncCount.value, 
    unit: 'Fila local', 
    icon: 'i-heroicons-cloud-arrow-up', 
    bg: 'bg-orange-50 dark:bg-orange-950/30', 
    color: 'text-orange-500'
  },
  { 
    label: 'Bovinos', 
    value: animals.value.filter(a => a.species === 'Bovino').length, 
    unit: 'Cabeças', 
    icon: 'i-heroicons-globe-alt', 
    bg: 'bg-blue-50 dark:bg-blue-950/30', 
    color: 'text-blue-500'
  },
  { 
    label: 'Sanidade', 
    value: '98', 
    unit: '% vacinados', 
    icon: 'i-heroicons-heart', 
    bg: 'bg-pink-50 dark:bg-pink-950/30', 
    color: 'text-pink-500' 
  },
])

// Distribuição detalhada para a UI
const speciesDistribution = computed(() => {
  const counts: Record<string, number> = {}
  animals.value.forEach(a => {
    const s = a.species || 'Outros'
    counts[s] = (counts[s] || 0) + 1
  })
  return Object.entries(counts).sort((a, b) => b[1] - a[1])
})

const breedDistribution = computed(() => {
  const counts: Record<string, number> = {}
  animals.value.forEach(a => {
    const b = a.breed || 'Não Definida'
    counts[b] = (counts[b] || 0) + 1
  })
  return Object.entries(counts).slice(0, 5).sort((a, b) => b[1] - a[1])
})

const activeModules = [
  { name: 'Gestão de Animais', desc: 'Identificação, rastreio e genealogia completa dos animais.', icon: 'i-heroicons-identification' },
  { name: 'Controlo de Pesagens', desc: 'Monitorização de ganhos de peso e curvas de crescimento.', icon: 'i-heroicons-scale' },
  { name: 'Sanidade Animal', desc: 'Registo de vacinas, tratamentos e calendário profilático.', icon: 'i-heroicons-heart' },
  { name: 'Gestão de Pastos', desc: 'Rotação de piquetes e monitorização de massa verde.', icon: 'i-heroicons-map' },
]

const loadAlerts = async () => {
  if (!db) return
  const next15Days = new Date()
  next15Days.setDate(next15Days.getDate() + 15)
  
  const repros = await db.reproduction.toArray()
  upcomingBirthsCount.value = repros.filter(r => 
    r.status === 'Prenha' && 
    r.expected_birth_date && 
    new Date(r.expected_birth_date) <= next15Days
  ).length
}

const shareToWhatsApp = () => {
  const dateStr = new Date().toLocaleDateString('pt-AO')
  const bovinos = animals.value.filter(a => a.species === 'Bovino').length
  const caprinos = animals.value.filter(a => a.species === 'Caprino').length
  const text = `*RELATÓRIO AGROTRACK* 🚜\nData: ${dateStr}\n\n*Resumo da Fazenda:*\n🐂 Total Bovinos: ${bovinos}\n🐐 Total Caprinos: ${caprinos}\nTotal Geral: ${animals.value.length} cabeças.\n\n*Alertas:*\n⚠️ ${upcomingBirthsCount.value} partos previstos (15 dias).\n✅ Sincronização em dia.\n\nEnviado do terreno via _AgroTrack_.`
  
  const encodedText = encodeURIComponent(text)
  window.open(`https://wa.me/?text=${encodedText}`, '_blank')
}

onMounted(async () => {
  await loadLocalAnimals()
  await loadAlerts()
  // Tenta sincronizar em background ao entrar no dashboard
  await syncWithServer()
})
</script>
