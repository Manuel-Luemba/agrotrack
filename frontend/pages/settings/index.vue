<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 pb-20">
    
    <!-- Page Header -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-3xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
          <UIcon name="i-heroicons-cog-8-tooth" class="text-primary-500 w-8 h-8" />
          Configurações da Fazenda
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Gerencie o catálogo de espécies, raças e parâmetros operacionais.</p>
      </div>
      <div class="flex gap-3">
        <UButton color="white" variant="solid" icon="i-heroicons-cloud-arrow-down" class="font-bold" @click="syncCatalog">Sincronizar Catálogo</UButton>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      
      <!-- Left: Navigation / Categories -->
      <div class="lg:col-span-1 space-y-4">
        <UCard class="rounded-2xl border-0 ring-1 ring-gray-200 dark:ring-gray-800 shadow-sm overflow-hidden">
          <nav class="flex flex-col gap-1 p-2">
            <UButton 
              v-for="tab in tabs" 
              :key="tab.id"
              :variant="activeTab === tab.id ? 'solid' : 'ghost'"
              :color="activeTab === tab.id ? 'primary' : 'gray'"
              :icon="tab.icon"
              class="justify-start font-bold py-3 rounded-xl"
              @click="activeTab = tab.id"
            >
              {{ tab.label }}
            </UButton>
          </nav>
        </UCard>
        
        <div class="p-6 bg-primary-50 dark:bg-primary-950/20 rounded-[2rem] border border-primary-100 dark:border-primary-900/30">
          <h4 class="font-black text-primary-900 dark:text-primary-400 text-sm mb-2">Dica Profissional</h4>
          <p class="text-xs text-primary-700 dark:text-primary-500/80 leading-relaxed">Defina raças específicas para cada espécie para evitar erros de registo no campo. O AgroTrack sugerirá apenas as opções válidas.</p>
        </div>
      </div>

      <!-- Right: Content Area -->
      <div class="lg:col-span-2">
        
        <!-- Tab: Species Management -->
        <UCard v-if="activeTab === 'species'" class="rounded-[2.5rem] border-0 ring-1 ring-gray-200 dark:ring-gray-800 shadow-sm">
          <template #header>
            <div class="flex items-center justify-between">
              <h3 class="text-xl font-black tracking-tight text-gray-900 dark:text-white">Catálogo de Espécies</h3>
              <UButton color="primary" icon="i-heroicons-plus" size="xs" class="font-bold" @click="openAddSpecies">Adicionar</UButton>
            </div>
          </template>

          <div class="space-y-4">
             <div v-if="allSpecies.length === 0" class="text-center py-12">
                <UIcon name="i-heroicons-tag" class="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <p class="text-gray-400 font-bold">Nenhuma espécie cadastrada.</p>
             </div>
             
             <div v-for="item in allSpecies" :key="item.id" class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800/50 rounded-2xl border border-gray-100 dark:border-gray-800 group hover:border-primary-500 transition-all">
                <div class="flex items-center gap-4">
                   <div class="p-3 bg-white dark:bg-gray-900 rounded-xl shadow-sm group-hover:text-primary-500">
                      <UIcon name="i-heroicons-tag" class="w-6 h-6" />
                   </div>
                   <span class="font-black text-gray-900 dark:text-white">{{ item.name }}</span>
                </div>
                <UButton color="red" variant="ghost" icon="i-heroicons-trash" size="xs" class="opacity-0 group-hover:opacity-100" @click="deleteSpecies(item.id!)" />
             </div>
          </div>
        </UCard>

        <!-- Tab: Breed Management -->
        <UCard v-if="activeTab === 'breeds'" class="rounded-[2.5rem] border-0 ring-1 ring-gray-200 dark:ring-gray-800 shadow-sm">
          <template #header>
            <div class="flex items-center justify-between">
              <h3 class="text-xl font-black tracking-tight text-gray-900 dark:text-white">Gestão de Raças</h3>
              <UButton color="primary" icon="i-heroicons-plus" size="xs" class="font-bold" @click="openAddBreed">Nova Raça</UButton>
            </div>
          </template>

          <div class="space-y-4">
             <div v-if="allBreeds.length === 0" class="text-center py-12">
                <UIcon name="i-heroicons-sparkles" class="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <p class="text-gray-400 font-bold">Defina as raças para os seus animais.</p>
             </div>
             
             <div v-for="item in allBreeds" :key="item.id" class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800/50 rounded-2xl border border-gray-100 dark:border-gray-800 group hover:border-primary-500 transition-all">
                <div class="flex items-center gap-4">
                   <div class="p-3 bg-white dark:bg-gray-900 rounded-xl shadow-sm">
                      <UIcon name="i-heroicons-sparkles" class="w-6 h-6 text-primary-500" />
                   </div>
                   <div>
                      <span class="font-black text-gray-900 dark:text-white block">{{ item.name }}</span>
                      <span class="text-[10px] font-bold text-gray-400 uppercase tracking-widest">{{ item.species_name }}</span>
                   </div>
                </div>
                <UButton color="red" variant="ghost" icon="i-heroicons-trash" size="xs" class="opacity-0 group-hover:opacity-100" @click="deleteBreed(item.id!)" />
             </div>
          </div>
        </UCard>

        <!-- Tab: General Settings -->
        <UCard v-if="activeTab === 'general'" class="rounded-[2.5rem] border-0 ring-1 ring-gray-200 dark:ring-gray-800 shadow-sm">
          <template #header>
             <h3 class="text-xl font-black tracking-tight text-gray-900 dark:text-white">Identidade da Propriedade</h3>
          </template>

          <form class="space-y-6" @submit.prevent="saveGeneralSettings">
             <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <UFormGroup label="Nome da Fazenda" help="Como aparecerá nos relatórios oficiais.">
                   <UInput v-model="farmSettings.name" placeholder="Ex: Fazenda Horizonte" size="lg" />
                </UFormGroup>
                
                <UFormGroup label="Gestor Responsável">
                   <UInput v-model="farmSettings.manager" placeholder="Nome completo" size="lg" />
                </UFormGroup>
             </div>

             <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <UFormGroup label="Moeda Padrão">
                   <USelectMenu v-model="farmSettings.currency" :options="['AOA - Kwanza', 'BRL - Real', 'USD - Dólar', 'EUR - Euro']" size="lg" />
                </UFormGroup>
                
                <UFormGroup label="Localização Principal">
                   <UInput v-model="farmSettings.location" placeholder="Cidade / Província" size="lg" icon="i-heroicons-map-pin" />
                </UFormGroup>
             </div>

             <div class="pt-6 border-t border-gray-100 dark:border-gray-800">
                <UButton type="submit" color="primary" class="font-bold px-8 shadow-lg shadow-primary-500/20">Guardar Alterações</UButton>
             </div>
          </form>
        </UCard>

      </div>
    </div>

    <!-- Modals for adding items -->
    <UModal v-model="showAddModal" :ui="{ width: 'sm:max-w-sm' }">
      <UCard :ui="{ rounded: 'rounded-2xl' }">
        <template #header>
          <h3 class="text-lg font-black tracking-tight text-gray-900 dark:text-white">
             {{ activeTab === 'species' ? 'Nova Espécie' : 'Nova Raça' }}
          </h3>
        </template>
        
        <form @submit.prevent="saveItem" class="space-y-4">
          <UFormGroup v-if="activeTab === 'breeds'" label="Espécie Associada">
             <USelectMenu v-model="newItem.species_name" :options="allSpecies.map(s => s.name)" placeholder="Selecione a espécie..." size="lg" />
          </UFormGroup>
          
          <UFormGroup label="Nome">
             <UInput v-model="newItem.name" placeholder="Ex: Bovino ou Angus..." size="lg" autofocus />
          </UFormGroup>
          
          <div class="flex justify-end gap-3 pt-4">
            <UButton color="gray" variant="ghost" @click="showAddModal = false">Cancelar</UButton>
            <UButton type="submit" color="primary" class="font-bold px-6">Guardar</UButton>
          </div>
        </form>
      </UCard>
    </UModal>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useDatabase, type Species, type Breed } from '~/shared/composables/useDatabase'

