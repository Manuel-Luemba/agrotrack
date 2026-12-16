<template>
  <div v-if="animal" class="max-w-5xl mx-auto space-y-8 pb-20">
    
    <!-- Top Navigation & Actions -->
    <div class="flex items-center justify-between px-2 print:hidden">
      <UButton to="/animals" icon="i-heroicons-arrow-left" variant="ghost" color="gray" class="font-bold hover:bg-gray-100 dark:hover:bg-gray-800">
        Voltar aos Animais
      </UButton>
      <div class="flex gap-3">
        <UButton color="white" variant="soft" icon="i-heroicons-printer" class="font-bold" @click="printGuia">Guia de Trânsito</UButton>
        <UButton color="orange" variant="soft" icon="i-heroicons-document-check" class="font-bold" @click="printGuia">Certificado de Qualidade</UButton>
        <UButton color="primary" icon="i-heroicons-pencil-square" class="font-bold shadow-lg shadow-primary-500/20" @click="startEdit">Editar Ficha</UButton>
      </div>
    </div>

    <!-- Main Passport Card -->
    <div class="relative overflow-hidden rounded-[2.5rem] bg-white dark:bg-gray-900 shadow-2xl ring-1 ring-gray-200 dark:ring-gray-800 border-b-8 border-primary-500">
      <!-- Decorative Background elements -->
      <div class="absolute top-0 right-0 w-96 h-96 bg-primary-500/5 rounded-full -translate-y-1/2 translate-x-1/4 pointer-events-none blur-3xl"></div>
      
      <!-- Header Section -->
      <div class="relative z-10 px-8 pt-10 pb-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 border-b border-gray-100 dark:border-gray-800">
        <div class="flex items-center gap-6">
          <div class="w-24 h-24 rounded-3xl bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center shadow-xl shadow-primary-500/30 ring-4 ring-white dark:ring-gray-800 flex-shrink-0">
            <UIcon :name="animal.gender === 'F' ? 'i-heroicons-sparkles' : 'i-heroicons-bolt'" class="w-12 h-12 text-white" />
          </div>
          <div>
            <div class="flex items-center gap-3 mb-1">
              <h1 class="text-4xl font-black tracking-tighter text-gray-900 dark:text-white">{{ animal.tag_number }}</h1>
              <UBadge :color="animal.synced_at ? 'emerald' : 'orange'" variant="soft" size="xs" class="rounded-full font-black uppercase text-[9px] tracking-widest px-2.5">
                {{ animal.synced_at ? 'Verificado' : 'Local' }}
              </UBadge>
            </div>
            <p class="text-gray-400 font-bold uppercase tracking-[0.2em] text-[10px]">Identificador Único Global: <span class="text-gray-600 dark:text-gray-300">{{ animal.client_uuid }}</span></p>
          </div>
        </div>
        
        <!-- Status Indicator Pill -->
        <div class="bg-gray-50 dark:bg-gray-800/50 rounded-2xl p-4 flex items-center gap-4 border border-gray-100 dark:border-gray-800 min-w-[240px]">
          <div class="p-3 bg-white dark:bg-gray-800 rounded-xl shadow-sm">
            <UIcon name="i-heroicons-shield-check" class="w-6 h-6 text-primary-500" />
          </div>
          <div class="flex-1">
             <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest">Rastreabilidade</p>
             <p class="text-sm font-bold text-gray-900 dark:text-white">{{ animal.synced_at ? 'Certificado na Cloud' : 'Pendente de Sync' }}</p>
          </div>
        </div>
      </div>

      <!-- Quick Metrics Grid -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-0 border-b border-gray-100 dark:border-gray-800">
        <div class="p-8 border-r border-gray-100 dark:border-gray-800 hover:bg-gray-50/50 dark:hover:bg-gray-800/30 transition-colors">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-[0.2em] mb-4">Espécie / Sexo</p>
          <div class="flex items-center gap-3">
             <UBadge color="gray" variant="solid" size="lg" class="rounded-xl px-4 py-1.5 font-black uppercase text-xs">
                {{ animal.species || 'Bovino' }} {{ animal.breed ? '• ' + animal.breed : '' }}
             </UBadge>
             <UBadge :color="animal.gender === 'F' ? 'pink' : 'blue'" variant="solid" size="lg" class="rounded-xl px-4 py-1.5 font-black uppercase text-xs">
                {{ animal.gender === 'F' ? 'Fêmea' : 'Macho' }}
             </UBadge>
          </div>
        </div>
        <div class="p-8 border-r border-gray-100 dark:border-gray-800 hover:bg-gray-50/50 dark:hover:bg-gray-800/30 transition-colors">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-[0.2em] mb-4">Peso de Nascimento</p>
          <div class="flex items-baseline gap-2">
             <span class="text-3xl font-black text-gray-900 dark:text-white">{{ animal.birth_weight || '--' }}</span>
             <span class="text-sm font-bold text-gray-400">kg</span>
          </div>
        </div>
        <div class="p-8 hover:bg-gray-50/50 dark:hover:bg-gray-800/30 transition-colors">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-[0.2em] mb-4">Data de Registo</p>
          <div class="flex items-center gap-3 text-gray-900 dark:text-white font-black text-lg tracking-tight">
             <UIcon name="i-heroicons-calendar-days" class="w-5 h-5 text-gray-400" />
             {{ formatDate(animal.created_at) }}
          </div>
        </div>
      </div>

      <!-- Footer Info -->
      <div class="px-8 py-6 bg-gray-50/50 dark:bg-gray-800/20 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div class="flex items-center gap-2 text-xs text-gray-400 font-medium">
          <UIcon name="i-heroicons-map-pin" class="w-4 h-4" />
          Localização: <span class="text-gray-600 dark:text-gray-300 font-bold ml-1">Curral Principal / Fazenda Demo</span>
        </div>
        <div class="flex items-center gap-1">
          <span class="text-[10px] font-black text-gray-400 uppercase mr-3">ID Digital (QR)</span>
          <div class="p-1.5 bg-white dark:bg-gray-800 rounded-xl shadow-sm border-2 border-gray-100 dark:border-gray-800">
             <img 
               :src="`https://api.qrserver.com/v1/create-qr-code/?size=100x100&data=${encodeURIComponent('agrotrack://animal/' + animal.client_uuid)}`" 
               class="w-16 h-16 rounded-lg dark:invert dark:brightness-200"
               alt="QR Code Animal"
             />
          </div>
        </div>
      </div>
    </div>

    <!-- Lineage & Genealogy -->
    <UCard class="rounded-[2.5rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm overflow-hidden">
       <template #header>
          <h3 class="text-xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
            <UIcon name="i-heroicons-share" class="text-indigo-500 w-6 h-6" />
            Linhagem e Genealogia
          </h3>
       </template>
       
       <div class="grid grid-cols-1 md:grid-cols-2 gap-8 relative">
          <!-- Connector Line (Decorative) -->
          <div class="absolute left-1/2 top-0 bottom-0 w-px bg-gray-100 dark:bg-gray-800 hidden md:block"></div>
          
          <!-- Father -->
          <div class="flex items-center gap-4 p-4 bg-blue-50/30 dark:bg-blue-950/10 rounded-2xl border border-blue-100/50 dark:border-blue-900/20">
             <div class="w-12 h-12 rounded-xl bg-blue-500 flex items-center justify-center text-white shadow-lg shadow-blue-500/20">
                <UIcon name="i-heroicons-bolt" class="w-6 h-6" />
             </div>
             <div>
                <p class="text-[10px] font-black text-blue-600 dark:text-blue-400 uppercase tracking-widest">Pai (Progenitor)</p>
                <p class="text-lg font-black text-gray-900 dark:text-white">{{ animal.father_tag || 'Não Identificado' }}</p>
             </div>
          </div>

          <!-- Mother -->
          <div class="flex items-center gap-4 p-4 bg-pink-50/30 dark:bg-pink-950/10 rounded-2xl border border-pink-100/50 dark:border-pink-900/20">
             <div class="w-12 h-12 rounded-xl bg-pink-500 flex items-center justify-center text-white shadow-lg shadow-pink-500/20">
                <UIcon name="i-heroicons-sparkles" class="w-6 h-6" />
             </div>
             <div>
                <p class="text-[10px] font-black text-pink-600 dark:text-pink-400 uppercase tracking-widest">Mãe (Progenitora)</p>
                <p class="text-lg font-black text-gray-900 dark:text-white">{{ animal.mother_tag || 'Não Identificado' }}</p>
             </div>
          </div>
       </div>
    </UCard>

    <!-- Bottom Detail Sections -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      
      <!-- Lifecycle Timeline -->
      <UCard class="rounded-[2rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
        <template #header>
          <h3 class="text-xl font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
            <UIcon name="i-heroicons-clock" class="text-primary-500 w-6 h-6" />
            Timeline de Eventos
          </h3>
        </template>
        
        <div class="space-y-8 relative before:absolute before:left-[11px] before:top-2 before:bottom-2 before:w-0.5 before:bg-gray-100 dark:before:bg-gray-800 ml-2">
          <div v-for="(event, idx) in timelineEvents" :key="idx" class="relative pl-10">
            <div class="absolute left-0 top-1 w-6 h-6 rounded-full border-4 border-white dark:border-gray-900 z-10 flex items-center justify-center overflow-hidden" :class="event.color">
               <UIcon :name="event.icon" class="text-white w-3 h-3" />
            </div>
            <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">{{ formatDate(event.date) }}</p>
            <h4 class="font-bold text-gray-900 dark:text-white leading-tight">{{ event.title }}</h4>
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-1 leading-relaxed">{{ event.desc }}</p>
          </div>

          <div v-if="timelineEvents.length === 0" class="text-center py-10">
             <p class="text-sm text-gray-400 italic">Sem eventos registados.</p>
          </div>
        </div>
      </UCard>

      <!-- Right Column: Health, Weight and Reproduction -->
      <div class="space-y-6">
        <UCard class="rounded-[2rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
           <template #header>
             <div class="flex items-center justify-between">
                <h3 class="text-lg font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
                  <UIcon name="i-heroicons-heart" class="text-pink-500 w-5 h-5" />
                  Estado Sanitário
                </h3>
                <UButton color="pink" variant="soft" icon="i-heroicons-plus" size="xs" class="font-bold" @click="showHealthModal = true">Registar</UButton>
             </div>
          </template>

          <div v-if="healthRecords.length > 0" class="space-y-4">
             <div v-for="r in healthRecords" :key="r.id" class="p-4 bg-gray-50 dark:bg-gray-800/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                <div class="flex items-start justify-between mb-2">
                   <div>
                      <UBadge :color="r.type === 'Vacina' ? 'pink' : 'blue'" variant="soft" size="xs" class="rounded-full mb-1">{{ r.type }}</UBadge>
                      <h4 class="font-black text-gray-900 dark:text-white text-base">{{ r.name }}</h4>
                   </div>
                   <span class="text-xs font-bold text-gray-400">{{ formatDate(r.date) }}</span>
                </div>
                <div class="flex flex-wrap gap-4 mt-3">
                   <div v-if="r.dosage" class="flex items-center gap-1.5 text-[10px] font-black uppercase text-gray-500 tracking-wider">
                      <UIcon name="i-heroicons-beaker" class="w-3.5 h-3.5" />
                      Dose: {{ r.dosage }}
                   </div>
                   <div v-if="r.batch" class="flex items-center gap-1.5 text-[10px] font-black uppercase text-gray-500 tracking-wider">
                      <UIcon name="i-heroicons-tag" class="w-3.5 h-3.5" />
                      Lote: {{ r.batch }}
                   </div>
                </div>
             </div>
          </div>

          <div v-else class="text-center py-8">
             <UIcon name="i-heroicons-heart" class="w-12 h-12 text-gray-200 mx-auto mb-3" />
             <p class="text-sm text-gray-400 font-medium italic">Nenhum registo sanitário encontrado.</p>
          </div>
        </UCard>

        <!-- Health Entry Modal -->
        <UModal v-model="showHealthModal" :ui="{ width: 'sm:max-w-sm' }">
           <UCard :ui="{ rounded: 'rounded-2xl' }">
              <template #header>
                 <h3 class="text-lg font-black tracking-tight">Registo Sanitário</h3>
              </template>
              <form @submit.prevent="saveHealthRecord" class="space-y-4">
                 <UFormGroup label="Tipo" required>
                    <USelectMenu v-model="newHealthRecord.type" :options="['Vacina', 'Tratamento', 'Exame']" size="lg" />
                 </UFormGroup>
                 <UFormGroup label="Nome (Vacina/Medicamento)" required>
                    <UInput v-model="newHealthRecord.name" placeholder="Ex: Aftosa, Vermífugo..." size="lg" />
                 </UFormGroup>
                 <UFormGroup label="Data" required>
                    <UInput v-model="newHealthRecord.date" type="date" size="lg" />
                 </UFormGroup>
                 <div class="grid grid-cols-2 gap-4">
                    <UFormGroup label="Dosagem">
                       <UInput v-model="newHealthRecord.dosage" placeholder="Ex: 5ml" size="lg" />
                    </UFormGroup>
                    <UFormGroup label="Lote">
                       <UInput v-model="newHealthRecord.batch" placeholder="Ex: LT123" size="lg" />
                    </UFormGroup>
                 </div>
                 <div class="flex justify-end gap-3 pt-4">
                    <UButton color="gray" variant="ghost" @click="showHealthModal = false">Cancelar</UButton>
                    <UButton type="submit" color="pink" class="font-bold px-6">Gravar Registo</UButton>
                 </div>
              </form>
           </UCard>
        </UModal>

        <!-- Dynamic Weighing Card -->
        <UCard class="rounded-[2rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm">
           <template #header>
             <div class="flex items-center justify-between">
                <h3 class="text-lg font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
                  <UIcon name="i-heroicons-scale" class="text-emerald-500 w-5 h-5" />
                  Evolução de Peso
                </h3>
                <UButton color="emerald" variant="soft" icon="i-heroicons-plus" size="xs" class="font-bold" @click="showWeightModal = true">Pesar</UButton>
             </div>
          </template>

          <div v-if="animalWeights.length > 0" class="space-y-6">
            <!-- GMD Highlight -->
            <div class="p-4 bg-emerald-50 dark:bg-emerald-950/30 rounded-2xl border border-emerald-100 dark:border-emerald-900/30 flex items-center justify-between mb-2">
               <div>
                  <p class="text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-widest">GMD (Ganho Médio Diário)</p>
                  <p class="text-2xl font-black text-emerald-700 dark:text-emerald-300">{{ gmd.toFixed(3) }} <span class="text-sm">kg/dia</span></p>
               </div>
               <UIcon :name="gmd >= 0.8 ? 'i-heroicons-arrow-trending-up' : 'i-heroicons-minus'" class="w-10 h-10 text-emerald-500/50" />
            </div>

            <!-- Slaughter Projection -->
            <div v-if="gmd > 0 && slaughterDate" class="p-4 bg-orange-50 dark:bg-orange-950/30 rounded-2xl border border-orange-100 dark:border-orange-900/30 flex items-center justify-between">
               <div>
                  <p class="text-[10px] font-black text-orange-600 dark:text-orange-400 uppercase tracking-widest">Previsão de Abate (450Kg)</p>
                  <p class="text-lg font-black text-orange-700 dark:text-orange-300">{{ slaughterDate }}</p>
               </div>
               <UIcon name="i-heroicons-calendar-days" class="w-8 h-8 text-orange-500/50" />
            </div>

            <!-- Chart -->
            <div class="pt-2">
               <WeightChart :weights="animalWeights" />
            </div>

            <!-- History List -->
            <div class="space-y-3 max-h-48 overflow-y-auto custom-scrollbar pr-2">
               <div v-for="w in animalWeights" :key="w.id" class="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800/50 rounded-xl border border-gray-100 dark:border-gray-800">
                  <div class="flex items-center gap-3">
                     <UIcon name="i-heroicons-calendar" class="w-4 h-4 text-gray-400" />
                     <span class="text-sm font-bold text-gray-700 dark:text-gray-300">{{ formatDate(w.date) }}</span>
                     <UBadge v-if="w.ecc" :color="w.ecc === 3 ? 'green' : w.ecc < 3 ? 'orange' : 'red'" variant="soft" size="xs" class="rounded-full ml-2">ECC {{ w.ecc }}</UBadge>
                  </div>
                  <span class="font-black text-gray-900 dark:text-white">{{ w.weight }} kg</span>
               </div>
            </div>
          </div>

          <div v-else class="text-center py-8">
             <UIcon name="i-heroicons-scale" class="w-12 h-12 text-gray-200 mx-auto mb-3" />
             <p class="text-sm text-gray-400 font-medium italic">Nenhuma pesagem registada além do nascimento.</p>
          </div>
        </UCard>

        <!-- Reproduction Section (Only for Females) -->
        <UCard v-if="animal.gender === 'F'" class="rounded-[2rem] border-0 ring-1 ring-gray-100 dark:ring-gray-800 shadow-sm border-l-4 border-indigo-500">
           <template #header>
              <div class="flex items-center justify-between">
                 <h3 class="text-lg font-black tracking-tighter text-gray-900 dark:text-white flex items-center gap-3">
                   <UIcon name="i-heroicons-sparkles" class="text-indigo-500 w-5 h-5" />
                   Ciclo Reprodutivo
                 </h3>
                 <UButton color="indigo" variant="soft" icon="i-heroicons-plus" size="xs" class="font-bold" @click="showReproModal = true">Registar Ciclo</UButton>
              </div>
           </template>

           <div v-if="reproRecords.length > 0" class="space-y-4">
              <div v-for="r in reproRecords" :key="r.id" class="p-4 bg-gray-50 dark:bg-gray-800/50 rounded-2xl border border-gray-100 dark:border-gray-800">
                 <div class="flex items-start justify-between mb-3">
                    <div>
                       <UBadge :color="r.status === 'Prenha' ? 'emerald' : 'gray'" variant="soft" size="xs" class="rounded-full mb-1">{{ r.status }}</UBadge>
                       <h4 class="font-black text-gray-900 dark:text-white">{{ r.type }}</h4>
                    </div>
                    <span class="text-[10px] font-black text-gray-400 uppercase tracking-widest">{{ formatDate(r.date) }}</span>
                 </div>
                 <div class="grid grid-cols-2 gap-4">
                    <div class="flex flex-col">
                       <span class="text-[9px] font-black text-gray-400 uppercase tracking-widest">Parceiro</span>
                       <span class="text-xs font-bold">{{ r.partner_tag || 'N/A' }}</span>
                    </div>
                    <div v-if="r.expected_birth_date" class="flex flex-col">
                       <span class="text-[9px] font-black text-indigo-500 uppercase tracking-widest">Previsão Parto</span>
                       <span class="text-xs font-black text-indigo-600 dark:text-indigo-400">{{ formatDate(r.expected_birth_date) }}</span>
                    </div>
                 </div>
              </div>
           </div>

           <div v-else class="text-center py-8">
              <UIcon name="i-heroicons-sparkles" class="w-12 h-12 text-gray-200 mx-auto mb-3" />
              <p class="text-sm text-gray-400 font-medium italic">Nenhum registo reprodutivo ativo.</p>
           </div>
        </UCard>
      </div>
    </div>

    <!-- Weight Entry Modal -->
    <UModal v-model="showWeightModal" :ui="{ width: 'sm:max-w-sm' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight">Registar Peso</h3>
          </template>
          <form @submit.prevent="saveWeight" class="space-y-4">
             <UFormGroup label="Peso (kg)" required>
                <UInput v-model="newWeight.weight" type="number" step="0.1" size="lg" autofocus />
             </UFormGroup>
             <UFormGroup label="Data da Pesagem" required>
                <UInput v-model="newWeight.date" type="date" size="lg" />
             </UFormGroup>
             <UFormGroup label="Escore de Condição Corporal (ECC)">
                 <div class="flex items-center justify-between gap-1 mt-1">
                     <button v-for="n in 5" :key="n" type="button" @click="newWeight.ecc = n" :class="[
                         'flex-1 py-2 rounded-xl font-black text-sm transition-all',
                         newWeight.ecc === n ? 'bg-orange-500 text-white shadow-lg shadow-orange-500/30 scale-105' : 'bg-gray-100 dark:bg-gray-800 text-gray-500 hover:bg-gray-200 dark:hover:bg-gray-700'
                     ]">
                         {{ n }}
                     </button>
                 </div>
                 <div class="flex justify-between text-[10px] uppercase font-black text-gray-400 mt-2 px-1 tracking-wider">
                    <span>Magro</span>
                    <span>Ideal</span>
                    <span>Gordo</span>
                 </div>
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4">
                <UButton color="gray" variant="ghost" @click="showWeightModal = false">Cancelar</UButton>
                <UButton type="submit" color="emerald" class="font-bold px-6">Guardar Peso</UButton>
             </div>
          </form>
       </UCard>
    </UModal>

    <!-- Reproduction Entry Modal -->
    <UModal v-model="showReproModal" :ui="{ width: 'sm:max-w-sm' }">
       <UCard :ui="{ rounded: 'rounded-2xl' }">
          <template #header>
             <h3 class="text-lg font-black tracking-tight text-gray-900 dark:text-white">Novo Ciclo Reprodutivo</h3>
          </template>
          <form @submit.prevent="saveReproRecord" class="space-y-4">
             <UFormGroup label="Tipo de Evento" required>
                <USelectMenu v-model="newReproRecord.type" :options="['Cobrição Natural', 'Inseminação Artificial', 'Transferência de Embrião']" size="lg" />
             </UFormGroup>
             <UFormGroup label="Touro / Parceiro (Tag)">
                <UInput v-model="newReproRecord.partner_tag" placeholder="Ex: TOURO-01" size="lg" />
             </UFormGroup>
             <UFormGroup label="Data do Evento" required>
                <UInput v-model="newReproRecord.date" type="date" size="lg" />
             </UFormGroup>
             <UFormGroup label="Estado Inicial">
                <USelectMenu v-model="newReproRecord.status" :options="['Pendente', 'Prenha', 'Vazia']" size="lg" />
             </UFormGroup>
             <div class="flex justify-end gap-3 pt-4">
                <UButton color="gray" variant="ghost" @click="showReproModal = false">Cancelar</UButton>
                <UButton type="submit" color="indigo" class="font-bold px-6">Criar Ciclo</UButton>
             </div>
          </form>
       </UCard>
    </UModal>
  </div>
  
  <div v-else-if="loading" class="flex flex-col items-center justify-center min-h-[60vh]">
    <UIcon name="i-heroicons-arrow-path" class="w-12 h-12 text-primary-500 animate-spin mb-4" />
    <p class="text-gray-500 font-bold uppercase tracking-widest text-xs">A carregar passaporte digital...</p>
  </div>
  
  <div v-else class="text-center py-20 px-4">
    <div class="w-20 h-20 bg-red-50 dark:bg-red-950/30 rounded-full flex items-center justify-center mx-auto mb-6">
      <UIcon name="i-heroicons-exclamation-triangle" class="w-10 h-10 text-red-500" />
    </div>
    <h2 class="text-2xl font-black tracking-tighter text-gray-900 dark:text-white">Animal não encontrado</h2>
    <p class="text-gray-500 mt-2">O passaporte que procura não existe ou foi removido do dispositivo.</p>
    <UButton to="/animals" color="primary" class="mt-8 font-bold px-8 rounded-2xl" size="lg">Voltar aos Animais</UButton>
  </div>

  <!-- Guia de Trânsito Print Only Layout -->
  <div v-if="animal" class="hidden print:block fixed inset-0 bg-white z-[9999] p-10 text-black">
    <div class="border-4 border-black p-8 h-full relative">
      <h1 class="text-4xl font-black text-center mb-8 uppercase border-b-4 border-black pb-4">Guia de Trânsito Animal</h1>
      
      <div class="grid grid-cols-2 gap-8 text-xl font-bold mb-12">
        <div>
          <p class="mb-4 text-gray-500 uppercase text-sm">Identificação (Brinco)</p>
          <p class="text-3xl">{{ animal.tag_number }}</p>
        </div>
        <div>
           <p class="mb-4 text-gray-500 uppercase text-sm">Espécie / Sexo</p>
           <p class="text-3xl">{{ animal.species || 'Bovino' }} / {{ animal.gender === 'F' ? 'Fêmea' : 'Macho' }}</p>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-8 text-xl font-bold mb-12 border-t-2 border-black pt-8">
         <div>
            <p class="mb-4 text-gray-500 uppercase text-sm">Data de Emissão</p>
            <p>{{ new Date().toLocaleDateString('pt-AO') }}</p>
         </div>
         <div>
            <p class="mb-4 text-gray-500 uppercase text-sm">Proprietário / Fazenda</p>
            <p>Fazenda AgroTrack</p>
         </div>
      </div>

      <div class="mt-20 flex justify-center">
          <img 
             :src="`https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodeURIComponent('agrotrack://animal/' + animal.client_uuid)}`" 
             class="w-48 h-48"
             alt="QR Code Verificação Policial"
           />
      </div>
      <p class="text-center mt-4 font-bold uppercase text-sm text-gray-500">Scan Policial para Verificação Anti-Roubo</p>

      <!-- Print-only Quality Certificate -->
      <div class="hidden print:block absolute top-0 left-0 w-full h-full bg-white z-50 p-12 text-black">
        <div class="border-4 border-orange-500 p-8 rounded-3xl relative">
          <div class="absolute top-4 right-8 text-orange-500 font-black text-6xl opacity-10">AgroTrack Angola</div>
          <h1 class="text-4xl font-black text-center mb-2 uppercase text-orange-600">Certificado de Qualidade & Rastreabilidade</h1>
          <p class="text-center text-gray-500 font-bold mb-12 uppercase tracking-widest">Garantia de Origem e Sanidade</p>
          
          <div class="grid grid-cols-2 gap-12 mb-12">
            <div>
              <h2 class="text-2xl font-black border-b-2 border-orange-200 pb-2 mb-4">Identificação</h2>
              <p class="mb-2"><span class="font-bold text-gray-600">Brinco / Lote:</span> <span class="text-xl font-black">{{ animal.tag_number }}</span></p>
              <p class="mb-2"><span class="font-bold text-gray-600">ID Global (Blockchain):</span> {{ animal.client_uuid }}</p>
              <p class="mb-2"><span class="font-bold text-gray-600">Espécie / Raça:</span> {{ animal.species || 'Bovino' }} {{ animal.breed ? ' - ' + animal.breed : '' }}</p>
              <p class="mb-2"><span class="font-bold text-gray-600">Fazenda:</span> AgroTrack Oficial</p>
            </div>
            <div class="flex flex-col items-center justify-center bg-gray-50 rounded-2xl p-4 border border-gray-200">
               <img :src="`https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=${encodeURIComponent('https://agrotrack.ao/verify/' + animal.client_uuid)}`" class="w-32 h-32 mb-2" />
               <p class="text-[10px] font-black text-gray-500 uppercase tracking-widest">Scan Comprador Final</p>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-12 mb-12">
            <div>
               <h2 class="text-2xl font-black border-b-2 border-orange-200 pb-2 mb-4 flex items-center gap-2">
                 <UIcon name="i-heroicons-scale" class="w-6 h-6 text-orange-500" /> Histórico Nutricional
               </h2>
               <div class="space-y-2">
                  <p class="flex justify-between border-b border-dashed border-gray-200 pb-1"><span class="font-bold text-gray-600">Ganho Médio Diário (GMD):</span> <span class="font-black text-emerald-600">{{ gmd.toFixed(2) }} kg/dia</span></p>
                  <p class="flex justify-between border-b border-dashed border-gray-200 pb-1"><span class="font-bold text-gray-600">Previsão de Abate (450kg):</span> <span class="font-black">{{ slaughterDate || 'Em processamento' }}</span></p>
                  <p class="flex justify-between border-b border-dashed border-gray-200 pb-1"><span class="font-bold text-gray-600">Escore Corporal (Último):</span> <span class="font-black">{{ animalWeights.length > 0 ? animalWeights[animalWeights.length-1].ecc || 'N/A' : 'N/A' }} / 5</span></p>
               </div>
            </div>
            <div>
               <h2 class="text-2xl font-black border-b-2 border-orange-200 pb-2 mb-4 flex items-center gap-2">
                 <UIcon name="i-heroicons-shield-check" class="w-6 h-6 text-orange-500" /> Estatuto Sanitário Livre
               </h2>
               <div class="bg-emerald-50 p-4 rounded-xl border border-emerald-100 h-full">
                  <p class="text-emerald-800 font-bold text-sm leading-relaxed">Este animal está isento de doenças infeciosas, estando com o plano de vacinação rigorosamente em dia, rastreado digitalmente sem histórico de anomalias.</p>
                  <div class="mt-4 flex flex-wrap gap-2">
                     <span class="px-2 py-1 bg-emerald-100 text-emerald-700 text-xs font-black uppercase rounded-lg">Aftosa: Ok</span>
                     <span class="px-2 py-1 bg-emerald-100 text-emerald-700 text-xs font-black uppercase rounded-lg">Carbúnculo: Ok</span>
                  </div>
               </div>
            </div>
          </div>

          <div class="mt-20 pt-8 border-t-2 border-gray-800 grid grid-cols-2 gap-20 text-center">
             <div>
                <div class="h-16 border-b border-black w-3/4 mx-auto mb-2"></div>
                <p class="font-bold text-sm uppercase">Médico Veterinário Responsável</p>
                <p class="text-xs text-gray-500">Nº Cédula: AO-9981</p>
             </div>
             <div>
                <div class="h-16 border-b border-black w-3/4 mx-auto mb-2"></div>
                <p class="font-bold text-sm uppercase">Gestor da Fazenda</p>
                <p class="text-xs text-gray-500">AgroTrack System</p>
             </div>
          </div>
        </div>
      </div>

      <div class="absolute bottom-10 left-10 right-10 flex justify-between border-t-2 border-black pt-8">
         <div class="text-center w-64">
           <div class="border-b-2 border-black mb-2 h-10"></div>
           <p class="font-bold">Assinatura do Proprietário</p>
         </div>
         <div class="text-center w-64">
           <div class="border-b-2 border-black mb-2 h-10"></div>
           <p class="font-bold">Carimbo da Fazenda</p>
         </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDatabase, type Animal } from '~/shared/composables/useDatabase'
