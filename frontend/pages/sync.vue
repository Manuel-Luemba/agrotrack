<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    
    <!-- SaaS Header -->
    <div class="flex flex-wrap items-center justify-between gap-3 mb-2">
      <div class="flex items-center gap-2">
        <UBadge :color="isAuthenticated ? 'primary' : 'orange'" variant="soft" size="xs" class="rounded-full font-black uppercase tracking-widest px-3">
          {{ isAuthenticated ? 'SaaS Cloud Conectado' : 'Modo Offline Local' }}
        </UBadge>
        <span class="text-[10px] font-bold text-gray-400 uppercase">
          {{ tenant ? `Fazenda: ${tenant.name} (${tenant.slug})` : 'Sem conta vinculada' }}
        </span>
      </div>
      <UButton v-if="!isAuthenticated" to="/login" color="primary" size="xs" icon="i-heroicons-arrow-right-end-on-rectangle" class="font-bold rounded-xl">
        Iniciar Sessão / Registar Fazenda
      </UButton>
    </div>

    <!-- Main Header -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
      <div>
        <h1 class="text-4xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
          <UIcon name="i-heroicons-cloud-arrow-up" class="text-primary-500 w-10 h-10" />
          Central de Sincronização
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Auditoria e resolução de conflitos de dados Offline-First.</p>
      </div>
      <div class="flex gap-3">
         <UButton color="gray" variant="solid" icon="i-heroicons-device-phone-mobile" class="font-bold shadow-lg" @click="syncViaSMS" v-if="pendingSyncCount > 0">
             Sincronização via SMS
         </UButton>
         <UButton color="primary" icon="i-heroicons-arrow-path" class="font-bold shadow-lg shadow-primary-500/20" :loading="isSyncing" @click="runGlobalSync">
             Forçar Sincronização Global
         </UButton>
      </div>
    </div>

    <!-- Quick Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-orange-500 bg-orange-50/50 dark:bg-orange-900/10">
          <p class="text-[10px] font-black text-orange-600 dark:text-orange-400 uppercase tracking-widest mb-1">Fila Local (Aguardando Sync)</p>
          <h3 class="text-3xl font-black text-orange-600 dark:text-orange-400">{{ pendingSyncCount }} <span class="text-sm font-bold">registos</span></h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-red-500 bg-red-50/50 dark:bg-red-900/10">
          <p class="text-[10px] font-black text-red-600 dark:text-red-400 uppercase tracking-widest mb-1">Conflitos / Erros</p>
          <h3 class="text-3xl font-black text-red-600 dark:text-red-400">{{ errorCount }} <span class="text-sm font-bold">detetados</span></h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-emerald-500">
          <p class="text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-widest mb-1">Última Sincronização</p>
          <h3 class="text-lg font-black text-emerald-600 dark:text-emerald-400 mt-2">{{ formattedLastSync }}</h3>
          <p class="text-xs text-gray-500">Status: {{ isAuthenticated ? 'Autenticado na Cloud' : 'Apenas Local (Faça Login)' }}</p>
       </UCard>
    </div>

    <!-- Queue Table -->
    <UCard class="rounded-[2.5rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
        <template #header>
            <h3 class="text-lg font-black tracking-tight">Auditoria da Fila de Transações (IndexedDB)</h3>
        </template>
        
        <UTable :rows="pendingRecords" :columns="columns" :ui="{ td: { padding: 'py-4 px-6' }, th: { padding: 'py-3 px-6' } }">
            <template #entity-data="{ row }">
                <div class="flex items-center gap-2">
                    <UIcon name="i-heroicons-document-text" class="text-gray-400" />
                    <span class="font-bold">{{ row.type }}</span>
                </div>
            </template>
            <template #details-data="{ row }">
                <span class="text-sm text-gray-600 dark:text-gray-400 font-mono">{{ row.details }}</span>
            </template>
            <template #status-data="{ row }">
                <UBadge :color="row.hasError ? 'red' : 'orange'" variant="subtle" size="xs" class="rounded-full font-black">
                    {{ row.hasError ? 'Erro de Sync' : 'Pendente' }}
                </UBadge>
            </template>
            <template #actions-data="{ row }">
                <UButton v-if="row.hasError" color="red" variant="ghost" icon="i-heroicons-arrow-path" size="xs" @click="retryItem(row)">Tentar Novamente</UButton>
            </template>
        </UTable>

        <div v-if="pendingRecords.length === 0" class="text-center py-12">
          <UIcon name="i-heroicons-check-badge" class="w-16 h-16 text-emerald-500 mx-auto mb-4" />
          <h3 class="text-xl font-black text-gray-900 dark:text-white">Tudo Sincronizado!</h3>
          <p class="text-sm text-gray-500 mt-2">A tua base de dados local está em perfeita sintonia com a cloud.</p>
        </div>
    </UCard>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useDatabase } from '~/shared/composables/useDatabase'
