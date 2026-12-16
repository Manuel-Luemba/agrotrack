import { ref, computed } from 'vue'
import { useDatabase, type DeliveryNote, type DeliveryNoteItem } from '~/shared/composables/useDatabase'
import { useOnline } from '@vueuse/core'
import { useToast } from '#imports'
import { useAuth } from '~/composables/useAuth'

export const useDeliveries = () => {
  const db = useDatabase()
  const isOnline = useOnline()
  const toast = useToast()
  const { isAuthenticated, initAuth, authedFetch } = useAuth()

  const deliveries = ref<DeliveryNote[]>([])
  const isSyncing = ref(false)

  const loadLocalDeliveries = async () => {
    if (!db) return
    const list = await db.delivery_notes.toArray()
    deliveries.value = list.sort(
      (a, b) => new Date(b.issue_date).getTime() - new Date(a.issue_date).getTime(),
    )
  }

  const generateLocalNumber = () => {
    const year = new Date().getFullYear()
    const randomSeq = Math.floor(1000 + Math.random() * 9000)
    return `GE-${year}-${randomSeq}`
  }

  const syncWithServer = async () => {
    initAuth()
    if (!db || !isOnline.value || isSyncing.value || !isAuthenticated.value) return

    isSyncing.value = true
    try {
      // 1. Push guias locais não sincronizadas
      const unsynced = await db.delivery_notes.filter(d => !d.synced_at).toArray()
      for (const note of unsynced) {
        try {
          const res = await authedFetch<DeliveryNote>('/sales/deliveries/sync', {
            method: 'POST',
            body: {
              client_uuid: note.client_uuid,
              number: note.number,
              client_name: note.client_name,
              client_nif: note.client_nif || '',
              client_phone: note.client_phone || '',
              destination: note.destination || '',
              notes: note.notes || '',
              items: note.items.map(it => ({
                animal_uuid: it.animal_uuid || null,
                animal_tag: it.animal_tag,
                sale_weight: it.sale_weight,
                price_per_kg: it.price_per_kg,
                total_price: it.total_price,
              })),
              is_signed: note.is_signed,
              signer_name: note.signer_name || '',
              signature_data: note.signature_data || '',
              signed_at: note.signed_at || null,
            },
          })

          await db.delivery_notes.put({
            ...note,
            id: res.id,
            number: res.number,
            total_weight: res.total_weight,
            total_amount: res.total_amount,
            synced_at: res.synced_at || new Date().toISOString(),
          })
        } catch (err) {
          console.error(`Falha ao sincronizar guia ${note.number}:`, err)
        }
      }

      // 2. Pull guias do servidor (criadas noutros dispositivos)
      try {
        const serverNotes = await authedFetch<DeliveryNote[]>('/sales/deliveries')
        if (Array.isArray(serverNotes) && serverNotes.length > 0) {
          const localUnsynced = new Set(
            (await db.delivery_notes.filter(d => !d.synced_at).toArray()).map(d => d.client_uuid),
          )
          const safeNotes = serverNotes.filter(n => !localUnsynced.has(n.client_uuid))
          if (safeNotes.length > 0) {
            await db.delivery_notes.bulkPut(safeNotes)
          }
        }
      } catch (err) {
        console.error('Erro ao carregar guias do servidor:', err)
      }

      await loadLocalDeliveries()
    } finally {
      isSyncing.value = false
    }
  }

  const createDelivery = async (payload: {
    client_name: string
    client_nif?: string
    client_phone?: string
    destination?: string
    notes?: string
    items: DeliveryNoteItem[]
  }) => {
    if (!db) return null

    const client_uuid = crypto.randomUUID()
    const total_weight = payload.items.reduce((acc, it) => acc + Number(it.sale_weight || 0), 0)
    const total_amount = payload.items.reduce(
      (acc, it) => acc + Number(it.sale_weight || 0) * Number(it.price_per_kg || 0),
      0,
    )

    const note: DeliveryNote = {
      client_uuid,
      number: generateLocalNumber(),
      client_name: payload.client_name.trim(),
      client_nif: payload.client_nif?.trim() || '',
      client_phone: payload.client_phone?.trim() || '',
      destination: payload.destination?.trim() || '',
      issue_date: new Date().toISOString(),
      total_weight,
      total_amount,
      notes: payload.notes?.trim() || '',
      items: payload.items.map(it => ({
        animal_uuid: it.animal_uuid || null,
        animal_tag: it.animal_tag,
        sale_weight: Number(it.sale_weight),
        price_per_kg: Number(it.price_per_kg),
        total_price: Number(it.sale_weight) * Number(it.price_per_kg),
      })),
      is_signed: false,
      signer_name: '',
      signature_data: '',
      signed_at: null,
      synced_at: null,
    }

    await db.delivery_notes.add(note)
    toast.add({
      title: `Guia ${note.number} criada`,
      description: 'Guardada localmente. Pronta para recolha de assinatura digital.',
      color: 'emerald',
      icon: 'i-heroicons-document-check',
    })

    if (isOnline.value && isAuthenticated.value) {
      await syncWithServer()
    } else {
      await loadLocalDeliveries()
    }
    return note
  }

  const signDelivery = async (
    client_uuid: string,
    signer_name: string,
    signature_data: string,
    notes?: string,
  ) => {
    if (!db) return false

    const nowIso = new Date().toISOString()
    await db.delivery_notes.update(client_uuid, {
      is_signed: true,
      signer_name: signer_name.trim(),
      signature_data,
      signed_at: nowIso,
      notes: notes !== undefined ? notes.trim() : undefined,
      synced_at: null, // força sincronização da assinatura para o servidor
    })

    toast.add({
      title: 'Guia Assinada com Sucesso!',
      description: `Assinatura digital de ${signer_name.trim()} registada como prova legal.`,
      color: 'emerald',
      icon: 'i-heroicons-shield-check',
    })

    if (isOnline.value && isAuthenticated.value) {
      await syncWithServer()
    } else {
      await loadLocalDeliveries()
    }
    return true
  }

  const deleteDelivery = async (client_uuid: string) => {
    if (!db) return
    const existing = await db.delivery_notes.get(client_uuid)
    if (!existing) return
    if (existing.is_signed) {
      toast.add({
        title: 'Ação Bloqueada',
        description: 'Uma guia já assinada é prova legal imutável e não pode ser eliminada.',
        color: 'red',
      })
      return
    }

    if (existing.synced_at && isOnline.value && isAuthenticated.value) {
      try {
        await authedFetch(`/sales/deliveries/${client_uuid}`, { method: 'DELETE' })
      } catch (err) {
        console.error('Erro ao eliminar guia no servidor:', err)
      }
    }

    await db.delivery_notes.delete(client_uuid)
    toast.add({
      title: 'Guia Removida',
      description: `Guia ${existing.number} eliminada.`,
      color: 'gray',
    })
    await loadLocalDeliveries()
  }

  const pendingSyncCount = computed(() => deliveries.value.filter(d => !d.synced_at).length)
  const signedCount = computed(() => deliveries.value.filter(d => d.is_signed).length)
  const unsignedCount = computed(() => deliveries.value.filter(d => !d.is_signed).length)

  return {
    deliveries,
    isSyncing,
    pendingSyncCount,
    signedCount,
    unsignedCount,
    loadLocalDeliveries,
    syncWithServer,
    createDelivery,
    signDelivery,
    deleteDelivery,
  }
}
