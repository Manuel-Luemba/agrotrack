<template>
  <div class="min-h-screen bg-gray-50 dark:bg-gray-900 font-sans transition-colors duration-200">
    
    <!-- Premium Top Navigation Bar -->
    <header class="sticky top-0 z-30 bg-white/80 dark:bg-gray-900/80 backdrop-blur-md border-b border-gray-200 dark:border-gray-800">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          
          <!-- Left: Logo & Nav -->
          <div class="flex items-center gap-8">
            <!-- Logo -->
            <div class="flex items-center gap-2.5 text-primary-600 dark:text-primary-500 font-bold text-xl tracking-tight cursor-pointer">
              <div class="p-1.5 bg-primary-500/10 rounded-xl ring-1 ring-primary-500/20">
                <UIcon name="i-heroicons-globe-alt" class="w-6 h-6 text-primary-600 dark:text-primary-400" />
              </div>
              <span>AgroTrack</span>
              <span class="text-[10px] font-extrabold px-1.5 py-0.5 rounded bg-gradient-to-r from-primary-500 to-primary-600 text-white tracking-wide shadow-sm">PRO</span>
            </div>

            <!-- Horizontal Nav Links -->
            <nav class="hidden md:flex items-center gap-1">
              <a href="#" class="px-3 py-2 text-sm font-medium rounded-md bg-gray-100 text-gray-900 dark:bg-gray-800 dark:text-white transition">
                Animais
              </a>
              <a href="#" class="px-3 py-2 text-sm font-medium rounded-md text-gray-600 hover:text-gray-900 dark:text-gray-400 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-800/50 transition">
                Sanidade
              </a>
              <a href="#" class="px-3 py-2 text-sm font-medium rounded-md text-gray-600 hover:text-gray-900 dark:text-gray-400 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-800/50 transition">
                Pesagens
              </a>
              <span class="h-4 w-px bg-gray-200 dark:bg-gray-700 mx-2"></span>
              <a href="#" class="px-3 py-2 text-sm font-medium rounded-md text-gray-600 hover:text-gray-900 dark:text-gray-400 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-800/50 transition inline-flex items-center gap-1.5">
                <UIcon name="i-heroicons-truck" class="w-4 h-4 text-gray-400" />
                Guias de Entrega
              </a>
            </nav>
          </div>

          <!-- Right: Search, Status & Profile -->
          <div class="flex items-center gap-4">
            <!-- Global Search -->
            <div class="hidden lg:block w-60">
              <UInput v-model="searchQuery" icon="i-heroicons-magnifying-glass" placeholder="Filtrar brinco..." size="sm" variant="none" class="bg-gray-100 dark:bg-gray-800/80 rounded-full" />
            </div>

            <!-- Sync Indicator -->
            <UBadge :color="pendingSyncCount > 0 ? 'orange' : 'emerald'" variant="subtle" size="sm" class="px-2.5 py-1 font-medium hidden sm:inline-flex">
              <UIcon :name="pendingSyncCount > 0 ? 'i-heroicons-arrow-path' : 'i-heroicons-check-circle'" :class="{ 'animate-spin': isSyncing }" class="w-4 h-4 mr-1.5" />
              {{ pendingSyncCount > 0 ? `${pendingSyncCount} Pendente` : 'Online' }}
            </UBadge>

            <!-- Divider -->
            <span class="h-5 w-px bg-gray-200 dark:bg-gray-800 hidden sm:block"></span>

            <!-- Profile -->
            <div class="flex items-center gap-3 pl-1 cursor-pointer group">
              <UAvatar src="https://i.pravatar.cc/150?u=a04258114e29026702d" size="sm" class="ring-2 ring-gray-100 dark:ring-gray-800 group-hover:ring-primary-500 transition-all" />
              <div class="hidden xl:block text-left">
                <p class="text-xs font-semibold text-gray-900 dark:text-white leading-tight">Jaime Silva</p>
                <p class="text-[10px] text-gray-500 leading-tight">Fazenda Demo</p>
              </div>
              <UIcon name="i-heroicons-chevron-down" class="w-3.5 h-3.5 text-gray-400 group-hover:text-gray-600 dark:group-hover:text-gray-300 transition hidden sm:block" />
            </div>
            
          </div>

        </div>
      </div>
    </header>

    <!-- Main Content Container -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      
      <!-- Action Banner & Page Header -->
      <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-8">
        <div>
          <h1 class="text-2xl font-bold tracking-tight text-gray-900 dark:text-white flex items-center gap-3">
            Gestão de Animais
            <UBadge color="primary" variant="soft" size="xs" class="rounded-full px-2 py-0.5 font-bold uppercase tracking-wider text-[10px]">Ativo</UBadge>
          </h1>
          <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">Sincronização em tempo real e modo offline garantido pelo armazenamento local.</p>
        </div>
        
        <div class="flex items-center gap-3 self-start md:self-auto">
          <UButton 
            :loading="isSyncing"
            @click="syncWithServer"
            color="white"
            variant="solid"
            icon="i-heroicons-arrow-path"
            size="md"
            class="shadow-sm hover:bg-gray-50 dark:hover:bg-gray-800 transition"
          >
            Sincronizar
          </UButton>
          
          <UButton 
            @click="openCreateModal"
            color="primary"
            icon="i-heroicons-plus"
            size="md"
            class="shadow-md shadow-primary-500/20 font-medium"
          >
            Novo Animal
          </UButton>
        </div>
      </div>

      <!-- Gorgeous KPI Grid -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        
        <!-- Primary KPI Card -->
        <UCard class="bg-gradient-to-br from-primary-500 via-primary-600 to-primary-700 border-0 ring-0 shadow-xl shadow-primary-500/20 overflow-hidden relative rounded-2xl">
          <div class="absolute right-0 top-0 translate-x-4 -translate-y-4 opacity-10 pointer-events-none">
            <UIcon name="i-heroicons-rectangle-group" class="w-48 h-48 text-white" />
          </div>
          <div class="relative z-10 text-white p-1">
            <div class="flex items-center justify-between">
              <p class="text-xs font-semibold text-primary-100 uppercase tracking-wider">Total Registado</p>
              <span class="p-1.5 bg-white/10 rounded-lg backdrop-blur-md">
                <UIcon name="i-heroicons-chart-pie" class="w-5 h-5 text-white" />
              </span>
            </div>
            <div class="mt-4 flex items-baseline gap-2">
              <ClientOnly>
                <h3 class="text-4xl font-extrabold tracking-tight">{{ animals.length }}</h3>
                <template #fallback>
                  <h3 class="text-4xl font-extrabold tracking-tight">...</h3>
                </template>
              </ClientOnly>
              <span class="text-xs text-primary-100 font-medium">animais</span>
            </div>
            <div class="mt-3 pt-3 border-t border-white/10 flex items-center justify-between text-[11px] text-primary-100">
              <span>Atualizado agora</span>
              <span class="font-semibold text-white">100% Auditado</span>
            </div>
          </div>
        </UCard>
        
        <!-- Offline Status Card -->
        <UCard :ui="{ ring: 'ring-1 ring-gray-200 dark:ring-gray-800' }" class="shadow-sm rounded-2xl bg-white dark:bg-gray-900/50 backdrop-blur-sm transition-all hover:shadow-md">
          <div class="p-1">
            <div class="flex items-center justify-between">
              <p class="text-xs font-semibold text-gray-400 dark:text-gray-500 uppercase tracking-wider">Fila de Espera (Local)</p>
              <span class="p-1.5 bg-orange-50 dark:bg-orange-950/50 rounded-lg">
                <UIcon name="i-heroicons-cloud-arrow-up" class="w-5 h-5 text-orange-500" />
              </span>
            </div>
            <div class="mt-4 flex items-baseline gap-2">
              <ClientOnly>
                <h3 class="text-4xl font-extrabold tracking-tight text-gray-900 dark:text-white">{{ pendingSyncCount }}</h3>
                <template #fallback>
                  <h3 class="text-4xl font-extrabold tracking-tight text-gray-900 dark:text-white">...</h3>
                </template>
              </ClientOnly>
              <span class="text-xs text-orange-500 font-semibold">pendentes</span>
            </div>
            <div class="mt-3 pt-3 border-t border-gray-100 dark:border-gray-800 flex items-center justify-between text-[11px] text-gray-500">
              <span class="flex items-center gap-1">
                <span class="w-1.5 h-1.5 rounded-full bg-orange-500 animate-pulse"></span>
                Sincronização automática
              </span>
              <span class="font-mono text-gray-400">IndexedDB</span>
            </div>
          </div>
        </UCard>

        <!-- Insights Card -->
        <UCard :ui="{ ring: 'ring-1 ring-gray-200 dark:ring-gray-800' }" class="shadow-sm rounded-2xl bg-white dark:bg-gray-900/50 backdrop-blur-sm transition-all hover:shadow-md">
          <div class="p-1">
            <div class="flex items-center justify-between">
              <p class="text-xs font-semibold text-gray-400 dark:text-gray-500 uppercase tracking-wider">Média de Pesos</p>
              <span class="p-1.5 bg-emerald-50 dark:bg-emerald-950/50 rounded-lg">
                <UIcon name="i-heroicons-scale" class="w-5 h-5 text-emerald-500" />
              </span>
            </div>
            <div class="mt-4 flex items-baseline gap-2">
              <ClientOnly>
                <h3 class="text-4xl font-extrabold tracking-tight text-gray-900 dark:text-white">{{ averageWeight }}</h3>
                <template #fallback>
                  <h3 class="text-4xl font-extrabold tracking-tight text-gray-900 dark:text-white">...</h3>
                </template>
              </ClientOnly>
              <span class="text-xs text-emerald-500 font-semibold">kg nac.</span>
            </div>
            <div class="mt-3 pt-3 border-t border-gray-100 dark:border-gray-800 flex items-center justify-between text-[11px] text-gray-500">
              <span>Saúde Genética</span>
              <span class="text-emerald-600 dark:text-emerald-400 font-semibold flex items-center gap-0.5">
                <UIcon name="i-heroicons-arrow-trending-up" class="w-3 h-3" />
                Excelente
              </span>
            </div>
          </div>
        </UCard>

      </div>

      <!-- Premium Data Table Container -->
      <div class="bg-white dark:bg-gray-900 rounded-2xl shadow-sm border border-gray-200 dark:border-gray-800 overflow-hidden transition-all">
        
        <!-- Table Toolbar -->
        <div class="p-5 border-b border-gray-200 dark:border-gray-800 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-gray-50/30 dark:bg-gray-900/30">
          <div>
            <h3 class="text-base font-bold text-gray-900 dark:text-white">Inventário Detalhado</h3>
            <p class="text-xs text-gray-500 mt-0.5">Listagem completa e rastreabilidade individual</p>
          </div>
          
          <div class="flex items-center gap-3">
            <UInput v-model="searchQuery" icon="i-heroicons-funnel" placeholder="Pesquisar brinco..." size="sm" class="w-full sm:w-56 block lg:hidden" />
            <span class="text-xs text-gray-400 dark:text-gray-600 hidden sm:inline-block font-mono">
              Listando {{ filteredAnimals.length }} cabeças
            </span>
          </div>
        </div>
        
        <!-- ClientOnly Table for Safe SSR -->
        <ClientOnly>
          <!-- Animals Table -->
          <UTable 
            v-model="selectedAnimals"
            :rows="filteredAnimals" 
            :columns="columns" 
            :loading="isSyncing"
            class="w-full"
            :ui="{ td: { padding: 'py-4 px-6' }, th: { padding: 'py-3 px-6' } }"
          >
            <template #header-checkbox="{ row }">
              <UCheckbox v-model="selectedAll" />
            </template>
            
            <!-- Brinco / Tag Number Column -->
            <template #tag_number-data="{ row }">
              <div class="flex items-center gap-3.5">
                <div class="relative flex-shrink-0">
                  <UAvatar :icon="row.qr_code_data ? 'i-heroicons-qr-code' : 'i-heroicons-hashtag'" size="md" :color="row.qr_code_data ? 'primary' : 'gray'" variant="soft" class="rounded-xl font-bold" />
                  <span v-if="!row.synced_at" class="absolute -top-1 -right-1 flex h-3 w-3">
                    <span :class="row._has_error ? 'bg-red-400' : 'bg-orange-400'" class="animate-ping absolute inline-flex h-full w-full rounded-full opacity-75"></span>
                    <span :class="row._has_error ? 'bg-red-500' : 'bg-orange-500'" class="relative inline-flex rounded-full h-3 w-3 border-2 border-white dark:border-gray-900"></span>
                  </span>
                </div>
                <NuxtLink :to="`/animals/${row.client_uuid}`" class="min-w-0 group/tag">
                  <div class="font-bold text-gray-900 dark:text-white text-sm tracking-tight truncate group-hover/tag:text-primary-600 transition-colors">{{ row.tag_number }}</div>
                  <div class="text-[11px] text-gray-400 font-mono truncate">UUID: {{ row.client_uuid.split('-')[0] }}</div>
                </NuxtLink>
              </div>
            </template>

            <!-- Espécie / Breed Column -->
            <template #species-data="{ row }">
              <div class="flex flex-col">
                <span class="font-bold text-gray-900 dark:text-white text-sm">{{ row.species }}</span>
                <span v-if="row.breed" class="text-[10px] text-gray-400 font-medium uppercase tracking-wider">{{ row.breed }}</span>
              </div>
            </template>

            <!-- Genética / Gender Column -->
            <template #gender-data="{ row }">
              <UBadge :color="row.gender === 'F' ? 'pink' : 'blue'" variant="subtle" size="sm" class="px-2.5 py-1 rounded-lg font-semibold">
                <UIcon :name="row.gender === 'F' ? 'i-heroicons-sparkles' : 'i-heroicons-bolt'" class="w-3.5 h-3.5 mr-1" />
                {{ row.gender === 'F' ? 'Fêmea' : 'Macho' }}
              </UBadge>
            </template>

            <!-- Status Column -->
            <template #status-data="{ row }">
               <div class="flex flex-col justify-center">
                 <div class="flex items-center gap-2">
                   <div class="p-1 rounded-full" :class="row.synced_at ? 'bg-emerald-50 dark:bg-emerald-950/50' : (row._has_error ? 'bg-red-50 dark:bg-red-950/50' : 'bg-orange-50 dark:bg-orange-950/50')">
                     <UIcon :name="row.synced_at ? 'i-heroicons-check-circle' : (row._has_error ? 'i-heroicons-exclamation-triangle' : (row._is_syncing ? 'i-heroicons-arrow-path' : 'i-heroicons-cloud-arrow-up'))" :class="[row.synced_at ? 'text-emerald-500' : (row._has_error ? 'text-red-500' : 'text-orange-500'), { 'animate-spin': row._is_syncing }]" class="w-4 h-4 block" />
                   </div>
                   <span class="text-xs font-bold tracking-wide" :class="row.synced_at ? 'text-emerald-600 dark:text-emerald-400' : (row._has_error ? 'text-red-600 dark:text-red-400' : 'text-orange-600 dark:text-orange-400')">
                     {{ row.synced_at ? 'Sincronizado' : (row._has_error ? 'Falha na Sincronização' : (row._is_syncing ? 'A Sincronizar...' : 'Fila Local')) }}
                   </span>
                 </div>
                 <p v-if="row._error_message" class="text-[10px] text-red-500 dark:text-red-400 mt-1 font-medium leading-tight max-w-xs line-clamp-2" :title="row._error_message">
                   {{ row._error_message }}
                 </p>
               </div>
            </template>
            
            <!-- Context Actions -->
            <template #actions-data="{ row }">
              <div class="flex items-center justify-end gap-1">
                <UButton @click="openQuickWeight(row)" color="emerald" variant="ghost" icon="i-heroicons-scale" size="xs" title="Pesagem Rápida" class="hover:bg-emerald-50 dark:hover:bg-emerald-950/30" />
                <UButton :to="`/animals/${row.client_uuid}`" color="primary" variant="ghost" icon="i-heroicons-eye" size="xs" title="Ver Passaporte" />
                <UButton v-if="!row.synced_at && row._has_error" @click="retrySyncAnimal(row.client_uuid)" color="red" variant="ghost" icon="i-heroicons-arrow-path" size="xs" title="Tentar Novamente" class="hover:bg-red-50 dark:hover:bg-red-950/30" />
                <UButton @click="startEdit(row)" color="gray" variant="ghost" icon="i-heroicons-pencil-square" size="xs" title="Editar" class="text-gray-400 hover:text-primary-600 dark:hover:text-primary-400" />
                <UButton @click="confirmDelete(row.client_uuid)" color="gray" variant="ghost" icon="i-heroicons-trash" size="xs" title="Remover" class="text-gray-400 hover:text-red-600 dark:hover:text-red-400" />
              </div>
            </template>

            <!-- Empty State Showcase -->
            <template #empty-state>
               <div class="py-20 flex flex-col items-center justify-center text-center px-4">
                 <div class="p-5 bg-primary-50 dark:bg-primary-950/30 rounded-full mb-4 ring-8 ring-primary-50/50 dark:ring-primary-950/10">
                   <UIcon name="i-heroicons-sparkles" class="w-10 h-10 text-primary-500" />
                 </div>
                 <h3 class="text-lg font-bold text-gray-900 dark:text-white">Os Animais estão Limpos</h3>
                 <p class="text-sm text-gray-500 dark:text-gray-400 mt-1 max-w-md">Não foram encontrados animais registados. Inicia a criação de registos locais e experimenta a robustez offline da plataforma.</p>
                 <UButton @click="openCreateModal" color="primary" size="lg" class="mt-6 font-semibold shadow-md shadow-primary-500/20" icon="i-heroicons-plus">
                   Adicionar Primeiro Animal
                 </UButton>
               </div>
            </template>

          </UTable>
          
          <template #fallback>
            <div class="py-16 text-center">
              <UIcon name="i-heroicons-arrow-path" class="w-8 h-8 text-primary-500 animate-spin mx-auto mb-3" />
              <p class="text-sm font-medium text-gray-400">A carregar registos imutáveis da Base de Dados...</p>
            </div>
          </template>
        </ClientOnly>

      </div>

    </main>

    <!-- Exquisite Creation Modal -->
    <UModal v-model="showCreateModal" prevent-close :ui="{ width: 'sm:max-w-md' }">
      <UCard :ui="{ ring: '', divide: 'divide-y divide-gray-100 dark:divide-gray-800', header: { padding: 'p-0' }, rounded: 'rounded-2xl' }">
        
        <!-- Modal Header -->
        <template #header>
          <div class="bg-gradient-to-br from-primary-600 via-primary-600 to-primary-700 px-6 py-6 text-white relative overflow-hidden rounded-t-2xl">
            <div class="absolute right-0 top-0 translate-x-2 -translate-y-2 opacity-10 pointer-events-none">
              <UIcon name="i-heroicons-identification" class="w-36 h-36" />
            </div>
            <div class="flex items-center justify-between relative z-10">
              <div>
                <h3 class="text-xl font-extrabold tracking-tight">{{ editingUuid ? 'Editar Passaporte' : 'Novo Passaporte' }}</h3>
                <p class="text-primary-100 text-xs mt-0.5 font-medium">Injeção direta via PWA Offline-First</p>
              </div>
              <UButton color="white" variant="ghost" icon="i-heroicons-x-mark" class="text-white hover:bg-white/10 rounded-full" @click="showCreateModal = false" />
            </div>
          </div>
        </template>

        <!-- Form Body (Wizard) -->
        <form @submit.prevent="submitAnimal" class="px-6 py-7 space-y-5 overflow-hidden">
          
          <!-- Progression Bar -->
          <div class="flex items-center gap-2 mb-6">
             <div v-for="s in 4" :key="s" class="flex-1 h-1.5 rounded-full transition-colors duration-300" :class="step >= s ? 'bg-primary-500' : 'bg-gray-100 dark:bg-gray-800'"></div>
          </div>

          <!-- Step 1: Identificação -->
          <div v-show="step === 1" class="animate-bounce-in">
            <UFormGroup label="Identificação do Brinco" required :ui="{ label: { font: 'font-bold text-sm uppercase tracking-wider text-gray-600 dark:text-gray-400' } }">
              <UInput v-model="formData.tag_number" placeholder="Ex: ANG-2026-001" icon="i-heroicons-qr-code" size="xl" autofocus class="font-black text-gray-900 text-lg">
                <template #trailing>
                  <UButton color="gray" variant="ghost" icon="i-heroicons-camera" :padded="false" @click="openScanner('tag_number')" />
                </template>
              </UInput>
            </UFormGroup>
            <p class="text-xs text-gray-500 mt-4 italic">Pode usar o leitor de QR no ecrã inicial para preenchimento rápido.</p>
          </div>

          <!-- Step 2: Espécie e Raça -->
          <div v-show="step === 2" class="animate-bounce-in">
            <UFormGroup label="Espécie do Animal" required :ui="{ label: { font: 'font-bold text-sm uppercase tracking-wider text-gray-600 dark:text-gray-400' } }">
              <USelectMenu 
                v-model="formData.species" 
                :options="allSpecies.map(s => s.name)"
                placeholder="Selecione a espécie..."
                size="xl"
                class="font-bold text-lg"
                @change="formData.breed = ''"
              >
                <template #leading>
                  <UIcon name="i-heroicons-tag" class="text-primary-500" />
                </template>
              </USelectMenu>
            </UFormGroup>
            <UFormGroup label="Raça (Opcional)" class="mt-6" :ui="{ label: { font: 'font-bold text-sm uppercase tracking-wider text-gray-600 dark:text-gray-400' } }">
              <USelectMenu 
                v-model="formData.breed" 
                :options="availableBreeds"
                placeholder="Ex: Angus, Nelore..." 
                icon="i-heroicons-sparkles" 
                size="xl" 
                class="font-bold text-lg"
                searchable
                creatable
              />
            </UFormGroup>
          </div>

          <!-- Step 3: Genética e Peso -->
          <div v-show="step === 3" class="animate-bounce-in">
            <UFormGroup label="Genética" required :ui="{ label: { font: 'font-bold text-sm uppercase tracking-wider text-gray-600 dark:text-gray-400' } }">
              <div class="flex gap-4 mt-2">
                <div 
                  @click="formData.gender = 'M'"
                  :class="formData.gender === 'M' ? 'ring-4 ring-blue-500 bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-400 font-bold scale-105' : 'ring-1 ring-gray-200 dark:ring-gray-700 bg-white dark:bg-gray-800 text-gray-500 font-medium hover:bg-gray-50 opacity-70'"
                  class="flex-1 cursor-pointer rounded-2xl py-6 flex flex-col items-center justify-center transition-all duration-200 shadow-sm"
                >
                  <UIcon name="i-heroicons-bolt" :class="formData.gender === 'M' ? 'text-blue-500' : 'text-gray-400'" class="w-10 h-10 mb-2" />
                  <span class="text-sm uppercase tracking-widest">Macho</span>
                </div>
                <div 
                  @click="formData.gender = 'F'"
                  :class="formData.gender === 'F' ? 'ring-4 ring-pink-500 bg-pink-50 dark:bg-pink-950/40 text-pink-700 dark:text-pink-400 font-bold scale-105' : 'ring-1 ring-gray-200 dark:ring-gray-700 bg-white dark:bg-gray-800 text-gray-500 font-medium hover:bg-gray-50 opacity-70'"
                  class="flex-1 cursor-pointer rounded-2xl py-6 flex flex-col items-center justify-center transition-all duration-200 shadow-sm"
                >
                  <UIcon name="i-heroicons-sparkles" :class="formData.gender === 'F' ? 'text-pink-500' : 'text-gray-400'" class="w-10 h-10 mb-2" />
                  <span class="text-sm uppercase tracking-widest">Fêmea</span>
                </div>
              </div>
            </UFormGroup>
            
            <UFormGroup label="Peso Inicial Registo" class="mt-8" :ui="{ label: { font: 'font-bold text-sm uppercase tracking-wider text-gray-600 dark:text-gray-400' } }">
              <UInput v-model="formData.birth_weight" type="number" step="0.1" placeholder="0.0" icon="i-heroicons-scale" size="xl" class="font-bold text-lg text-center">
                <template #trailing>
                  <span class="text-sm text-gray-400 font-bold pr-2">kg</span>
                </template>
              </UInput>
            </UFormGroup>
          </div>

          <!-- Step 4: Genealogia -->
          <div v-show="step === 4" class="animate-bounce-in">
             <p class="text-[12px] font-black text-gray-400 uppercase tracking-widest mb-6 text-center">Árvore Genealógica</p>
             <div class="space-y-6">
                <UFormGroup label="Brinco do Pai (Opcional)">
                   <UInput v-model="formData.father_tag" placeholder="Ex: TOURO-01" size="xl" icon="i-heroicons-bolt">
                      <template #trailing>
                        <UButton color="gray" variant="ghost" icon="i-heroicons-camera" :padded="false" @click="openScanner('father_tag')" />
                      </template>
                   </UInput>
                </UFormGroup>
                <UFormGroup label="Brinco da Mãe (Opcional)">
                   <UInput v-model="formData.mother_tag" placeholder="Ex: VACA-99" size="xl" icon="i-heroicons-sparkles">
                      <template #trailing>
                        <UButton color="gray" variant="ghost" icon="i-heroicons-camera" :padded="false" @click="openScanner('mother_tag')" />
                      </template>
                   </UInput>
                </UFormGroup>
             </div>
          </div>

          <!-- Wizard Actions Footer -->
          <div class="pt-6 flex justify-between items-center border-t border-gray-100 dark:border-gray-800 mt-8">
            <UButton v-if="step > 1" color="gray" variant="ghost" size="lg" @click="step--" icon="i-heroicons-arrow-left">Anterior</UButton>
            <UButton v-else color="gray" variant="ghost" size="lg" @click="showCreateModal = false">Cancelar</UButton>
            
            <UButton v-if="step < 4" type="button" color="primary" size="lg" class="font-bold px-8 shadow-md shadow-primary-500/20" trailing-icon="i-heroicons-arrow-right" @click="nextStep">Seguinte</UButton>
            <UButton v-if="step === 4" type="button" @click="submitAnimal" color="primary" size="lg" icon="i-heroicons-check" class="font-bold px-8 shadow-lg shadow-primary-500/30 active:scale-95 transition-transform">{{ editingUuid ? 'Guardar Alterações' : 'Concluir Registo' }}</UButton>
          </div>

        </form>

      </UCard>
    </UModal>

    <!-- Quick Weight Modal -->
    <UModal v-model="showQuickWeightModal" :ui="{ width: 'sm:max-w-sm' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight flex items-center gap-2">
                <UIcon name="i-heroicons-scale" class="text-emerald-500" />
                Pesagem Rápida: {{ selectedAnimal?.tag_number }}
             </h3>
          </template>
          <form @submit.prevent="saveQuickWeight" class="space-y-4">
             <UFormGroup label="Peso Atual (kg)" required>
                <UInput v-model="quickWeight.weight" type="number" step="0.1" size="lg" autofocus />
             </UFormGroup>
             <UFormGroup label="Data da Pesagem">
                <UInput v-model="quickWeight.date" type="date" size="lg" />
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4">
                <UButton color="gray" variant="ghost" @click="showQuickWeightModal = false">Cancelar</UButton>
                <UButton type="submit" color="emerald" class="font-bold px-6">Registar Peso</UButton>
             </div>
          </form>
       </UCard>
    </UModal>

    <!-- Floating Batch Actions Bar -->
    <!-- Floating Batch Actions Bar -->
    <div v-if="selectedAnimals.length > 0" class="fixed bottom-8 left-1/2 -translate-x-1/2 z-50 animate-bounce-in">
       <div class="bg-gray-900 text-white rounded-[2rem] px-8 py-4 shadow-2xl flex items-center gap-8 border border-gray-800 backdrop-blur-md bg-opacity-95">
          <div class="flex flex-col items-start pr-6 border-r border-gray-700">
             <span class="text-[10px] font-black text-gray-500 uppercase tracking-widest mb-0.5">Gestão de Lote</span>
             <span class="text-lg font-black text-primary-400">{{ selectedAnimals.length }} Animais</span>
          </div>
          
          <div class="flex items-center gap-3">
             <UButton color="emerald" variant="solid" icon="i-heroicons-scale" size="md" class="rounded-xl font-bold" @click="showMassWeightModal = true">Pesar Lote</UButton>
             <UButton color="pink" variant="solid" icon="i-heroicons-heart" size="md" class="rounded-xl font-bold" @click="showMassHealthModal = true">Vacinar</UButton>
             <UButton color="indigo" variant="solid" icon="i-heroicons-map-pin" size="md" class="rounded-xl font-bold" @click="showMassMoveModal = true">Mudar Piquete</UButton>
          </div>

          <div class="flex items-center gap-2 ml-4 pl-4 border-l border-gray-700">
             <UButton color="gray" variant="ghost" icon="i-heroicons-x-mark" size="sm" class="hover:bg-gray-800" @click="selectedAnimals = []" />
          </div>
       </div>
    </div>

    <!-- Mass Weight Modal -->
    <UModal v-model="showMassWeightModal" :ui="{ width: 'sm:max-w-sm' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight">Pesagem em Lote</h3>
          </template>
          <div class="p-4 bg-emerald-50 dark:bg-emerald-900/20 rounded-xl mb-4">
             <p class="text-xs font-bold text-emerald-700 dark:text-emerald-400 italic">Será registado o mesmo peso para os {{ selectedAnimals.length }} animais selecionados.</p>
          </div>
          <form @submit.prevent="saveMassWeight" class="space-y-4">
             <UFormGroup label="Peso (kg)" required>
                <UInput v-model="massWeightValue" type="number" step="0.1" size="lg" />
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4">
                <UButton color="gray" variant="ghost" @click="showMassWeightModal = false">Cancelar</UButton>
                <UButton type="submit" color="emerald" class="font-bold px-6">Registar Lote</UButton>
             </div>
          </form>
       </UCard>
    </UModal>

    <!-- Mass Move Modal -->
    <UModal v-model="showMassMoveModal" :ui="{ width: 'sm:max-w-sm' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight">Movimentação de Lote</h3>
          </template>
          <form @submit.prevent="saveMassMove" class="space-y-4">
             <UFormGroup label="Novo Local (Piquete/Curral)" required>
                <USelectMenu v-model="massLocationValue" :options="locations.map(l => l.name)" placeholder="Selecione o piquete..." size="lg" />
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4">
                <UButton color="gray" variant="ghost" @click="showMassMoveModal = false">Cancelar</UButton>
                <UButton type="submit" color="indigo" class="font-bold px-6">Mover Animais</UButton>
             </div>
          </form>
       </UCard>
    </UModal>

    <!-- Mass Health Modal -->
    <UModal v-model="showMassHealthModal" :ui="{ width: 'sm:max-w-md' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight">Registo Sanitário em Lote</h3>
             <p class="text-xs text-gray-500 mt-1">{{ selectedAnimals.length }} animais selecionados</p>
          </template>
          <form @submit.prevent="saveMassHealth" class="space-y-4">
             <UFormGroup label="Tipo de Registo" required>
                <USelectMenu v-model="massHealthData.type" :options="['Vacina', 'Tratamento', 'Exame']" size="lg" />
             </UFormGroup>
             <UFormGroup label="Nome do Produto / Procedimento" required>
                <USelectMenu 
                  v-model="massHealthData.name" 
                  :options="inventoryItems" 
                  placeholder="Selecione um produto do stock..."
                  size="lg"
                  searchable
                  creatable
                />
             </UFormGroup>
             <UFormGroup label="Data" required>
                <UInput v-model="massHealthData.date" type="date" size="lg" />
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4 border-t border-gray-100 mt-6">
                <UButton color="gray" variant="ghost" @click="showMassHealthModal = false">Cancelar</UButton>
                <UButton type="submit" color="primary" class="font-bold px-6">Registar</UButton>
             </div>
          </form>
       </UCard>
    </UModal>

    <!-- QR Scanner Global -->
    <QRScanner v-if="isScanningQR" @scan="onQRScan" @close="isScanningQR = false" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useAnimals } from '../../modules/animals/composables/useAnimals'