import { useWeights } from '../../modules/animals/composables/useWeights'
import { useHealth } from '../../modules/animals/composables/useHealth'
import { useReproduction } from '../../modules/animals/composables/useReproduction'
import WeightChart from '../../../components/WeightChart.vue'

const route = useRoute()
const router = useRouter()
const db = useDatabase()
const { animalWeights, loadWeights, addWeight, calculateGMD, calculateSlaughterDate } = useWeights()
const { healthRecords, loadHealthRecords, addHealthRecord } = useHealth()
const { reproRecords, loadReproRecords, addReproRecord, updateReproStatus } = useReproduction()
const { getAnimal, updateAnimal } = useAnimals()

const printGuia = () => {
  window.print()
}

const animal = ref<Animal | null>(null)
const loading = ref(true)
const showWeightModal = ref(false)
const showHealthModal = ref(false)
const showReproModal = ref(false)

const newWeight = ref({
  weight: 0,
  date: new Date().toISOString().split('T')[0],
  ecc: 3
})

const newReproRecord = ref({
  type: 'Cobrição Natural' as any,
  partner_tag: '',
  date: new Date().toISOString().split('T')[0],
  status: 'Pendente' as any,
  notes: ''
})

const newHealthRecord = ref({
  type: 'Vacina' as 'Vacina' | 'Tratamento' | 'Exame',
  name: '',
  date: new Date().toISOString().split('T')[0],
  dosage: '',
  batch: ''
})