const db = useDatabase()
const activeTab = ref('species')
const showAddModal = ref(false)
const allSpecies = ref<Species[]>([])
const allBreeds = ref<Breed[]>([])

const tabs = [
  { id: 'species', label: 'Espécies', icon: 'i-heroicons-tag' },
  { id: 'breeds', label: 'Raças', icon: 'i-heroicons-sparkles' },
  { id: 'general', label: 'Geral', icon: 'i-heroicons-adjustments-horizontal' }
]

const newItem = ref({
  name: '',
  species_name: ''
})

const farmSettings = ref({
  name: 'Fazenda Horizonte',
  manager: 'Jaime Silva',
  currency: 'AOA - Kwanza',
  location: ''
})

const loadData = async () => {
  allSpecies.value = await db.species.toArray()
  allBreeds.value = await db.breeds.toArray()
  
  const saved = localStorage.getItem('agrotrack_settings')
  if (saved) {
    farmSettings.value = JSON.parse(saved)
  }
}

const saveGeneralSettings = () => {
  localStorage.setItem('agrotrack_settings', JSON.stringify(farmSettings.value))
  useToast().add({ title: 'Configurações Gravadas', color: 'emerald' })
}

const openAddSpecies = () => {
  newItem.value = { name: '', species_name: '' }
  showAddModal.value = true
}

const openAddBreed = () => {
  newItem.value = { name: '', species_name: allSpecies.value[0]?.name || '' }
  showAddModal.value = true
}

const saveItem = async () => {
  if (!newItem.value.name) return
  
  if (activeTab.value === 'species') {
    await db.species.add({ name: newItem.value.name })
  } else {
    await db.breeds.add({ 
      name: newItem.value.name, 
      species_name: newItem.value.species_name 
    })
  }
  
  showAddModal.value = false
  await loadData()
}

const deleteSpecies = async (id: number) => {
  if (confirm('Tem a certeza? Isso não removerá os animais já registados.')) {
    await db.species.delete(id)
    await loadData()
  }
}

const deleteBreed = async (id: number) => {
  await db.breeds.delete(id)
  await loadData()
}

const syncCatalog = async () => {
  const toast = useToast()
  try {
    const apiBase = 'http://localhost:8000/api/v1/animals'
    const speciesData = await $fetch<any[]>(`${apiBase}/species`)
    const breedsData = await $fetch<any[]>(`${apiBase}/breeds`)
    
    // Atualizar base local
    await db.species.clear()
    await db.breeds.clear()
    
    for (const s of speciesData) {
       await db.species.add({ name: s.name })
    }
    
    // Mapear raças (precisamos do nome da espécie)
    for (const b of breedsData) {
       const sp = speciesData.find(s => s.id === b.species_id)
       await db.breeds.add({ 
         name: b.name, 
         species_name: sp ? sp.name : 'Outros' 
       })
    }
    
    await loadData()
    toast.add({ title: 'Catálogo Sincronizado', color: 'emerald' })
  } catch (e) {
    toast.add({ title: 'Erro ao sincronizar catálogo', color: 'red' })
  }
}

onMounted(() => {
  loadData()
})
</script>
