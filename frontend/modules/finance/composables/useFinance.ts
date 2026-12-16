import { ref } from 'vue'
import { useDatabase, type FinancialTransaction } from '~/shared/composables/useDatabase'

export const useFinance = () => {
  const db = useDatabase()
  const transactions = ref<FinancialTransaction[]>([])
  const isLoading = ref(false)

  const loadTransactions = async () => {
    if (!db) return
    isLoading.value = true
    try {
      transactions.value = await db.transactions.toArray()
    } finally {
      isLoading.value = false
    }
  }

  const addTransaction = async (record: Omit<FinancialTransaction, 'id' | 'synced_at'>) => {
    if (!db) return
    await db.transactions.add(record as FinancialTransaction)
    await loadTransactions()
  }

  const updateTransaction = async (id: number, updates: Partial<FinancialTransaction>) => {
    if (!db) return
    await db.transactions.update(id, updates)
    await loadTransactions()
  }

  const deleteTransaction = async (id: number) => {
    if (!db) return
    await db.transactions.delete(id)
    await loadTransactions()
  }

  return {
    transactions,
    isLoading,
    loadTransactions,
    addTransaction,
    updateTransaction,
    deleteTransaction
  }
}
