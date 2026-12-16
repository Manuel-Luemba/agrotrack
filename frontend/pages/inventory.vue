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
          <UIcon name="i-heroicons-archive-box" class="text-blue-500 w-10 h-10" />
          Inventário e Farmácia
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Controlo de stock de vacinas, medicamentos e nutrição.</p>
      </div>
      <div class="flex gap-3">
         <UButton color="blue" icon="i-heroicons-plus" class="font-bold shadow-lg shadow-blue-500/20" @click="showCreateModal = true">Novo Item</UButton>
      </div>
    </div>

    <!-- Inventory Table Card -->
    <UCard class="rounded-[2.5rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
       <template #header>
          <div class="flex items-center justify-between">
             <h3 class="text-lg font-black tracking-tight flex items-center gap-2">
                <UIcon name="i-heroicons-list-bullet" class="text-gray-400" />
                Estoque Atual
             </h3>
             <UInput v-model="searchQuery" icon="i-heroicons-magnifying-glass" placeholder="Procurar item..." size="sm" class="w-64" />
          </div>
       </template>

       <UTable :rows="filteredInventory" :columns="columns" :ui="{ td: { padding: 'py-4 px-6' }, th: { padding: 'py-3 px-6' } }">
          <template #name-data="{ row }">
             <div class="flex items-center gap-3">
                <div class="w-8 h-8 rounded-lg flex items-center justify-center" :class="categoryColor(row.category).bg">
                   <UIcon :name="categoryColor(row.category).icon" :class="categoryColor(row.category).text" class="w-4 h-4" />
                </div>
                <span class="font-bold text-gray-900 dark:text-white">{{ row.name }}</span>
             </div>
          </template>

          <template #quantity-data="{ row }">
             <div class="flex items-center gap-2">
                <span class="font-black text-lg" :class="row.quantity <= (row.min_quantity || 0) ? 'text-red-500' : 'text-gray-900 dark:text-white'">
                   {{ row.quantity }}
                </span>
                <span class="text-xs font-bold text-gray-400 uppercase tracking-widest">{{ row.unit }}</span>
                <UIcon v-if="row.quantity <= (row.min_quantity || 0)" name="i-heroicons-exclamation-triangle" class="text-red-500 w-4 h-4" />
             </div>
          </template>

          <template #expiration_date-data="{ row }">
             <span v-if="row.expiration_date" class="text-sm font-medium" :class="isExpired(row.expiration_date) ? 'text-red-500 font-bold' : 'text-gray-500'">
                {{ formatDate(row.expiration_date) }}
             </span>
             <span v-else class="text-xs text-gray-400 italic">N/A</span>
          </template>

          <template #actions-data="{ row }">
             <div class="flex items-center justify-end gap-2">
                <UButton color="gray" variant="ghost" icon="i-heroicons-pencil-square" size="xs" @click="editItem(row)" />
                <UButton color="red" variant="ghost" icon="i-heroicons-trash" size="xs" @click="confirmDelete(row.id!)" />
             </div>
          </template>
       </UTable>
       
       <div v-if="filteredInventory.length === 0" class="text-center py-12">
          <UIcon name="i-heroicons-archive-box-x-mark" class="w-12 h-12 text-gray-300 dark:text-gray-700 mx-auto mb-3" />
          <p class="text-sm text-gray-400 font-medium italic">Nenhum item encontrado no inventário.</p>
       </div>
    </UCard>

    <!-- Create/Edit Modal -->
    <UModal v-model="showCreateModal" :ui="{ width: 'sm:max-w-md' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight">{{ isEditing ? 'Editar Item' : 'Novo Item' }}</h3>
          </template>
          <form @submit.prevent="saveItem" class="space-y-4">
             <UFormGroup label="Nome do Item" required>
                <UInput v-model="formData.name" placeholder="Ex: Vacina Aftosa" size="lg" />
             </UFormGroup>
             <div class="grid grid-cols-2 gap-4">
                <UFormGroup label="Categoria">
                    <USelectMenu v-model="formData.category" :options="['Vacina', 'Medicamento', 'Ração', 'Sêmen', 'Outros']" size="lg" />
                </UFormGroup>
                <UFormGroup label="Unidade">
                    <USelectMenu v-model="formData.unit" :options="['Doses', 'Kg', 'Sacos', 'Unidades']" size="lg" />
                </UFormGroup>
             </div>
             <div class="grid grid-cols-2 gap-4">
                <UFormGroup label="Quantidade Atual" required>
                    <UInput v-model="formData.quantity" type="number" step="0.01" size="lg" />
                </UFormGroup>
                <UFormGroup label="Estoque Mínimo (Alerta)">
                    <UInput v-model="formData.min_quantity" type="number" step="0.01" size="lg" />
                </UFormGroup>
             </div>
             <UFormGroup label="Data de Validade">
                <UInput v-model="formData.expiration_date" type="date" size="lg" />
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4 border-t border-gray-100 dark:border-gray-800 mt-6">
                <UButton color="gray" variant="ghost" @click="showCreateModal = false">Cancelar</UButton>
                <UButton type="submit" color="blue" class="font-bold px-6">{{ isEditing ? 'Atualizar' : 'Guardar' }}</UButton>
             </div>
          </form>
       </UCard>
    </UModal>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useInventory } from '../modules/animals/composables/useInventory'
