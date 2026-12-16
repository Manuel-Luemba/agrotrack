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
          <UIcon name="i-heroicons-banknotes" class="text-green-500 w-10 h-10" />
          Finanças e Fundo de Maneio
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Visão geral do Ponto de Equilíbrio, Caixa e Adiantamento a Vaqueiros.</p>
      </div>
      <div class="flex gap-3">
         <UButton color="green" icon="i-heroicons-plus" class="font-bold shadow-lg shadow-green-500/20" @click="openCreateModal('Receita')">Nova Receita</UButton>
         <UButton color="red" icon="i-heroicons-minus" class="font-bold shadow-lg shadow-red-500/20" @click="openCreateModal('Despesa')">Nova Despesa</UButton>
      </div>
    </div>

    <!-- Quick Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-green-500">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Receitas Totais</p>
          <h3 class="text-3xl font-black text-green-600 dark:text-green-400">{{ formatCurrency(totalIncome) }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-b-4 border-red-500">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Despesas Totais</p>
          <h3 class="text-3xl font-black text-red-600 dark:text-red-400">{{ formatCurrency(totalExpense) }}</h3>
       </UCard>
       <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm" :class="balance >= 0 ? 'border-b-4 border-primary-500' : 'border-b-4 border-orange-500'">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Balanço</p>
          <h3 class="text-3xl font-black" :class="balance >= 0 ? 'text-gray-900 dark:text-white' : 'text-orange-500'">{{ formatCurrency(balance) }}</h3>
       </UCard>
    </div>

    <!-- Financial Chart & Breakdown -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <!-- Chart -->
        <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm lg:col-span-2">
            <template #header>
                <h3 class="text-lg font-black tracking-tight">Evolução do Fluxo de Caixa</h3>
            </template>
            <div class="h-64 flex items-center justify-center text-gray-400 italic">
                <!-- Gráfico de Barras com Receitas vs Despesas (Placeholder visual) -->
                <UIcon name="i-heroicons-presentation-chart-bar" class="w-16 h-16 opacity-20 mr-4" />
                <span>Os gráficos de rentabilidade serão gerados com mais dados.</span>
            </div>
        </UCard>

        <!-- Category Breakdown -->
        <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
            <template #header>
                <h3 class="text-lg font-black tracking-tight">Despesas por Categoria</h3>
            </template>
            <div class="space-y-4">
                <div v-for="[category, amount] in expensesByCategory" :key="category" class="flex items-center justify-between">
                    <span class="font-bold text-gray-700 dark:text-gray-300">{{ category }}</span>
                    <span class="font-black text-red-500">{{ formatCurrency(amount) }}</span>
                </div>
                <div v-if="expensesByCategory.length === 0" class="text-center text-gray-400 italic py-4">Sem dados registados.</div>
            </div>
        </UCard>
    </div>

    <!-- Transactions Table -->
    <UCard class="rounded-[2.5rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
        <template #header>
            <h3 class="text-lg font-black tracking-tight">Últimas Transações</h3>
        </template>
        <UTable :rows="transactions" :columns="columns" :ui="{ td: { padding: 'py-4 px-6' }, th: { padding: 'py-3 px-6' } }">
            <template #type-data="{ row }">
                <UBadge :color="row.type === 'Receita' ? 'green' : 'red'" variant="subtle" size="xs" class="rounded-full font-black">
                    {{ row.type }}
                </UBadge>
            </template>
            <template #amount-data="{ row }">
                <span class="font-black" :class="row.type === 'Receita' ? 'text-green-600' : 'text-red-600'">
                    {{ row.type === 'Receita' ? '+' : '-' }} {{ formatCurrency(row.amount) }}
                </span>
            </template>
            <template #date-data="{ row }">
                <span class="text-gray-500 font-medium">{{ formatDate(row.date) }}</span>
            </template>
        </UTable>
    </UCard>

    <!-- Create Modal -->
    <UModal v-model="showCreateModal" :ui="{ width: 'sm:max-w-md' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight flex items-center gap-2">
                 <UIcon :name="formData.type === 'Receita' ? 'i-heroicons-arrow-trending-up' : 'i-heroicons-arrow-trending-down'" :class="formData.type === 'Receita' ? 'text-green-500' : 'text-red-500'" />
                 Nova {{ formData.type }}
             </h3>
          </template>
          <form @submit.prevent="saveTransaction" class="space-y-4">
             <UFormGroup label="Descrição" required>
                <UInput v-model="formData.description" placeholder="Ex: Compra de Milho" size="lg" autofocus />
             </UFormGroup>
             <div class="grid grid-cols-2 gap-4">
                <UFormGroup label="Valor" required>
                    <UInput v-model="formData.amount" type="number" step="0.01" size="lg" />
                </UFormGroup>
                <UFormGroup label="Data" required>
                    <UInput v-model="formData.date" type="date" size="lg" />
                </UFormGroup>
             </div>
             <UFormGroup label="Categoria" required>
                <USelectMenu v-model="formData.category" :options="['Venda de Animais', 'Alimentação', 'Saúde', 'Mão de Obra', 'Adiantamento Vaqueiros', 'Infraestrutura', 'Outros']" size="lg" />
             </UFormGroup>
             
             <div class="flex justify-end gap-3 pt-4 border-t border-gray-100 dark:border-gray-800 mt-6">
                <UButton color="gray" variant="ghost" @click="showCreateModal = false">Cancelar</UButton>
                <UButton type="submit" :color="formData.type === 'Receita' ? 'green' : 'red'" class="font-bold px-6">Registar</UButton>
             </div>
          </form>
       </UCard>
    </UModal>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useFinance } from '../modules/finance/composables/useFinance'

