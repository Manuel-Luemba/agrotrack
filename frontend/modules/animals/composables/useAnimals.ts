import { ref, computed } from 'vue'
import { useDatabase, type Animal } from '~/shared/composables/useDatabase'
import { useOnline } from '@vueuse/core'
import { useRuntimeConfig } from '#app'
import { useToast } from '#imports'
import { useAuth } from '~/composables/useAuth'

export const useAnimals = () => {
  const db = useDatabase()
  const isOnline = useOnline()
  const toast = useToast()
  const { isAuthenticated, initAuth, getAuthHeaders } = useAuth()
  const animals = ref<Animal[]>([])
  const isSyncing = ref(false)

  // Carrega da BD local (IndexedDB) super rápido
  const loadLocalAnimals = async () => {
    if (!db) return
    animals.value = await db.animals.orderBy('client_uuid').reverse().toArray()
  }

  // A Magia do Offline-First: Sincroniza com o Django
  const syncWithServer = async () => {
    initAuth()
    if (!isOnline.value || isSyncing.value || !isAuthenticated.value) return

    isSyncing.value = true
    const config = useRuntimeConfig()
    const apiBase = config.public.apiBase
    const headers = getAuthHeaders()

    try {
      // 1. Enviar os que estão pendentes no telemóvel para o Django
      const unsynced = await db.animals.filter(a => !a.synced_at).toArray()
      
      for (const animal of unsynced) {
        try {
          // Marca o animal como a sincronizar na UI local
          await db.animals.update(animal.client_uuid, { 
            _is_syncing: true, 
            _has_error: false, 
            _error_message: undefined 
          })
          await loadLocalAnimals()

          // Chamada à API no Django
          const response = await $fetch<Animal>(`${apiBase}/animals/sync`, {
            method: 'POST',
            headers,
            body: {
              ...animal,
              species_name: animal.species,
              breed_name: animal.breed
            }
          })
          
          // Se o Django devolveu sucesso, atualizamos ou consolidamos localmente
          if (response.client_uuid && response.client_uuid !== animal.client_uuid) {
            // O servidor resolveu a duplicação unindo com um registo existente.
            // Apagamos a linha local repetida para manter a manada perfeitamente exata e limpa.
            await db.animals.delete(animal.client_uuid)
          } else {
            await db.animals.update(animal.client_uuid, { 
              synced_at: response.synced_at || new Date().toISOString(),
              qr_code_data: response.qr_code_data, // O Django gera o QR Code
              id: response.id, // ID real da BD PostgreSQL
              _is_syncing: false,
              _has_error: false,
              _error_message: undefined
            })
          }
        } catch (e: any) {
          console.error(`Falha ao sincronizar animal ${animal.tag_number}`, e)
          
          let errorMessage = 'Servidor Indisponível'
          if (e.data && e.data.message) {
            errorMessage = e.data.message
          } else if (e.message && !e.message.includes('fetch') && !e.message.includes('http')) {
             errorMessage = e.message
          }

          await db.animals.update(animal.client_uuid, { 
            _is_syncing: false, 
            _has_error: true,
            _error_message: errorMessage
          })
          toast.add({
            title: `Sincronização Adiada`,
            description: `O animal ${animal.tag_number} não foi enviado porque o servidor central está offline.`,
            color: 'orange',
            icon: 'i-heroicons-cloud-arrow-down'
          })
        }
      }

      // 2. Buscar as novidades do Django (animais criados por outros trabalhadores)
      try {
        const serverAnimals = await $fetch<Animal[]>(`${apiBase}/animals`, { headers })
        
        if (serverAnimals && serverAnimals.length > 0) {
          // Protege os registos locais ainda não sincronizados de serem reescritos indevidamente
          const localUnsyncedUuids = new Set((await db.animals.filter(a => !a.synced_at).toArray()).map(a => a.client_uuid))
          const safeServerAnimals = serverAnimals.filter(a => !localUnsyncedUuids.has(a.client_uuid))
          
          if (safeServerAnimals.length > 0) {
            await db.animals.bulkPut(safeServerAnimals)
          }
        }
      } catch (e) {
        console.error('Erro ao obter a lista atualizada do servidor:', e)
      }

      // Atualiza a UI
      await loadLocalAnimals()

    } catch (e) {
      console.error('Erro no processo de sincronização:', e)
    } finally {
      isSyncing.value = false
      await loadLocalAnimals()
    }
  }

  // Criar um animal novo (Funciona com ou sem rede)
  const addAnimal = async (animalData: Partial<Animal>) => {
    // Gerar UUID local nativo do browser
    const client_uuid = crypto.randomUUID()
    
    const newAnimal: Animal = {
      client_uuid,
      status: 'active',
      tag_number: animalData.tag_number || '',
      gender: animalData.gender || 'M',
      color: animalData.color || '',
      birth_weight: animalData.birth_weight,
    }
    
    // GUARDA SEMPRE LOCALMENTE PRIMEIRO! A UI é instantânea.
    await db.animals.add(newAnimal)
    
    toast.add({
      title: 'Animal Registado',
      description: `O animal ${newAnimal.tag_number} foi guardado localmente no dispositivo.`,
      color: 'primary',
      icon: 'i-heroicons-check-circle'
    })

    // Tenta sincronizar. Se não houver rede, fica para depois.
    if (isOnline.value) {
      await syncWithServer()
    } else {
      await loadLocalAnimals()
    }
  }

  // Tenta novamente a sincronização de um registo específico em caso de erro prévio
  const retrySyncAnimal = async (client_uuid: string) => {
    await db.animals.update(client_uuid, { 
      _has_error: false, 
      _error_message: undefined 
    })
    await loadLocalAnimals()
    await syncWithServer()
  }

  // Editar um animal existente (Offline-First)
  const updateAnimal = async (client_uuid: string, updates: Partial<Animal>) => {
    // Removemos o synced_at para forçar o re-envio/upsert para o servidor no próximo ciclo
    await db.animals.update(client_uuid, {
      ...updates,
      synced_at: undefined,
      _has_error: false,
      _error_message: undefined
    })

    if (navigator.vibrate) navigator.vibrate(50)

    toast.add({
      title: 'Alterações Guardadas',
      description: `O registo do animal foi atualizado localmente.`,
      color: 'primary',
      icon: 'i-heroicons-pencil-square'
    })
    
    if (isOnline.value) {
      await syncWithServer()
    } else {
      await loadLocalAnimals()
    }
  }

  // Remover/Inativar um animal (Offline-First)
  const deleteAnimal = async (client_uuid: string) => {
    const animal = await db.animals.get(client_uuid)
    if (!animal) return

    if (!animal.synced_at) {
      // Nunca foi sincronizado, remoção local imediata
      await db.animals.delete(client_uuid)
      await loadLocalAnimals()
      return
    }

    const config = useRuntimeConfig()
    const apiBase = config.public.apiBase

    try {
      if (isOnline.value) {
        await $fetch(`${apiBase}/animals/${client_uuid}`, { method: 'DELETE' })
        await db.animals.delete(client_uuid)
      } else {
        await db.animals.update(client_uuid, { status: 'dead', synced_at: undefined })
      }
    } catch (e: any) {
      console.error(`Erro ao remover o animal ${client_uuid}:`, e)
      const errorMsg = e.data?.message || 'Falha ao tentar remover no servidor'
      await db.animals.update(client_uuid, { 
        _has_error: true, 
        _error_message: errorMsg
      })
      toast.add({
        title: 'Erro na Remoção',
        description: errorMsg,
        color: 'red'
      })
    } finally {
      toast.add({
        title: 'Animal Removido',
        description: 'O registo foi removido do sistema.',
        color: 'gray',
        icon: 'i-heroicons-trash'
      })
      await loadLocalAnimals()
    }
  }

  const pendingSyncCount = computed(() => {
    return animals.value.filter(a => !a.synced_at).length
  })

  return {
    animals,
    pendingSyncCount,
    isSyncing,
    loadLocalAnimals,
    syncWithServer,
    addAnimal,
    updateAnimal,
    deleteAnimal,
    retrySyncAnimal
  }
}
