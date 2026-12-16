import { ref } from 'vue'
import { useRuntimeConfig } from '#app'
import { useOnline } from '@vueuse/core'
import { useToast } from '#imports'
import { useDatabase } from '~/shared/composables/useDatabase'
import { useAuth } from '~/composables/useAuth'

export interface SyncSummary {
  animals: number
  weights: number
  health: number
  reproduction: number
  finances: number
  inventory: number
  lots: number
  deliveries: number
  locations: number
  errors: number
}

const LAST_SYNC_KEY = 'agrotrack_last_sync'

export const useCloudSync = () => {
  const db = useDatabase()
  const isOnline = useOnline()
  const toast = useToast()
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase
  const { isAuthenticated, initAuth, getAuthHeaders, refreshAccessToken } = useAuth()

  const isSyncing = ref(false)
  const lastSyncAt = ref<string | null>(
    typeof window !== 'undefined' ? localStorage.getItem(LAST_SYNC_KEY) : null,
  )

  const authedFetch = async <T>(path: string, options: any = {}): Promise<T> => {
    try {
      return await $fetch<T>(`${apiBase}${path}`, {
        ...options,
        headers: {
          ...(options.headers || {}),
          ...getAuthHeaders(),
        },
      })
    } catch (err: any) {
      if (err?.status === 401 || err?.statusCode === 401) {
        const refreshed = await refreshAccessToken()
        if (refreshed) {
          return await $fetch<T>(`${apiBase}${path}`, {
            ...options,
            headers: {
              ...(options.headers || {}),
              ...getAuthHeaders(),
            },
          })
        }
      }
      throw err
    }
  }

  const syncAll = async (): Promise<SyncSummary> => {
    initAuth()
    const summary: SyncSummary = {
      animals: 0,
      weights: 0,
      health: 0,
      reproduction: 0,
      finances: 0,
      inventory: 0,
      lots: 0,
      deliveries: 0,
      locations: 0,
      errors: 0,
    }

    if (!db || !isOnline.value) {
      toast.add({
        title: 'Sem ligação à internet',
        description: 'Os dados continuam seguros localmente e serão sincronizados assim que houver rede.',
        color: 'orange',
      })
      return summary
    }

    if (!isAuthenticated.value) {
      toast.add({
        title: 'Inicie sessão para sincronizar',
        description: 'Entre na conta da sua fazenda para enviar e receber dados na nuvem.',
        color: 'amber',
      })
      return summary
    }

    if (isSyncing.value) return summary
    isSyncing.value = true

    try {
      // 1. Animais (devem ir primeiro porque Pesagens/Sanidade/Reprodução dependem deles)
      const unsyncedAnimals = await db.animals.filter(a => !a.synced_at).toArray()
      for (const animal of unsyncedAnimals) {
        try {
          const res: any = await authedFetch('/animals/sync', {
            method: 'POST',
            body: {
              ...animal,
              species_name: animal.species,
              breed_name: animal.breed,
            },
          })
          await db.animals.update(animal.client_uuid, {
            synced_at: res.synced_at || new Date().toISOString(),
            _is_syncing: false,
            _has_error: false,
            _error_message: undefined,
          })
          summary.animals++
        } catch {
          await db.animals.update(animal.client_uuid, {
            _is_syncing: false,
            _has_error: true,
            _error_message: 'Falha ao sincronizar com o servidor',
          })
          summary.errors++
        }
      }

      // 2. Pesagens & ECC
      const unsyncedWeights = await db.weights.filter(w => !w.synced_at).toArray()
      for (const w of unsyncedWeights) {
        try {
          const res: any = await authedFetch('/weighing/sync', {
            method: 'POST',
            body: {
              animal_uuid: w.animal_uuid,
              weight: w.weight,
              date: w.date,
              ecc: w.ecc ?? null,
              notes: w.notes || '',
            },
          })
          if (w.id) {
            await db.weights.update(w.id, { synced_at: res.synced_at || new Date().toISOString() })
          }
          summary.weights++
        } catch {
          summary.errors++
        }
      }

      // 3. Sanidade
      const unsyncedHealth = await db.health_records.filter(h => !h.synced_at).toArray()
      for (const h of unsyncedHealth) {
        try {
          const res: any = await authedFetch('/health/sync', {
            method: 'POST',
            body: {
              animal_uuid: h.animal_uuid,
              type: h.type,
              name: h.name,
              date: h.date,
              dosage: h.dosage || '',
              batch: h.batch || '',
              professional: h.professional || '',
              next_dose: h.next_dose || null,
              notes: h.notes || '',
            },
          })
          if (h.id) {
            await db.health_records.update(h.id, { synced_at: res.synced_at || new Date().toISOString() })
          }
          summary.health++
        } catch {
          summary.errors++
        }
      }

      // 4. Reprodução
      const unsyncedRepro = await db.reproduction.filter(r => !r.synced_at).toArray()
      for (const r of unsyncedRepro) {
        try {
          const res: any = await authedFetch('/reproduction/sync', {
            method: 'POST',
            body: {
              animal_uuid: r.animal_uuid,
              partner_tag: r.partner_tag || '',
              type: r.type,
              date: r.date,
              status: r.status,
              expected_birth_date: r.expected_birth_date || null,
              notes: r.notes || '',
            },
          })
          if (r.id) {
            await db.reproduction.update(r.id, { synced_at: res.synced_at || new Date().toISOString() })
          }
          summary.reproduction++
        } catch {
          summary.errors++
        }
      }

      // 5. Finanças
      const unsyncedTx = await db.transactions.filter(t => !t.synced_at).toArray()
      for (const t of unsyncedTx) {
        try {
          const res: any = await authedFetch('/finances/sync', {
            method: 'POST',
            body: {
              type: t.type,
              category: t.category,
              amount: t.amount,
              date: t.date,
              description: t.description || '',
              related_entity: t.related_entity || '',
            },
          })
          if (t.id) {
            await db.transactions.update(t.id, { synced_at: res.synced_at || new Date().toISOString() })
          }
          summary.finances++
        } catch {
          summary.errors++
        }
      }

      // 6. Inventário
      const allInventory = await db.inventory.toArray()
      for (const item of allInventory) {
        try {
          await authedFetch('/inventory/sync', {
            method: 'POST',
            body: {
              name: item.name,
              category: item.category,
              quantity: item.quantity,
              unit: item.unit,
              expiration_date: item.expiration_date || null,
              min_quantity: item.min_quantity ?? null,
            },
          })
          summary.inventory++
        } catch {
          summary.errors++
        }
      }

      // 7. Lotes de Venda
      const allLots = await db.market_lots.toArray()
      for (const lot of allLots) {
        try {
          await authedFetch('/sales/lots/sync', {
            method: 'POST',
            body: {
              name: lot.name,
              date: lot.date,
              status: lot.status,
              animal_uuids: lot.animal_uuids || [],
              price_per_kg: lot.price_per_kg,
              buyer: lot.buyer || '',
              notes: lot.notes || '',
            },
          })
          summary.lots++
        } catch {
          summary.errors++
        }
      }

      // 7b. Guias de Entrega com Assinatura Digital
      const unsyncedDeliveries = await db.delivery_notes.filter(d => !d.synced_at).toArray()
      for (const note of unsyncedDeliveries) {
        try {
          const res: any = await authedFetch('/sales/deliveries/sync', {
            method: 'POST',
            body: {
              client_uuid: note.client_uuid,
              number: note.number,
              client_name: note.client_name,
              client_nif: note.client_nif || '',
              client_phone: note.client_phone || '',
              destination: note.destination || '',
              notes: note.notes || '',
              items: note.items || [],
              is_signed: note.is_signed,
              signer_name: note.signer_name || '',
              signature_data: note.signature_data || '',
              signed_at: note.signed_at || null,
            },
          })
          await db.delivery_notes.update(note.client_uuid, {
            id: res.id,
            number: res.number,
            synced_at: res.synced_at || new Date().toISOString(),
          })
          summary.deliveries++
        } catch {
          summary.errors++
        }
      }

      // 8. Pastos / Localizações
      const allLocations = await db.locations.toArray()
      for (const loc of allLocations) {
        try {
          await authedFetch('/tenants/locations/sync', {
            method: 'POST',
            body: {
              name: loc.name,
              type: loc.type,
              capacity: loc.capacity ?? null,
              status: loc.status,
              notes: loc.notes || '',
            },
          })
          summary.locations++
        } catch {
          summary.errors++
        }
      }

      // 9. Pull de animais novos criados em outros dispositivos
      try {
        const serverAnimals = await authedFetch<any[]>('/animals')
        if (Array.isArray(serverAnimals) && serverAnimals.length > 0) {
          const localUnsynced = new Set(
            (await db.animals.filter(a => !a.synced_at).toArray()).map(a => a.client_uuid),
          )
          const safeToPut = serverAnimals.filter(a => !localUnsynced.has(a.client_uuid))
          if (safeToPut.length > 0) {
            await db.animals.bulkPut(safeToPut)
          }
        }
      } catch {
        // Ignora erro de pull se o push já foi reportado
      }

      const nowIso = new Date().toISOString()
      lastSyncAt.value = nowIso
      if (typeof window !== 'undefined') {
        localStorage.setItem(LAST_SYNC_KEY, nowIso)
      }

      const totalSynced =
        summary.animals +
        summary.weights +
        summary.health +
        summary.reproduction +
        summary.finances +
        summary.lots +
        summary.deliveries

      toast.add({
        title: summary.errors === 0 ? 'Sincronização Concluída!' : 'Sincronização Parcial',
        description:
          summary.errors === 0
            ? `${totalSynced} registos atualizados na nuvem com sucesso.`
            : `${totalSynced} enviados, ${summary.errors} com erro.`,
        color: summary.errors === 0 ? 'emerald' : 'orange',
      })
    } finally {
      isSyncing.value = false
    }

    return summary
  }

  return {
    isSyncing,
    lastSyncAt,
    syncAll,
  }
}