const { transactions, loadTransactions, addTransaction } = useFinance()
const showCreateModal = ref(false)

const formData = ref({
    type: 'Despesa' as 'Receita' | 'Despesa',
    category: 'Alimentação',
    amount: 0,
    date: new Date().toISOString().split('T')[0],
    description: ''
})

const columns = [
    { key: 'date', label: 'Data' },
    { key: 'description', label: 'Descrição' },
    { key: 'category', label: 'Categoria' },
    { key: 'type', label: 'Tipo' },
    { key: 'amount', label: 'Valor' }
]

const totalIncome = computed(() => {
    return transactions.value.filter(t => t.type === 'Receita').reduce((sum, t) => sum + t.amount, 0)
})

const totalExpense = computed(() => {
    return transactions.value.filter(t => t.type === 'Despesa').reduce((sum, t) => sum + t.amount, 0)
})

const balance = computed(() => totalIncome.value - totalExpense.value)

const expensesByCategory = computed(() => {
    const expenses = transactions.value.filter(t => t.type === 'Despesa')
    const grouped = expenses.reduce((acc, t) => {
        acc[t.category] = (acc[t.category] || 0) + t.amount
        return acc
    }, {} as Record<string, number>)
    
    return Object.entries(grouped).sort((a, b) => b[1] - a[1])
})

const openCreateModal = (type: 'Receita' | 'Despesa') => {
    formData.value.type = type
    formData.value.description = ''
    formData.value.amount = 0
    formData.value.category = type === 'Receita' ? 'Venda de Animais' : 'Alimentação'
    showCreateModal.value = true
}

const saveTransaction = async () => {
    if (!formData.value.description || !formData.value.amount) return
    
    await addTransaction({
        type: formData.value.type,
        category: formData.value.category as any,
        amount: Number(formData.value.amount),
        date: formData.value.date,
        description: formData.value.description
    })
    
    showCreateModal.value = false
}

const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('pt-AO', { style: 'currency', currency: 'AOA' }).format(value)
}

const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('pt-PT')
}

onMounted(() => {
    loadTransactions()
})
</script>