import { useDatabase } from '~/shared/composables/useDatabase'
import { useWeights } from '../../modules/animals/composables/useWeights'
import { useHealth } from '../../modules/animals/composables/useHealth'
import { useLocations } from '../../modules/animals/composables/useLocations'
import { useInventory } from '../../modules/animals/composables/useInventory'

const { animals, isSyncing, loadLocalAnimals, syncWithServer, addAnimal, updateAnimal, deleteAnimal, retrySyncAnimal } = useAnimals()
const { addWeight } = useWeights()
const { locations, loadLocations } = useLocations()
const { inventory, loadInventory, consumeItem } = useInventory()

const selectedAnimals = ref<any[]>([])
const showCreateModal = ref(false)
const showQuickWeightModal = ref(false)
const showMassWeightModal = ref(false)
const showMassMoveModal = ref(false)
const showMassHealthModal = ref(false)

const step = ref(1)

// Lógica do QR Scanner
const isScanningQR = ref(false)
const scanTarget = ref<'tag_number' | 'father_tag' | 'mother_tag' | null>(null)

const openScanner = (target: 'tag_number' | 'father_tag' | 'mother_tag') => {
  scanTarget.value = target
  isScanningQR.value = true
}

const onQRScan = (code: string) => {
  if (scanTarget.value) {
    formData.value[scanTarget.value] = code
    useToast().add({ title: 'Código lido com sucesso!', description: code, color: 'emerald' })
  }
  isScanningQR.value = false
  scanTarget.value = null
}

