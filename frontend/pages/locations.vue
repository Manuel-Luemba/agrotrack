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
          <UIcon name="i-heroicons-map" class="text-emerald-500 w-10 h-10" />
          Gestão de Pastos
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Controlo de lotação, piquetes e rotação de pastagens.</p>
      </div>
      <div class="flex gap-3">
         <UButton color="emerald" icon="i-heroicons-plus" class="font-bold shadow-lg shadow-emerald-500/20" @click="showCreateModal = true">Novo Piquete</UButton>
      </div>
    </div>

    <!-- Quick Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-emerald-500">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Locais Ativos</p>
          <h3 class="text-3xl font-black text-emerald-600 dark:text-emerald-400">{{ activeLocationsCount }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Capacidade Total</p>
          <h3 class="text-3xl font-black text-gray-900 dark:text-white">{{ totalCapacity }} <span class="text-sm">cabeças</span></h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-orange-500">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Em Descanso / Manutenção</p>
          <h3 class="text-3xl font-black text-orange-500">{{ restingLocationsCount }}</h3>
       </UCard>
    </div>

    <!-- Locations List -->
    <UCard class="rounded-[2.5rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
        <template #header>
            <div class="flex items-center justify-between">
                <h3 class="text-lg font-black tracking-tight">Mapa de Piquetes</h3>
            </div>
        </template>
        
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 p-4">
            <div 
                v-for="loc in locations" 
                :key="loc.id" 
                class="p-5 rounded-2xl border bg-white dark:bg-gray-900 shadow-sm flex flex-col relative group transition-colors"
                :class="[
                    loc.status === 'Ativo' ? 'border-emerald-100 dark:border-emerald-900' : 'border-gray-200 dark:border-gray-800',
                    dragTarget === loc.name ? 'ring-2 ring-primary-500 bg-primary-50/50 dark:bg-primary-900/20' : ''
                ]"
                @dragover.prevent="dragTarget = loc.name"
                @dragleave.prevent="dragTarget = null"
                @drop="onDrop($event, loc.name)"
            >
                <!-- Header -->
                <div class="flex justify-between items-start mb-4">
                    <div>
                        <h4 class="font-black text-lg text-gray-900 dark:text-white">{{ loc.name }}</h4>
                        <p class="text-xs font-bold text-gray-400">{{ loc.type }}</p>
                    </div>
                    <UBadge :color="statusColor(loc.status)" variant="soft" size="xs" class="rounded-full">{{ loc.status }}</UBadge>
                </div>
                
                <!-- Capacity Bar -->
                <div class="mb-4">
                    <div class="flex justify-between items-end mb-1">
                        <span class="text-[10px] font-black text-gray-400 uppercase">Lotação Estimada</span>
                        <span class="text-xs font-bold text-gray-900 dark:text-white">{{ getAnimalsInLocation(loc.name).length }} / {{ loc.capacity || '∞' }}</span>
                    </div>
                    <div class="h-2 w-full bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
                        <div class="h-full rounded-full transition-all" 
                             :class="capacityPercentage(loc) > 90 ? 'bg-red-500' : capacityPercentage(loc) > 60 ? 'bg-yellow-500' : 'bg-emerald-500'" 
                             :style="{ width: Math.min(capacityPercentage(loc), 100) + '%' }">
                        </div>
                    </div>
                </div>

                <!-- Animal Cards (Draggable) -->
                <div class="flex-1 space-y-2 min-h-[100px] overflow-y-auto custom-scrollbar p-1">
                    <div 
                        v-for="animal in getAnimalsInLocation(loc.name)" 
                        :key="animal.client_uuid"
                        draggable="true"
                        @dragstart="onDragStart($event, animal)"
                        @dragend="onDragEnd"
                        class="p-2.5 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 cursor-grab active:cursor-grabbing hover:shadow-md transition-all flex items-center justify-between"
                        :class="draggingAnimal?.client_uuid === animal.client_uuid ? 'opacity-50 ring-2 ring-primary-500' : ''"
                    >
                        <div class="flex items-center gap-2">
                            <UAvatar :icon="animal.gender === 'M' ? 'i-heroicons-bolt' : 'i-heroicons-sparkles'" size="xs" :color="animal.gender === 'M' ? 'blue' : 'pink'" class="rounded-lg" />
                            <div class="flex flex-col">
                                <span class="text-xs font-bold text-gray-900 dark:text-white">{{ animal.tag_number }}</span>
                                <span class="text-[9px] text-gray-500 font-medium">{{ animal.species }}</span>
                            </div>
                        </div>
                        <UIcon name="i-heroicons-bars-2" class="text-gray-400 w-4 h-4" />
                    </div>
                    
                    <!-- Empty State for Location -->
                    <div v-if="getAnimalsInLocation(loc.name).length === 0" class="h-full flex items-center justify-center border-2 border-dashed border-gray-200 dark:border-gray-800 rounded-xl p-4">
                        <span class="text-[10px] text-gray-400 font-bold uppercase tracking-widest text-center">Arraste animais para aqui</span>
                    </div>
                </div>

                <!-- Footer Actions -->
                <div class="flex items-center justify-between mt-4 pt-4 border-t border-gray-100 dark:border-gray-800 opacity-0 group-hover:opacity-100 transition-opacity">
                    <UButton color="gray" variant="ghost" icon="i-heroicons-pencil-square" size="xs" @click="editLocation(loc)">Editar</UButton>
                    <UButton color="red" variant="ghost" icon="i-heroicons-trash" size="xs" @click="confirmDelete(loc.id!)" />
                </div>
            </div>

            <div v-if="locations.length === 0" class="col-span-full py-12 text-center text-gray-400 italic">
                Nenhum piquete registado. Crie o primeiro para gerir a rotação de pastagens.
            </div>
        </div>
    </UCard>

    <!-- Create/Edit Modal -->
    <UModal v-model="showCreateModal" :ui="{ width: 'sm:max-w-md' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight">{{ isEditing ? 'Editar Local' : 'Novo Local' }}</h3>
          </template>
          <form @submit.prevent="saveLocation" class="space-y-4">
             <UFormGroup label="Nome do Local (Piquete/Curral)" required>
                <UInput v-model="formData.name" placeholder="Ex: Piquete Maternidade" size="lg" />
             </UFormGroup>
             <div class="grid grid-cols-2 gap-4">
                <UFormGroup label="Tipo">
                    <USelectMenu v-model="formData.type" :options="['Piquete', 'Curral', 'Maternidade', 'Quarentena']" size="lg" />
                </UFormGroup>
                <UFormGroup label="Estado">
                    <USelectMenu v-model="formData.status" :options="['Ativo', 'Em Descanso', 'Manutenção']" size="lg" />
                </UFormGroup>
             </div>
             <UFormGroup label="Capacidade Máxima (Cabeças)">
                <UInput v-model="formData.capacity" type="number" placeholder="Deixe em branco se ilimitado" size="lg" />
             </UFormGroup>
             <UFormGroup label="Observações">
                <div class="relative">
                   <UTextarea v-model="formData.notes" placeholder="Ex: Pasto Brachiaria, bebedouro novo." class="w-full" />
                   <div class="absolute right-2 bottom-2">
                      <UButton 
                        v-if="isSupported"
                        :color="isListening ? 'red' : 'primary'" 
                        :variant="isListening ? 'solid' : 'soft'" 
                        :icon="isListening ? 'i-heroicons-stop' : 'i-heroicons-microphone'" 
                        size="xs" 
                        class="rounded-full shadow-sm transition-all"
                        :class="isListening ? 'animate-pulse' : ''"
                        @click="startDictation((text) => formData.notes += (formData.notes ? ' ' : '') + text)" 
                      />
                   </div>
                </div>
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4 border-t border-gray-100 dark:border-gray-800 mt-6">
                <UButton color="gray" variant="ghost" @click="showCreateModal = false">Cancelar</UButton>
                <UButton type="submit" color="emerald" class="font-bold px-6">{{ isEditing ? 'Atualizar' : 'Criar' }}</UButton>
             </div>
          </form>
       </UCard>
    </UModal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useLocations } from '../modules/animals/composables/useLocations'
