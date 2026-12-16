<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    <div class="flex items-center gap-2 mb-2">
       <UBadge color="primary" variant="soft" size="xs" class="rounded-full font-black uppercase tracking-widest px-3">
          Módulo de Venda
       </UBadge>
    </div>

    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
      <div>
        <h1 class="text-4xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
          <UIcon name="i-heroicons-truck" class="text-primary-500 w-10 h-10" />
          Lotes de Venda
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Previsão de faturação e agrupamento de animais para abate.</p>
      </div>
      <div class="flex gap-3">
         <UButton color="primary" icon="i-heroicons-plus" class="font-bold shadow-lg shadow-primary-500/20" @click="showCreateModal = true">Criar Lote</UButton>
      </div>
    </div>

    <!-- Lista de Lotes -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
       <UCard v-for="lot in lots" :key="lot.id" class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm relative overflow-hidden group">
          <div class="absolute right-0 top-0 translate-x-1/4 -translate-y-1/4 opacity-5 pointer-events-none transition-transform group-hover:scale-110">
             <UIcon name="i-heroicons-banknotes" class="w-48 h-48 text-green-500" />
          </div>
          
          <div class="flex justify-between items-start mb-6 relative z-10">
             <div>
                <h3 class="text-2xl font-black tracking-tight text-gray-900 dark:text-white">{{ lot.name }}</h3>
                <p class="text-sm text-gray-500 font-bold mt-1">{{ formatDate(lot.date) }} <span class="mx-2">•</span> {{ lot.buyer || 'Comprador Indefinido' }}</p>
             </div>
             <UBadge :color="lot.status === 'Vendido' ? 'green' : lot.status === 'Planeado' ? 'orange' : 'gray'" class="rounded-full font-bold px-3">
                {{ lot.status }}
             </UBadge>
          </div>

          <div class="grid grid-cols-2 gap-4 mb-6 relative z-10">
             <div class="p-3 bg-gray-50 dark:bg-gray-800/50 rounded-2xl border border-gray-100 dark:border-gray-700">
                <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Animais no Lote</p>
                <p class="text-xl font-black text-gray-900 dark:text-white">{{ lot.animal_uuids.length }} <span class="text-sm">cabeças</span></p>
             </div>
             <div class="p-3 bg-green-50 dark:bg-green-950/30 rounded-2xl border border-green-100 dark:border-green-900/30">
                <p class="text-[10px] font-black text-green-600 dark:text-green-400 uppercase tracking-widest mb-1">Valor Estimado</p>
                <p class="text-xl font-black text-green-700 dark:text-green-400">{{ formatCurrency(calculateLotValue(lot)) }}</p>
             </div>
          </div>
          
          <div class="flex items-center justify-between mt-4 relative z-10">
             <span class="text-xs font-bold text-gray-400">Peso Total Aprox: {{ calculateLotWeight(lot) }} Kg</span>
             <div class="flex gap-2">
                <UButton v-if="lot.status === 'Planeado'" color="green" variant="soft" size="xs" icon="i-heroicons-check" class="font-bold" @click="markAsSold(lot)">Vender</UButton>
                <UButton color="red" variant="ghost" size="xs" icon="i-heroicons-trash" @click="deleteLot(lot.id!)" />
             </div>
          </div>
       </UCard>
       
       <div v-if="lots.length === 0" class="col-span-full py-12 text-center">
          <UIcon name="i-heroicons-truck" class="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 class="text-xl font-black text-gray-900 dark:text-gray-100">Nenhum Lote Encontrado</h3>
          <p class="text-gray-500 mt-2">Cria lotes de venda para calcular previsões de receitas.</p>
       </div>
    </div>

    <!-- Create Modal -->
    <UModal v-model="showCreateModal" :ui="{ width: 'sm:max-w-md' }">
       <UCard :ui="{ rounded: 'rounded-3xl' }">
          <template #header>
             <h3 class="text-xl font-black tracking-tight">Criar Lote de Venda</h3>
          </template>
          <form @submit.prevent="saveLot" class="space-y-4">
             <UFormGroup label="Nome / Referência" required>
                <UInput v-model="formData.name" placeholder="Ex: Lote Outubro 2026 - Matadouro X" size="lg" />
             </UFormGroup>
             <div class="grid grid-cols-2 gap-4">
                 <UFormGroup label="Preço Kg (AOA)" required>
                    <UInput v-model="formData.price_per_kg" type="number" size="lg" />
                 </UFormGroup>
                 <UFormGroup label="Data Prevista" required>
                    <UInput v-model="formData.date" type="date" size="lg" />
                 </UFormGroup>
             </div>
             <UFormGroup label="Selecionar Animais">
                <USelectMenu 
                  v-model="formData.animal_uuids" 
                  :options="availableAnimals" 
                  option-attribute="tag_number"
                  value-attribute="client_uuid"
                  multiple 
                  searchable 
                  placeholder="Pesquisar por brinco..."
                  size="lg"
                />
                <p class="text-xs text-gray-500 mt-2 font-bold">{{ formData.animal_uuids.length }} animais selecionados</p>
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4 border-t border-gray-100 dark:border-gray-800 mt-6">
                <UButton color="gray" variant="ghost" @click="showCreateModal = false">Cancelar</UButton>
                <UButton type="submit" color="primary" class="font-bold px-6">Guardar Lote</UButton>
             </div>
          </form>
       </UCard>
    </UModal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useMarketLots } from '../modules/animals/composables/useMarketLots'
import { useAnimals } from '../modules/animals/composables/useAnimals'
import type { MarketLot } from '~/shared/composables/useDatabase'

const { lots, loadLots, addLot, updateLot, deleteLot } = useMarketLots()
const { animals, loadLocalAnimals } = useAnimals()

const showCreateModal = ref(false)
const formData = ref({
    name: '',
    date: new Date().toISOString().split('T')[0],
    price_per_kg: 3500,
    animal_uuids: [] as string[]
})

// Mapeamento pesado para calcular rapidamente os pesos atuais (Numa app real seria um mapa reativo otimizado)
// Mock function for demo: assume 450kg for adult animals or use weight table
const calculateLotWeight = (lot: MarketLot) => {
    // Para simplificar a demonstração, estimamos 450Kg por cabeça selecionada se não houver dados de pesagem completos
    return lot.animal_uuids.length * 450
}

const calculateLotValue = (lot: MarketLot) => {
    const totalWeight = calculateLotWeight(lot)
    return totalWeight * lot.price_per_kg
}

const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('pt-AO', { style: 'currency', currency: 'AOA' }).format(value)
}

const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('pt-AO', { day: 'numeric', month: 'long', year: 'numeric' })
}

const availableAnimals = computed(() => {
    return animals.value.filter(a => a.status === 'Ativo')
})

const saveLot = async () => {
    if (!formData.value.name || formData.value.animal_uuids.length === 0) return
    
    await addLot({
        name: formData.value.name,
        date: formData.value.date,
        price_per_kg: Number(formData.value.price_per_kg),
        animal_uuids: [...formData.value.animal_uuids],
        status: 'Planeado'
    })
    
    showCreateModal.value = false
    formData.value.name = ''
    formData.value.animal_uuids = []
}

const markAsSold = async (lot: MarketLot) => {
    if(confirm(`Confirmas a venda do ${lot.name} por ${formatCurrency(calculateLotValue(lot))}?`)) {
       await updateLot(lot.id!, { status: 'Vendido' })
       // Poderia integrar com a tabela de Finanças aqui
    }
}

onMounted(async () => {
    await loadLocalAnimals()
    await loadLots()
})
</script>