const nextStep = () => {
  if (step.value === 1 && !formData.value.tag_number) {
    useToast().add({ title: 'Atenção', description: 'Por favor, introduza o número do brinco ou passaporte.', color: 'orange' })
    return
  }
  if (step.value === 2 && !formData.value.species) {
    useToast().add({ title: 'Atenção', description: 'Por favor, selecione a espécie do animal.', color: 'orange' })
    return
  }
  if (step.value < 4) step.value++
}

const massWeightValue = ref(0)
const massLocationValue = ref('')
const massHealthData = ref({
  type: 'Vacina' as any,
  name: '',
  date: new Date().toISOString().split('T')[0]
})

const selectedAnimal = ref<any>(null)
const quickWeight = ref({
  weight: 0,
  date: new Date().toISOString().split('T')[0]
})

const editingUuid = ref<string | null>(null)
const searchQuery = ref('')
const formData = ref({
  tag_number: '',
  species: '',
  breed: '',
  gender: 'M',
  birth_weight: null as number | null,
  father_tag: '',
  mother_tag: ''
})

const db = useDatabase()
const allSpecies = ref<any[]>([])
const allBreeds = ref<any[]>([])

const loadCatalog = async () => {
  let speciesList = await db.species.toArray()
  
  // Auto-seed para novos utilizadores / Offline
  if (speciesList.length === 0) {
    await db.species.bulkAdd([
      { name: 'Bovino' },
      { name: 'Ovino' },
      { name: 'Caprino' },
      { name: 'Suíno' },
      { name: 'Equino' }
    ])
    await db.breeds.bulkAdd([
      { name: 'Angus', species_name: 'Bovino' },
      { name: 'Nelore', species_name: 'Bovino' },
      { name: 'Dorper', species_name: 'Ovino' },
      { name: 'Boer', species_name: 'Caprino' },
      { name: 'Lusitano', species_name: 'Equino' }
    ])
    speciesList = await db.species.toArray()
  }

  allSpecies.value = speciesList
  allBreeds.value = await db.breeds.toArray()
  
  if (speciesList.length > 0 && !formData.value.species) {
    formData.value.species = speciesList[0].name
  }
}