import { useAnimals } from '../modules/animals/composables/useAnimals'
import type { Location } from '~/shared/composables/useDatabase'

const { locations, loadLocations, addLocation, updateLocation, deleteLocation } = useLocations()
const { animals, loadLocalAnimals, updateAnimal } = useAnimals()
const { isListening, isSupported, startDictation } = useVoiceDictation()

const showCreateModal = ref(false)
const isEditing = ref<number | null>(null)

// Drag and Drop State
const draggingAnimal = ref<any | null>(null)
const dragTarget = ref<string | null>(null)

const formData = ref({
    name: '',
    type: 'Piquete' as any,
    status: 'Ativo' as any,
    capacity: null as number | null,
    notes: ''
})

const activeLocationsCount = computed(() => locations.value.filter(l => l.status === 'Ativo').length)
const restingLocationsCount = computed(() => locations.value.filter(l => l.status !== 'Ativo').length)
const totalCapacity = computed(() => locations.value.reduce((acc, l) => acc + (l.capacity || 0), 0))

const statusColor = (status: string) => {
    switch (status) {
        case 'Ativo': return 'emerald'
        case 'Em Descanso': return 'blue'
        case 'Manutenção': return 'orange'
        default: return 'gray'
    }
}

// Get animals in a specific location
const getAnimalsInLocation = (locationName: string) => {
    return animals.value.filter(a => a.location === locationName)
}