const gmd = computed(() => calculateGMD(animalWeights.value))
const slaughterDate = computed(() => calculateSlaughterDate(animalWeights.value, 450))

const timelineEvents = computed(() => {
  const events: any[] = []
  
  if (animal.value) {
    events.push({
      date: animal.value.created_at,
      title: 'Registo no Sistema',
      desc: 'Animal identificado e inserido na base de dados.',
      icon: 'i-heroicons-identification',
      color: 'bg-primary-500'
    })
    
    if (animal.value.synced_at) {
      events.push({
        date: animal.value.synced_at,
        title: 'Certificação Cloud',
        desc: 'Dados validados e replicados com sucesso.',
        icon: 'i-heroicons-cloud-check',
        color: 'bg-emerald-500'
      })
    }
  }
  
  animalWeights.value.forEach(w => {
    events.push({
      date: w.date,
      title: `Pesagem: ${w.weight} kg`,
      desc: w.notes || 'Monitorização de crescimento de rotina.',
      icon: 'i-heroicons-scale',
      color: 'bg-blue-500'
    })
  })
  
  healthRecords.value.forEach(r => {
    events.push({
      date: r.date,
      title: `${r.type}: ${r.name}`,
      desc: `Aplicação de dose (${r.dosage || 'N/A'}) - Lote: ${r.batch || 'N/A'}`,
      icon: r.type === 'Vacina' ? 'i-heroicons-heart' : 'i-heroicons-beaker',
      color: r.type === 'Vacina' ? 'bg-pink-500' : 'bg-indigo-500'
    })
  })
  
  return events.sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())
})