import { useAuth } from '~/composables/useAuth'
import { useCloudSync } from '~/composables/useCloudSync'

const db = useDatabase()
const { tenant, isAuthenticated, initAuth } = useAuth()
const { isSyncing, lastSyncAt, syncAll } = useCloudSync()

const pendingRecords = ref<Array<{ id: string; type: string; details: string; hasError: boolean }>>([])

const columns = [
    { key: 'entity', label: 'Módulo / Entidade' },
    { key: 'details', label: 'Detalhes' },
    { key: 'status', label: 'Estado' },
    { key: 'actions', label: '' }
]

const loadPendingQueue = async () => {
    if (!db) return
    const items: Array<{ id: string; type: string; details: string; hasError: boolean }> = []

    const animals = await db.animals.filter(a => !a.synced_at).toArray()
    for (const a of animals) {
        items.push({
            id: a.client_uuid,
            type: 'Animal',
            details: `Brinco: ${a.tag_number} | Espécie: ${a.species || 'N/A'}`,
            hasError: Boolean(a._has_error)
        })
    }

    const weights = await db.weights.filter(w => !w.synced_at).toArray()
    for (const w of weights) {
        items.push({
            id: `w-${w.id}`,
            type: 'Pesagem',
            details: `${w.weight} kg em ${w.date}${w.ecc ? ` | ECC ${w.ecc}` : ''}`,
            hasError: false
        })
    }

    const health = await db.health_records.filter(h => !h.synced_at).toArray()
    for (const h of health) {
        items.push({
            id: `h-${h.id}`,
            type: 'Sanidade',
            details: `${h.type}: ${h.name} (${h.date})`,
            hasError: false
        })
    }

    const repro = await db.reproduction.filter(r => !r.synced_at).toArray()
    for (const r of repro) {
        items.push({
            id: `r-${r.id}`,
            type: 'Reprodução',
            details: `${r.type} — ${r.status} (${r.date})`,
            hasError: false
        })
    }

    const txs = await db.transactions.filter(t => !t.synced_at).toArray()
    for (const t of txs) {
        items.push({
            id: `tx-${t.id}`,
            type: 'Finanças',
            details: `${t.type}: ${t.amount} AOA (${t.category})`,
            hasError: false
        })
    }

    pendingRecords.value = items
}

const pendingSyncCount = computed(() => pendingRecords.value.length)
const errorCount = computed(() => pendingRecords.value.filter(r => r.hasError).length)

const formattedLastSync = computed(() => {
    if (!lastSyncAt.value) return 'Ainda não sincronizado'
    return new Date(lastSyncAt.value).toLocaleString('pt-AO')
})

const runGlobalSync = async () => {
    await syncAll()
    await loadPendingQueue()
}

const retryItem = async () => {
    await runGlobalSync()
}

const syncViaSMS = () => {
    if (pendingRecords.value.length === 0) {
        useToast().add({ title: 'Tudo sincronizado', description: 'Não há dados pendentes para enviar por SMS.', color: 'emerald' })
        return
    }
    
    // Comprimir dados para caber numa SMS (Mínimo de bytes)
    const compressedData = pendingRecords.value.map(r => {
        const tag = r.details.split(' | ')[0].replace('Brinco: ', '')
        return `${r.id.split('-')[0]}:${tag}`
    }).join(';')
    
    const smsBody = `AT-SYNC:${compressedData}`
    
    window.open(`sms:+244900000000?body=${encodeURIComponent(smsBody)}`, '_self')
}

onMounted(async () => {
    initAuth()
    await loadPendingQueue()
})
</script>