const availableBreeds = computed(() => {
  return allBreeds.value
    .filter(b => b.species_name === formData.value.species)
    .map(b => b.name)
})

const pendingSyncCount = computed(() => {
  return animals.value.filter(a => !a.synced_at).length
})

const averageWeight = computed(() => {
  const withWeight = animals.value.filter(a => a.birth_weight && !isNaN(Number(a.birth_weight)))
  if (withWeight.length === 0) return '0.0'
  const sum = withWeight.reduce((acc, a) => acc + Number(a.birth_weight), 0)
  return (sum / withWeight.length).toFixed(1)
})

const columns = [
  { key: 'tag_number', label: 'Brinco / Passaporte' },
  { key: 'species', label: 'Espécie' },
  { key: 'gender', label: 'Genética' },
  { key: 'birth_weight', label: 'Peso Nasc.' },
  { key: 'status', label: 'Conectividade' },
  { key: 'actions', label: '' }
]

const filteredAnimals = computed(() => {
  let result = animals.value
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    result = result.filter(a => a.tag_number.toLowerCase().includes(q))
  }
  return result.map(a => ({
    ...a,
    raw_birth_weight: a.birth_weight,
    birth_weight: a.birth_weight ? `${a.birth_weight} kg` : '--',
  }))
})

const inventoryItems = computed(() => {
  return inventory.value
    .filter(i => ['Vacina', 'Medicamento'].includes(i.category))
    .map(i => i.name)
})