import type { InventoryItem } from '~/shared/composables/useDatabase'

const { inventory, loadInventory, addInventoryItem, updateInventoryItem, deleteInventoryItem } = useInventory()

const showCreateModal = ref(false)
const isEditing = ref<number | null>(null)
const searchQuery = ref('')

const formData = ref({
    name: '',
    category: 'Vacina' as any,
    unit: 'Doses' as any,
    quantity: 0,
    min_quantity: null as number | null,
    expiration_date: ''
})

const columns = [
    { key: 'name', label: 'Item' },
    { key: 'category', label: 'Categoria' },
    { key: 'quantity', label: 'Quantidade' },
    { key: 'expiration_date', label: 'Validade' },
    { key: 'actions' }
]

const filteredInventory = computed(() => {
    if (!searchQuery.value) return inventory.value
    return inventory.value.filter(i => i.name.toLowerCase().includes(searchQuery.value.toLowerCase()))
})

const categoryColor = (category: string) => {
    switch (category) {
        case 'Vacina': return { bg: 'bg-pink-100 dark:bg-pink-900/30', text: 'text-pink-500', icon: 'i-heroicons-heart' }
        case 'Medicamento': return { bg: 'bg-indigo-100 dark:bg-indigo-900/30', text: 'text-indigo-500', icon: 'i-heroicons-beaker' }
        case 'Ração': return { bg: 'bg-orange-100 dark:bg-orange-900/30', text: 'text-orange-500', icon: 'i-heroicons-circle-stack' }
        case 'Sêmen': return { bg: 'bg-cyan-100 dark:bg-cyan-900/30', text: 'text-cyan-500', icon: 'i-heroicons-sparkles' }
        default: return { bg: 'bg-gray-100 dark:bg-gray-800', text: 'text-gray-500', icon: 'i-heroicons-cube' }
    }
}

const isExpired = (dateString: string) => {
    return new Date(dateString) < new Date()
}

const formatDate = (date?: string) => {
  if (!date) return 'N/A'
  return new Date(date).toLocaleDateString('pt-PT')
}

const saveItem = async () => {
    if (!formData.value.name) return
    
    const itemData = {
        ...formData.value,
        min_quantity: formData.value.min_quantity || undefined,
        expiration_date: formData.value.expiration_date || undefined
    }

    if (isEditing.value) {
        await updateInventoryItem(isEditing.value, itemData)
    } else {
        await addInventoryItem(itemData)
    }
    
    showCreateModal.value = false
    resetForm()
}

const editItem = (item: InventoryItem) => {
    isEditing.value = item.id || null
    formData.value = {
        name: item.name,
        category: item.category,
        unit: item.unit,
        quantity: item.quantity,
        min_quantity: item.min_quantity || null,
        expiration_date: item.expiration_date || ''
    }
    showCreateModal.value = true
}

const confirmDelete = async (id: number) => {
    if (confirm('Tem a certeza que deseja remover este item do inventário?')) {
        await deleteInventoryItem(id)
    }
}

const resetForm = () => {
    isEditing.value = null
    formData.value = { name: '', category: 'Vacina', unit: 'Doses', quantity: 0, min_quantity: null, expiration_date: '' }
}

onMounted(() => {
    loadInventory()
})
</script>
