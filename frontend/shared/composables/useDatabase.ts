import Dexie, { type Table } from 'dexie'

export interface Animal {
  client_uuid: string
  tag_number: string
  species_id?: number
  breed_id?: number
  name?: string
  color?: string
  gender: 'M' | 'F'
  birth_date?: string
  birth_weight?: number
  father_tag?: string
  mother_tag?: string
  created_at: Date | string
  species?: string
  breed?: string
  location?: string
  status: string
  synced_at?: string
  _is_syncing?: boolean
  _has_error?: boolean
  _error_message?: string
}

export interface Species {
  id?: number
  name: string
}

export interface Breed {
  id?: number
  name: string
  species_name: string
}

export interface Weight {
  id?: number
  animal_uuid: string
  weight: number
  date: string
  ecc?: number // Escore de Condição Corporal (1 a 5)
  notes?: string
  synced_at?: string
}

export interface HealthRecord {
  id?: number
  animal_uuid: string
  type: 'Vacina' | 'Tratamento' | 'Exame'
  name: string
  date: string
  dosage?: string
  batch?: string // Lote do medicamento
  professional?: string // Veterinário/Técnico
  next_dose?: string
  notes?: string
  synced_at?: string
}

export interface ReproductionRecord {
  id?: number
  animal_uuid: string
  partner_tag?: string
  type: 'Cobrição Natural' | 'Inseminação Artificial' | 'Transferência de Embrião'
  date: string
  status: 'Pendente' | 'Prenha' | 'Vazia' | 'Aborto'
  expected_birth_date?: string
  notes?: string
  synced_at?: string
}

export interface Location {
  id?: number
  name: string
  type: 'Piquete' | 'Curral' | 'Maternidade' | 'Quarentena'
  capacity?: number
  status: 'Ativo' | 'Em Descanso' | 'Manutenção'
  notes?: string
}

export interface InventoryItem {
  id?: number
  name: string
  category: 'Vacina' | 'Medicamento' | 'Ração' | 'Sêmen' | 'Outros'
  quantity: number
  unit: 'Doses' | 'Kg' | 'Sacos' | 'Unidades'
  expiration_date?: string
  min_quantity?: number
}

export interface FinancialTransaction {
  id?: number
  type: 'Receita' | 'Despesa'
  category: 'Venda de Animais' | 'Alimentação' | 'Saúde' | 'Mão de Obra' | 'Adiantamento Vaqueiros' | 'Infraestrutura' | 'Outros'
  amount: number
  date: string
  description: string
  related_entity?: string // UUID do animal, lote ou nome do fornecedor
  synced_at?: string
}

export interface MarketLot {
  id?: number
  name: string
  date: string
  status: 'Planeado' | 'Vendido' | 'Cancelado'
  animal_uuids: string[]
  price_per_kg: number
  buyer?: string
  notes?: string
}

export interface DeliveryNoteItem {
  id?: string
  animal_uuid?: string | null
  animal_tag: string
  sale_weight: number
  price_per_kg: number
  total_price: number
}

export interface DeliveryNote {
  client_uuid: string
  id?: string
  number: string
  client_name: string
  client_nif?: string
  client_phone?: string
  destination?: string
  issue_date: string
  total_weight: number
  total_amount: number
  notes?: string
  items: DeliveryNoteItem[]
  is_signed: boolean
  signer_name?: string
  signature_data?: string
  signed_at?: string | null
  synced_at?: string | null
}

export class AgroTrackDB extends Dexie {
  animals!: Table<Animal, string>
  species!: Table<Species, number>
  breeds!: Table<Breed, number>
  weights!: Table<Weight, number>
  health_records!: Table<HealthRecord, number>
  reproduction!: Table<ReproductionRecord, number>
  locations!: Table<Location, number>
  inventory!: Table<InventoryItem, number>
  transactions!: Table<FinancialTransaction, number>
  market_lots!: Table<MarketLot, number>
  delivery_notes!: Table<DeliveryNote, string>

  constructor() {
    super('AgroTrackDB')
    
    // Schema - Versão 8
    this.version(8).stores({
      animals: 'client_uuid, tag_number, status, location, synced_at',
      species: '++id, name',
      breeds: '++id, name, species_name',
      weights: '++id, animal_uuid, date',
      health_records: '++id, animal_uuid, date, type',
      reproduction: '++id, animal_uuid, date, status',
      locations: '++id, name, type, status',
      inventory: '++id, name, category, expiration_date',
      transactions: '++id, type, category, date, synced_at',
      market_lots: '++id, name, status, date'
    })

    // Schema - Versão 9 (Guias de Entrega com Assinatura Digital)
    this.version(9).stores({
      animals: 'client_uuid, tag_number, status, location, synced_at',
      species: '++id, name',
      breeds: '++id, name, species_name',
      weights: '++id, animal_uuid, date',
      health_records: '++id, animal_uuid, date, type',
      reproduction: '++id, animal_uuid, date, status',
      locations: '++id, name, type, status',
      inventory: '++id, name, category, expiration_date',
      transactions: '++id, type, category, date, synced_at',
      market_lots: '++id, name, status, date',
      delivery_notes: 'client_uuid, number, client_name, is_signed, issue_date, synced_at'
    })
  }
}

let db: AgroTrackDB

export const useDatabase = () => {
  if (typeof window !== 'undefined' && !db) {
    db = new AgroTrackDB()
  }
  return db
}