onMounted(async () => {
  await loadLocalAnimals()
  await loadCatalog()
  await loadLocations()
  await loadInventory()
  await syncWithServer()
})

const openCreateModal = () => {
  editingUuid.value = null
  step.value = 1
  formData.value.tag_number = ''
  formData.value.species = allSpecies.value[0]?.name || ''
  formData.value.breed = ''
  formData.value.gender = 'M'
  formData.value.birth_weight = null
  showCreateModal.value = true
}

const startEdit = (row: any) => {
  editingUuid.value = row.client_uuid
  step.value = 1
  formData.value.tag_number = row.tag_number
  formData.value.species = row.species || 'Bovino'
  formData.value.breed = row.breed || ''
  formData.value.gender = row.gender
  formData.value.birth_weight = row.raw_birth_weight || null
  showCreateModal.value = true
}

const confirmDelete = async (client_uuid: string) => {
  if (confirm('Tem a certeza que deseja remover este animal?')) {
    await deleteAnimal(client_uuid)
  }
}

const submitAnimal = async () => {
  if (!formData.value.tag_number) return
  
  if (editingUuid.value) {
    await updateAnimal(editingUuid.value, {
      tag_number: formData.value.tag_number,
      species: formData.value.species,
      breed: formData.value.breed,
      gender: formData.value.gender as 'M' | 'F',
      birth_weight: formData.value.birth_weight || undefined,
      father_tag: formData.value.father_tag || undefined,
      mother_tag: formData.value.mother_tag || undefined
    })
  } else {
    await addAnimal({
      tag_number: formData.value.tag_number,
      species: formData.value.species,
      breed: formData.value.breed,
      gender: formData.value.gender as 'M' | 'F',
      birth_weight: formData.value.birth_weight || undefined,
      father_tag: formData.value.father_tag || undefined,
      mother_tag: formData.value.mother_tag || undefined
    })
  }
  
  editingUuid.value = null
  step.value = 1
  formData.value.tag_number = ''
  formData.value.birth_weight = null
  formData.value.father_tag = ''
  formData.value.mother_tag = ''
  showCreateModal.value = false
}

