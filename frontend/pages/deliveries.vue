<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-8">
    <!-- Header -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <div class="flex items-center gap-2 mb-2">
          <UBadge color="primary" variant="soft" size="xs" class="rounded-full font-black uppercase tracking-widest px-3">
            Comercial &amp; Talho
          </UBadge>
          <UBadge color="emerald" variant="subtle" size="xs" class="rounded-full font-bold px-2.5">
            Prova Legal Digital
          </UBadge>
        </div>
        <h1 class="text-3xl sm:text-4xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
          <UIcon name="i-heroicons-document-check" class="text-primary-500 w-9 h-9" />
          Guias de Entrega
        </h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Emissão de guias, pesagem de embarque e recolha de assinatura digital no ecrã (offline e nuvem).
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <UButton
          color="white"
          variant="solid"
          icon="i-heroicons-arrow-path"
          :loading="isSyncing"
          class="font-bold rounded-xl shadow-sm"
          @click="syncWithServer"
        >
          Sincronizar
        </UButton>
        <UButton
          color="primary"
          icon="i-heroicons-plus"
          size="md"
          class="font-bold rounded-xl shadow-lg shadow-primary-500/20"
          @click="openCreateModal"
        >
          Nova Guia de Entrega
        </UButton>
      </div>
    </div>

    <!-- KPI Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
      <UCard class="rounded-3xl border-0 bg-gradient-to-br from-primary-600 to-emerald-700 text-white shadow-xl shadow-primary-500/20 relative overflow-hidden">
        <div class="absolute -right-4 -top-4 opacity-10 pointer-events-none">
          <UIcon name="i-heroicons-document-text" class="w-32 h-32" />
        </div>
        <p class="text-[11px] font-black uppercase tracking-widest text-primary-100">Total de Guias</p>
        <ClientOnly>
          <p class="text-4xl font-black tracking-tight mt-2">{{ deliveries.length }}</p>
          <template #fallback><p class="text-4xl font-black tracking-tight mt-2">--</p></template>
        </ClientOnly>
        <p class="text-xs text-primary-100 mt-2 font-medium">Registos imutáveis na fazenda</p>
      </UCard>

      <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
        <div class="flex items-center justify-between">
          <p class="text-[11px] font-black uppercase tracking-widest text-gray-400">Assinadas</p>
          <div class="p-2 rounded-xl bg-emerald-50 dark:bg-emerald-950/40">
            <UIcon name="i-heroicons-shield-check" class="w-5 h-5 text-emerald-500" />
          </div>
        </div>
        <ClientOnly>
          <p class="text-3xl font-black text-gray-900 dark:text-white mt-2">{{ signedCount }}</p>
          <template #fallback><p class="text-3xl font-black text-gray-900 dark:text-white mt-2">--</p></template>
        </ClientOnly>
        <p class="text-xs text-emerald-600 dark:text-emerald-400 font-semibold mt-1">Com prova legal válida</p>
      </UCard>

      <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
        <div class="flex items-center justify-between">
          <p class="text-[11px] font-black uppercase tracking-widest text-gray-400">Pendentes</p>
          <div class="p-2 rounded-xl bg-orange-50 dark:bg-orange-950/40">
            <UIcon name="i-heroicons-pencil-square" class="w-5 h-5 text-orange-500" />
          </div>
        </div>
        <ClientOnly>
          <p class="text-3xl font-black text-gray-900 dark:text-white mt-2">{{ unsignedCount }}</p>
          <template #fallback><p class="text-3xl font-black text-gray-900 dark:text-white mt-2">--</p></template>
        </ClientOnly>
        <p class="text-xs text-orange-500 font-semibold mt-1">A aguardar assinatura</p>
      </UCard>

      <UCard class="rounded-3xl border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
        <div class="flex items-center justify-between">
          <p class="text-[11px] font-black uppercase tracking-widest text-gray-400">Volume Faturado</p>
          <div class="p-2 rounded-xl bg-blue-50 dark:bg-blue-950/40">
            <UIcon name="i-heroicons-banknotes" class="w-5 h-5 text-blue-500" />
          </div>
        </div>
        <ClientOnly>
          <p class="text-2xl font-black text-gray-900 dark:text-white mt-2 truncate">{{ formatCurrency(totalVolumeAmount) }}</p>
          <template #fallback><p class="text-2xl font-black text-gray-900 dark:text-white mt-2">--</p></template>
        </ClientOnly>
        <ClientOnly>
          <p class="text-xs text-gray-500 font-semibold mt-1">{{ totalVolumeWeight.toFixed(1) }} kg entregues</p>
          <template #fallback><p class="text-xs text-gray-500 font-semibold mt-1">-- kg</p></template>
        </ClientOnly>
      </UCard>
    </div>

    <!-- Filters & Search -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white dark:bg-gray-900 p-4 rounded-2xl border border-gray-200 dark:border-gray-800 shadow-sm">
      <div class="flex items-center gap-2">
        <UButton
          v-for="tab in filterTabs"
          :key="tab.value"
          size="sm"
          :color="activeFilter === tab.value ? 'primary' : 'gray'"
          :variant="activeFilter === tab.value ? 'solid' : 'ghost'"
          class="font-bold rounded-xl"
          @click="activeFilter = tab.value"
        >
          {{ tab.label }}
        </UButton>
      </div>

      <UInput
        v-model="searchQuery"
        icon="i-heroicons-magnifying-glass"
        placeholder="Pesquisar por número ou cliente..."
        size="sm"
        class="w-full sm:w-72"
      />
    </div>

    <!-- Delivery Notes Grid -->
    <ClientOnly>
      <div v-if="filteredDeliveries.length > 0" class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <UCard
          v-for="note in filteredDeliveries"
          :key="note.client_uuid"
          class="rounded-3xl border-0 ring-1 ring-gray-200 dark:ring-gray-800 shadow-sm hover:shadow-lg transition-all"
        >
          <div class="flex items-start justify-between gap-4 mb-4">
            <div>
              <div class="flex items-center gap-2 flex-wrap">
                <span class="font-mono text-xs font-black px-2.5 py-1 rounded-lg bg-gray-100 dark:bg-gray-800 text-gray-800 dark:text-gray-200">
                  {{ note.number }}
                </span>
                <UBadge
                  :color="note.is_signed ? 'emerald' : 'orange'"
                  variant="subtle"
                  size="xs"
                  class="rounded-full font-bold px-2.5"
                >
                  <UIcon
                    :name="note.is_signed ? 'i-heroicons-shield-check' : 'i-heroicons-clock'"
                    class="w-3.5 h-3.5 mr-1"
                  />
                  {{ note.is_signed ? 'Assinada' : 'Pendente Assinatura' }}
                </UBadge>
                <UBadge
                  :color="note.synced_at ? 'blue' : 'amber'"
                  variant="soft"
                  size="xs"
                  class="rounded-full font-bold"
                >
                  {{ note.synced_at ? 'Nuvem' : 'Local' }}
                </UBadge>
              </div>
              <h3 class="text-xl font-black text-gray-900 dark:text-white mt-2">
                {{ note.client_name }}
              </h3>
              <p class="text-xs text-gray-500 font-medium mt-0.5">
                {{ formatDate(note.issue_date) }}
                <span v-if="note.destination"> • {{ note.destination }}</span>
              </p>
            </div>

            <div class="text-right">
              <p class="text-[10px] font-black uppercase tracking-wider text-gray-400">Valor Total</p>
              <p class="text-lg font-black text-emerald-600 dark:text-emerald-400">
                {{ formatCurrency(note.total_amount) }}
              </p>
              <p class="text-xs font-bold text-gray-500">{{ Number(note.total_weight).toFixed(1) }} kg</p>
            </div>
          </div>

          <!-- Items Summary -->
          <div class="p-3 rounded-2xl bg-gray-50 dark:bg-gray-800/50 border border-gray-100 dark:border-gray-800 mb-4">
            <p class="text-[10px] font-black uppercase tracking-widest text-gray-400 mb-2">
              Animais / Itens ({{ note.items?.length || 0 }})
            </p>
            <div class="flex flex-wrap gap-1.5">
              <span
                v-for="(item, idx) in note.items"
                :key="idx"
                class="text-xs font-bold px-2.5 py-1 rounded-lg bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-200"
              >
                {{ item.animal_tag }} • {{ item.sale_weight }} kg
              </span>
            </div>
          </div>

          <!-- Signature Preview if Signed -->
          <div
            v-if="note.is_signed && note.signature_data"
            class="flex items-center justify-between gap-3 p-3 rounded-2xl bg-emerald-50/70 dark:bg-emerald-950/20 border border-emerald-200/70 dark:border-emerald-900/40 mb-4"
          >
            <div class="min-w-0">
              <p class="text-[10px] font-black uppercase tracking-widest text-emerald-700 dark:text-emerald-400">
                Assinado por
              </p>
              <p class="text-sm font-bold text-gray-900 dark:text-white truncate">{{ note.signer_name }}</p>
              <p v-if="note.signed_at" class="text-[11px] text-gray-500">{{ formatDateTime(note.signed_at) }}</p>
            </div>
            <img
              :src="note.signature_data"
              alt="Assinatura digital"
              class="h-12 max-w-[140px] object-contain bg-white rounded-xl border border-emerald-200 px-2 py-1"
            />
          </div>

          <!-- Card Footer Actions -->
          <div class="flex items-center justify-between pt-3 border-t border-gray-100 dark:border-gray-800">
            <span class="text-[11px] font-mono text-gray-400">
              ID: {{ note.client_uuid.slice(0, 8) }}
            </span>
            <div class="flex items-center gap-2">
              <UButton
                v-if="!note.is_signed"
                color="primary"
                size="sm"
                icon="i-heroicons-pencil-square"
                class="font-bold rounded-xl shadow-md shadow-primary-500/20"
                @click="openSignModal(note)"
              >
                Assinar Guia
              </UButton>
              <UButton
                v-if="note.is_signed"
                color="emerald"
                variant="soft"
                size="sm"
                icon="i-heroicons-document-magnifying-glass"
                class="font-bold rounded-xl"
                @click="openReceiptModal(note)"
              >
                Ver Comprovativo
              </UButton>
              <UButton
                v-if="!note.is_signed"
                color="red"
                variant="ghost"
                size="sm"
                icon="i-heroicons-trash"
                @click="handleDelete(note.client_uuid)"
              />
            </div>
          </div>
        </UCard>
      </div>

      <!-- Empty State -->
      <div
        v-else
        class="bg-white dark:bg-gray-900 rounded-3xl border border-dashed border-gray-300 dark:border-gray-700 py-16 px-6 text-center"
      >
        <div class="inline-flex p-4 rounded-2xl bg-primary-50 dark:bg-primary-950/30 mb-4">
          <UIcon name="i-heroicons-document-check" class="w-10 h-10 text-primary-500" />
        </div>
        <h3 class="text-xl font-black text-gray-900 dark:text-white">Nenhuma Guia de Entrega encontrada</h3>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1 max-w-md mx-auto">
          Crie a primeira guia para um talho ou matadouro e recolha a assinatura digital diretamente no ecrã.
        </p>
        <UButton
          color="primary"
          size="lg"
          icon="i-heroicons-plus"
          class="mt-6 font-bold rounded-xl shadow-lg shadow-primary-500/20"
          @click="openCreateModal"
        >
          Emitir Primeira Guia
        </UButton>
      </div>

      <template #fallback>
        <div class="py-16 text-center text-gray-400">
          <UIcon name="i-heroicons-arrow-path" class="w-8 h-8 animate-spin mx-auto mb-2 text-primary-500" />
          <p class="text-sm font-medium">A carregar guias de entrega...</p>
        </div>
      </template>
    </ClientOnly>

    <!-- MODAL 1: Criar Nova Guia de Entrega -->
    <UModal v-model="showCreateModal" :ui="{ width: 'sm:max-w-2xl' }">
      <UCard :ui="{ rounded: 'rounded-3xl', header: { padding: 'p-0' } }">
        <template #header>
          <div class="bg-gradient-to-r from-primary-600 to-emerald-700 px-6 py-5 text-white rounded-t-3xl flex items-center justify-between">
            <div>
              <h3 class="text-xl font-black tracking-tight">Emitir Guia de Entrega</h3>
              <p class="text-xs text-primary-100 mt-0.5">Registo comercial com pesagem confirmada (Offline-First)</p>
            </div>
            <UButton color="white" variant="ghost" icon="i-heroicons-x-mark" class="rounded-full" @click="showCreateModal = false" />
          </div>
        </template>

        <form class="space-y-5" @submit.prevent="handleCreateDelivery">
          <!-- Dados do Cliente -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <UFormGroup label="Cliente / Talho / Matadouro" required>
              <UInput v-model="createForm.client_name" placeholder="Ex: Talho Central Lubango" icon="i-heroicons-building-storefront" size="md" required />
            </UFormGroup>
            <UFormGroup label="NIF (Opcional)">
              <UInput v-model="createForm.client_nif" placeholder="Ex: 5401234567" size="md" />
            </UFormGroup>
            <UFormGroup label="Telefone do Cliente">
              <UInput v-model="createForm.client_phone" placeholder="+244 9XX XXX XXX" icon="i-heroicons-phone" size="md" />
            </UFormGroup>
            <UFormGroup label="Destino / Local de Entrega">
              <UInput v-model="createForm.destination" placeholder="Ex: Mercado Municipal - Cais 2" icon="i-heroicons-map-pin" size="md" />
            </UFormGroup>
          </div>

          <!-- Itens / Animais da Guia -->
          <div class="space-y-3 pt-2 border-t border-gray-100 dark:border-gray-800">
            <div class="flex items-center justify-between">
              <h4 class="text-xs font-black uppercase tracking-wider text-gray-500">
                Animais / Carcaças na Entrega
              </h4>
              <UButton type="button" color="primary" variant="soft" size="xs" icon="i-heroicons-plus" class="font-bold" @click="addItemRow">
                Adicionar Item
              </UButton>
            </div>

            <div
              v-for="(item, index) in createForm.items"
              :key="index"
              class="grid grid-cols-12 gap-2 items-end p-3 rounded-2xl bg-gray-50 dark:bg-gray-800/50 border border-gray-200 dark:border-gray-800"
            >
              <div class="col-span-12 sm:col-span-5">
                <label class="block text-[10px] font-bold uppercase text-gray-400 mb-1">Brinco / Animal</label>
                <div class="flex gap-1.5">
                  <UInput
                    v-model="item.animal_tag"
                    placeholder="Ex: ANG-001 ou Carcaça #1"
                    size="sm"
                    class="flex-1"
                    required
                  />
                  <USelectMenu
                    v-if="animals.length > 0"
                    :options="animals"
                    option-attribute="tag_number"
                    placeholder="Manada"
                    size="sm"
                    class="w-28"
                    @update:model-value="(a: any) => selectAnimalForRow(index, a)"
                  />
                </div>
              </div>

              <div class="col-span-5 sm:col-span-3">
                <label class="block text-[10px] font-bold uppercase text-gray-400 mb-1">Peso (kg)</label>
                <UInput v-model.number="item.sale_weight" type="number" step="0.1" min="0.1" size="sm" required />
              </div>

              <div class="col-span-5 sm:col-span-3">
                <label class="block text-[10px] font-bold uppercase text-gray-400 mb-1">Preço/kg (AOA)</label>
                <UInput v-model.number="item.price_per_kg" type="number" step="50" min="0" size="sm" required />
              </div>

              <div class="col-span-2 sm:col-span-1 flex justify-end">
                <UButton
                  v-if="createForm.items.length > 1"
                  type="button"
                  color="red"
                  variant="ghost"
                  icon="i-heroicons-trash"
                  size="sm"
                  @click="removeItemRow(index)"
                />
              </div>
            </div>
          </div>

          <!-- Totais Calculados -->
          <div class="flex items-center justify-between p-4 rounded-2xl bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/40">
            <div>
              <p class="text-[10px] font-black uppercase tracking-widest text-emerald-700 dark:text-emerald-400">Peso Total Confirmado</p>
              <p class="text-xl font-black text-gray-900 dark:text-white">{{ createTotalWeight.toFixed(1) }} kg</p>
            </div>
            <div class="text-right">
              <p class="text-[10px] font-black uppercase tracking-widest text-emerald-700 dark:text-emerald-400">Valor Total da Guia</p>
              <p class="text-2xl font-black text-emerald-700 dark:text-emerald-400">{{ formatCurrency(createTotalAmount) }}</p>
            </div>
          </div>

          <UFormGroup label="Observações (Opcional)">
            <UTextarea v-model="createForm.notes" placeholder="Ex: Transporte refrigerado, animais inspeccionados pelo veterinário." :rows="2" />
          </UFormGroup>

          <div class="flex justify-end gap-3 pt-3 border-t border-gray-100 dark:border-gray-800">
            <UButton type="button" color="gray" variant="ghost" @click="showCreateModal = false">Cancelar</UButton>
            <UButton type="submit" color="primary" icon="i-heroicons-check" class="font-bold px-6 rounded-xl">
              Criar Guia
            </UButton>
          </div>
        </form>
      </UCard>
    </UModal>

    <!-- MODAL 2: Recolha de Assinatura Digital (Canvas) -->
    <UModal v-model="showSignModal" prevent-close :ui="{ width: 'sm:max-w-xl' }">
      <UCard v-if="activeNote" :ui="{ rounded: 'rounded-3xl', header: { padding: 'p-0' } }">
        <template #header>
          <div class="bg-gradient-to-r from-gray-900 via-emerald-950 to-gray-900 px-6 py-5 text-white rounded-t-3xl flex items-center justify-between">
            <div>
              <div class="flex items-center gap-2">
                <UBadge color="emerald" variant="solid" size="xs" class="font-mono font-black">{{ activeNote.number }}</UBadge>
                <span class="text-xs font-bold text-emerald-300">Prova de Entrega Digital</span>
              </div>
              <h3 class="text-xl font-black tracking-tight mt-1">Recolher Assinatura do Receptor</h3>
            </div>
            <UButton color="white" variant="ghost" icon="i-heroicons-x-mark" class="rounded-full" @click="showSignModal = false" />
          </div>
        </template>

        <form class="space-y-5" @submit.prevent="handleConfirmSignature">
          <!-- Resumo Legal da Guia -->
          <div class="p-4 rounded-2xl bg-gray-50 dark:bg-gray-800/60 border border-gray-200 dark:border-gray-700 space-y-2 text-sm">
            <div class="flex justify-between">
              <span class="text-gray-500">Cliente / Talho:</span>
              <span class="font-bold text-gray-900 dark:text-white">{{ activeNote.client_name }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-500">Itens / Cabeças:</span>
              <span class="font-bold text-gray-900 dark:text-white">{{ activeNote.items.length }} ({{ Number(activeNote.total_weight).toFixed(1) }} kg)</span>
            </div>
            <div class="flex justify-between pt-2 border-t border-gray-200 dark:border-gray-700">
              <span class="text-gray-500 font-bold">Total a Confirmar:</span>
              <span class="font-black text-emerald-600 dark:text-emerald-400 text-base">{{ formatCurrency(activeNote.total_amount) }}</span>
            </div>
          </div>

          <UFormGroup label="Nome Completo de quem Recebe" required>
            <UInput
              v-model="signForm.signer_name"
              placeholder="Ex: António Mendes (Gerente de Talho)"
              icon="i-heroicons-user"
              size="lg"
              required
            />
          </UFormGroup>

          <!-- Canvas de Assinatura Digital -->
          <SignaturePad
            v-model="signForm.signature_data"
            label="Assinatura Digital (Dedo, Caneta ou Rato)"
          />

          <UFormGroup label="Notas de Recepção (Opcional)">
            <UInput v-model="signForm.notes" placeholder="Ex: Recebido conforme pesagem na balança" size="md" />
          </UFormGroup>

          <UAlert
            v-if="signError"
            color="red"
            variant="soft"
            icon="i-heroicons-exclamation-triangle"
            :title="signError"
          />

          <div class="flex justify-end gap-3 pt-3 border-t border-gray-100 dark:border-gray-800">
            <UButton type="button" color="gray" variant="ghost" @click="showSignModal = false">Cancelar</UButton>
            <UButton
              type="submit"
              color="emerald"
              size="lg"
              icon="i-heroicons-shield-check"
              :loading="isSigning"
              class="font-black rounded-xl shadow-lg shadow-emerald-500/20"
            >
              Confirmar e Assinar Guia
            </UButton>
          </div>
        </form>
      </UCard>
    </UModal>

    <!-- MODAL 3: Comprovativo Legal Assinado (Pronto a Imprimir / PDF) -->
    <UModal v-model="showReceiptModal" :ui="{ width: 'sm:max-w-xl' }">
      <UCard v-if="receiptNote" :ui="{ rounded: 'rounded-3xl' }">
        <template #header>
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-2.5">
              <div class="p-2 rounded-xl bg-emerald-100 dark:bg-emerald-950/50 text-emerald-600">
                <UIcon name="i-heroicons-shield-check" class="w-6 h-6" />
              </div>
              <div>
                <h3 class="text-lg font-black text-gray-900 dark:text-white">Comprovativo Legal de Entrega</h3>
                <p class="text-xs font-mono text-gray-500">{{ receiptNote.number }}</p>
              </div>
            </div>
            <UButton color="gray" variant="ghost" icon="i-heroicons-x-mark" @click="showReceiptModal = false" />
          </div>
        </template>

        <div class="space-y-5 text-sm">
          <div class="grid grid-cols-2 gap-4 p-4 rounded-2xl bg-gray-50 dark:bg-gray-800/50">
            <div>
              <p class="text-[10px] font-black uppercase text-gray-400">Fazenda Emissora</p>
              <p class="font-bold text-gray-900 dark:text-white">{{ tenant?.name || 'AgroTrack Fazenda' }}</p>
            </div>
            <div>
              <p class="text-[10px] font-black uppercase text-gray-400">Cliente Receptor</p>
              <p class="font-bold text-gray-900 dark:text-white">{{ receiptNote.client_name }}</p>
              <p v-if="receiptNote.client_nif" class="text-xs text-gray-500">NIF: {{ receiptNote.client_nif }}</p>
            </div>
            <div>
              <p class="text-[10px] font-black uppercase text-gray-400">Data de Emissão</p>
              <p class="font-semibold">{{ formatDateTime(receiptNote.issue_date) }}</p>
            </div>
            <div>
              <p class="text-[10px] font-black uppercase text-gray-400">Assinado em</p>
              <p class="font-semibold text-emerald-600 dark:text-emerald-400">
                {{ receiptNote.signed_at ? formatDateTime(receiptNote.signed_at) : '--' }}
              </p>
            </div>
          </div>

          <!-- Tabela de Itens -->
          <div class="overflow-hidden rounded-2xl border border-gray-200 dark:border-gray-800">
            <table class="w-full text-left text-xs">
              <thead class="bg-gray-50 dark:bg-gray-800/80 text-gray-500 uppercase font-black">
                <tr>
                  <th class="px-4 py-2.5">Brinco / Item</th>
                  <th class="px-4 py-2.5 text-right">Peso</th>
                  <th class="px-4 py-2.5 text-right">Preço/kg</th>
                  <th class="px-4 py-2.5 text-right">Subtotal</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-gray-100 dark:divide-gray-800">
                <tr v-for="(it, idx) in receiptNote.items" :key="idx">
                  <td class="px-4 py-2.5 font-bold">{{ it.animal_tag }}</td>
                  <td class="px-4 py-2.5 text-right">{{ Number(it.sale_weight).toFixed(1) }} kg</td>
                  <td class="px-4 py-2.5 text-right">{{ formatCurrency(it.price_per_kg) }}</td>
                  <td class="px-4 py-2.5 text-right font-bold">{{ formatCurrency(it.total_price) }}</td>
                </tr>
              </tbody>
              <tfoot class="bg-emerald-50/70 dark:bg-emerald-950/30 font-black">
                <tr>
                  <td class="px-4 py-3">TOTAL</td>
                  <td class="px-4 py-3 text-right">{{ Number(receiptNote.total_weight).toFixed(1) }} kg</td>
                  <td class="px-4 py-3" />
                  <td class="px-4 py-3 text-right text-emerald-700 dark:text-emerald-400">
                    {{ formatCurrency(receiptNote.total_amount) }}
                  </td>
                </tr>
              </tfoot>
            </table>
          </div>

          <!-- Bloco de Assinatura -->
          <div class="p-4 rounded-2xl border border-emerald-200 dark:border-emerald-900/50 bg-white dark:bg-gray-950 text-center space-y-2">
            <p class="text-[10px] font-black uppercase tracking-widest text-gray-400">Assinatura Digital Validada</p>
            <img
              v-if="receiptNote.signature_data"
              :src="receiptNote.signature_data"
              alt="Assinatura digital"
              class="h-28 mx-auto object-contain bg-white rounded-xl p-2"
            />
            <p class="font-bold text-gray-900 dark:text-white">{{ receiptNote.signer_name }}</p>
            <p class="text-[10px] font-mono text-gray-400">UUID: {{ receiptNote.client_uuid }}</p>
          </div>
        </div>

        <template #footer>
          <div class="flex justify-end gap-3">
            <UButton color="gray" variant="ghost" @click="showReceiptModal = false">Fechar</UButton>
            <UButton color="primary" icon="i-heroicons-printer" class="font-bold rounded-xl" @click="printReceipt">
              Imprimir / Guardar PDF
            </UButton>
          </div>
        </template>
      </UCard>
    </UModal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import SignaturePad from '~/components/SignaturePad.vue'
import { useDeliveries } from '~/modules/sales/composables/useDeliveries'
import { useAnimals } from '~/modules/animals/composables/useAnimals'
import { useAuth } from '~/composables/useAuth'
import type { DeliveryNote, DeliveryNoteItem, Animal } from '~/shared/composables/useDatabase'

const {
  deliveries,
  isSyncing,
  signedCount,
  unsignedCount,
  loadLocalDeliveries,
  syncWithServer,
  createDelivery,
  signDelivery,
  deleteDelivery,
} = useDeliveries()

const { animals, loadLocalAnimals } = useAnimals()
const { tenant } = useAuth()

const activeFilter = ref<'all' | 'pending' | 'signed'>('all')
const searchQuery = ref('')

const filterTabs = [
  { label: 'Todas', value: 'all' as const },
  { label: 'Pendentes', value: 'pending' as const },
  { label: 'Assinadas', value: 'signed' as const },
]

const filteredDeliveries = computed(() => {
  return deliveries.value.filter(note => {
    if (activeFilter.value === 'pending' && note.is_signed) return false
    if (activeFilter.value === 'signed' && !note.is_signed) return false
    if (searchQuery.value.trim()) {
      const q = searchQuery.value.toLowerCase()
      return (
        note.number.toLowerCase().includes(q) ||
        note.client_name.toLowerCase().includes(q) ||
        (note.destination || '').toLowerCase().includes(q)
      )
    }
    return true
  })
})

const totalVolumeAmount = computed(() =>
  deliveries.value.reduce((acc, n) => acc + Number(n.total_amount || 0), 0),
)
const totalVolumeWeight = computed(() =>
  deliveries.value.reduce((acc, n) => acc + Number(n.total_weight || 0), 0),
)

// ── Create Modal ─────────────────────────────────────────────
const showCreateModal = ref(false)
const createForm = reactive({
  client_name: '',
  client_nif: '',
  client_phone: '',
  destination: '',
  notes: '',
  items: [
    { animal_uuid: null as string | null, animal_tag: '', sale_weight: 420, price_per_kg: 4000, total_price: 0 },
  ] as DeliveryNoteItem[],
})

const openCreateModal = () => {
  createForm.client_name = ''
  createForm.client_nif = ''
  createForm.client_phone = ''
  createForm.destination = ''
  createForm.notes = ''
  createForm.items = [
    { animal_uuid: null, animal_tag: '', sale_weight: 420, price_per_kg: 4000, total_price: 0 },
  ]
  showCreateModal.value = true
}

const addItemRow = () => {
  createForm.items.push({
    animal_uuid: null,
    animal_tag: '',
    sale_weight: 400,
    price_per_kg: 4000,
    total_price: 0,
  })
}

const removeItemRow = (index: number) => {
  createForm.items.splice(index, 1)
}

const selectAnimalForRow = (index: number, animal: Animal) => {
  if (!animal) return
  createForm.items[index].animal_uuid = animal.client_uuid
  createForm.items[index].animal_tag = animal.tag_number
  if (animal.birth_weight && !createForm.items[index].sale_weight) {
    createForm.items[index].sale_weight = Number(animal.birth_weight)
  }
}

const createTotalWeight = computed(() =>
  createForm.items.reduce((acc, it) => acc + Number(it.sale_weight || 0), 0),
)
const createTotalAmount = computed(() =>
  createForm.items.reduce(
    (acc, it) => acc + Number(it.sale_weight || 0) * Number(it.price_per_kg || 0),
    0,
  ),
)

const handleCreateDelivery = async () => {
  const validItems = createForm.items.filter(it => it.animal_tag.trim() && Number(it.sale_weight) > 0)
  if (!createForm.client_name.trim() || validItems.length === 0) return

  await createDelivery({
    client_name: createForm.client_name,
    client_nif: createForm.client_nif,
    client_phone: createForm.client_phone,
    destination: createForm.destination,
    notes: createForm.notes,
    items: validItems,
  })
  showCreateModal.value = false
}

// ── Sign Modal ───────────────────────────────────────────────
const showSignModal = ref(false)
const activeNote = ref<DeliveryNote | null>(null)
const isSigning = ref(false)
const signError = ref('')
const signForm = reactive({
  signer_name: '',
  signature_data: '',
  notes: '',
})

const openSignModal = (note: DeliveryNote) => {
  activeNote.value = note
  signForm.signer_name = ''
  signForm.signature_data = ''
  signForm.notes = note.notes || ''
  signError.value = ''
  showSignModal.value = true
}

const handleConfirmSignature = async () => {
  signError.value = ''
  if (!activeNote.value) return
  if (!signForm.signer_name.trim()) {
    signError.value = 'Por favor indique o nome do receptor.'
    return
  }
  if (!signForm.signature_data) {
    signError.value = 'Por favor desenhe a assinatura digital no campo acima.'
    return
  }

  isSigning.value = true
  try {
    await signDelivery(
      activeNote.value.client_uuid,
      signForm.signer_name,
      signForm.signature_data,
      signForm.notes,
    )
    showSignModal.value = false
  } finally {
    isSigning.value = false
  }
}

// ── Receipt Modal ────────────────────────────────────────────
const showReceiptModal = ref(false)
const receiptNote = ref<DeliveryNote | null>(null)

const openReceiptModal = (note: DeliveryNote) => {
  receiptNote.value = note
  showReceiptModal.value = true
}

const printReceipt = () => {
  if (typeof window !== 'undefined') {
    window.print()
  }
}

const handleDelete = async (client_uuid: string) => {
  if (confirm('Tem a certeza que deseja eliminar esta guia pendente?')) {
    await deleteDelivery(client_uuid)
  }
}

// ── Formatters ───────────────────────────────────────────────
const formatCurrency = (val: number) => {
  return new Intl.NumberFormat('pt-AO', {
    style: 'currency',
    currency: 'AOA',
    maximumFractionDigits: 0,
  }).format(Number(val || 0))
}

const formatDate = (iso: string) => {
  return new Date(iso).toLocaleDateString('pt-AO', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

const formatDateTime = (iso: string) => {
  return new Date(iso).toLocaleString('pt-AO', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

onMounted(async () => {
  await loadLocalAnimals()
  await loadLocalDeliveries()
  await syncWithServer()
})
</script>