const capacityPercentage = (loc: Location) => {
    if (!loc.capacity) return 0
    const current = getAnimalsInLocation(loc.name).length
    return (current / loc.capacity) * 100
}

// Drag & Drop Methods
const onDragStart = (event: DragEvent, animal: any) => {
    draggingAnimal.value = animal
    if (event.dataTransfer) {
        event.dataTransfer.effectAllowed = 'move'
        event.dataTransfer.dropEffect = 'move'
        // Need to set data to allow drag on Firefox
        event.dataTransfer.setData('text/plain', animal.client_uuid)
    }
}

const onDragEnd = () => {
    draggingAnimal.value = null
    dragTarget.value = null
}

const onDrop = async (event: DragEvent, locationName: string) => {
    dragTarget.value = null
    if (!draggingAnimal.value) return
    
    // Check if it's already in this location
    if (draggingAnimal.value.location === locationName) {
        draggingAnimal.value = null
        return
    }

    try {
        const uuid = draggingAnimal.value.client_uuid
        
        // Optimistic UI Update
        const animalIndex = animals.value.findIndex(a => a.client_uuid === uuid)
        if (animalIndex !== -1) {
            animals.value[animalIndex].location = locationName
        }

        // Haptic Feedback
        if (navigator.vibrate) navigator.vibrate(50)

        // DB Update
        await updateAnimal(uuid, { location: locationName })
        
        useToast().add({ title: 'Animal Movido', description: `Para ${locationName}`, color: 'emerald' })
    } catch (e) {
        console.error('Error moving animal:', e)
        useToast().add({ title: 'Erro', description: 'Não foi possível mover o animal.', color: 'red' })
    } finally {
        draggingAnimal.value = null
    }
}

const saveLocation = async () => {
    if (!formData.value.name) return
    
    if (isEditing.value) {
        await updateLocation(isEditing.value, { ...formData.value })
    } else {
        await addLocation({ ...formData.value })
    }
    
    showCreateModal.value = false
    resetForm()
}

const editLocation = (loc: Location) => {
    isEditing.value = loc.id || null
    formData.value = {
        name: loc.name,
        type: loc.type,
        status: loc.status,
        capacity: loc.capacity || null,
        notes: loc.notes || ''
    }
    showCreateModal.value = true
}

const confirmDelete = async (id: number) => {
    if (confirm('Tem a certeza que deseja remover este piquete?')) {
        await deleteLocation(id)
    }
}

const resetForm = () => {
    isEditing.value = null
    formData.value = { name: '', type: 'Piquete', status: 'Ativo', capacity: null, notes: '' }
}

onMounted(async () => {
    await loadLocations()
    await loadLocalAnimals()
})
</script>