const openQuickWeight = (row: any) => {
  selectedAnimal.value = row
  quickWeight.value.weight = 0
  quickWeight.value.date = new Date().toISOString().split('T')[0]
  showQuickWeightModal.value = true
}

const saveQuickWeight = async () => {
  if (!quickWeight.value.weight || !selectedAnimal.value) return
  
  await addWeight({
    animal_uuid: selectedAnimal.value.client_uuid,
    weight: quickWeight.value.weight,
    date: quickWeight.value.date
  })
  
  showQuickWeightModal.value = false
  useToast().add({ title: 'Peso registrado!', color: 'emerald' })
}

const saveMassWeight = async () => {
  if (!massWeightValue.value) return
  
  for (const animal of selectedAnimals.value) {
    await addWeight({
      animal_uuid: animal.client_uuid,
      weight: massWeightValue.value,
      date: new Date().toISOString().split('T')[0]
    })
  }
  
  showMassWeightModal.value = false
  selectedAnimals.value = []
  useToast().add({ title: `${selectedAnimals.value.length} pesos registrados!`, color: 'emerald' })
}

const saveMassMove = async () => {
  if (!massLocationValue.value) return
  
  for (const animal of selectedAnimals.value) {
    await updateAnimal(animal.client_uuid, {
      location: massLocationValue.value
    })
  }
  
  showMassMoveModal.value = false
  selectedAnimals.value = []
  useToast().add({ title: 'Lote movimentado!', color: 'indigo' })
}

const { addHealthRecord } = useHealth()
const saveMassHealth = async () => {
  if (!massHealthData.value.name) return
  
  // Tentar consumir do inventário
  const success = await consumeItem(massHealthData.value.name, selectedAnimals.value.length)
  if (!success) {
    useToast().add({ title: 'Stock Insuficiente', description: `Não há doses suficientes de ${massHealthData.value.name} no inventário para ${selectedAnimals.value.length} animais.`, color: 'red' })
    return
  }

  for (const animal of selectedAnimals.value) {
    await addHealthRecord({
      animal_uuid: animal.client_uuid,
      ...massHealthData.value
    })
  }
  
  showMassHealthModal.value = false
  const count = selectedAnimals.value.length
  selectedAnimals.value = []
  useToast().add({ title: 'Lote vacinado com sucesso!', description: `${count} doses de ${massHealthData.value.name} foram deduzidas do stock.`, color: 'pink' })
}
</script>