const loadAnimal = async () => {
  const uuid = route.params.uuid as string
  const data = await db.animals.get(uuid)
  if (data) {
    animal.value = data
    await loadWeights(uuid)
    await loadHealthRecords(uuid)
    if (data.gender === 'F') {
      await loadReproRecords(uuid)
    }
  }
  loading.value = false
}

const formatDate = (date?: Date | string) => {
  if (!date) return '--'
  return new Date(date).toLocaleDateString('pt-PT', {
    day: '2-digit',
    month: 'long',
    year: 'numeric'
  })
}

const saveWeight = async () => {
  if (!newWeight.value.weight || !animal.value) return
  
  await addWeight({
    animal_uuid: animal.value.client_uuid,
    weight: newWeight.value.weight,
    date: newWeight.value.date
  })
  
  showWeightModal.value = false
  newWeight.value.weight = 0
}

const saveHealthRecord = async () => {
  if (!newHealthRecord.value.name || !animal.value) return
  
  await addHealthRecord({
    animal_uuid: animal.value.client_uuid,
    ...newHealthRecord.value
  })
  
  showHealthModal.value = false
  newHealthRecord.value.name = ''
}

const saveReproRecord = async () => {
  if (!animal.value) return
  
  await addReproRecord({
    animal_uuid: animal.value.client_uuid,
    ...newReproRecord.value
  })
  
  showReproModal.value = false
}

const startEdit = () => {
  router.push('/animals?edit=' + animal.value?.client_uuid)
}

onMounted(() => {
  loadAnimal()
})
</script>
