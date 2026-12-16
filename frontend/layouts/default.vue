<template>
  <div class="min-h-screen bg-gray-50 dark:bg-black font-sans text-gray-900 dark:text-gray-100 flex overflow-hidden">
    <!-- Desktop Sidebar -->
    <aside class="hidden lg:flex w-72 flex-col bg-white dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800 shadow-xl z-30">
      <!-- Logo Section -->
      <div class="p-6 flex items-center gap-3 border-b border-gray-100 dark:border-gray-800 bg-gradient-to-r from-primary-500/5 to-transparent">
        <div class="p-2 bg-primary-500 rounded-xl shadow-lg shadow-primary-500/20">
          <UIcon name="i-heroicons-rectangle-group" class="w-6 h-6 text-white" />
        </div>
        <div class="flex flex-col">
          <span class="text-lg font-black tracking-tighter text-gray-900 dark:text-white uppercase">AgroTrack</span>
          <span class="text-[10px] font-bold text-primary-500 uppercase tracking-widest leading-none">Enterprise ERP</span>
        </div>
      </div>

      <!-- Navigation Links -->
      <nav class="flex-1 px-4 py-6 space-y-1 overflow-y-auto custom-scrollbar">
        <div v-for="item in menuItems" :key="item.label">
          <p v-if="item.header" class="px-3 mb-2 text-[10px] font-black text-gray-400 uppercase tracking-[0.2em] mt-6">{{ item.header }}</p>
          <ULink
            v-else
            :to="item.disabled ? undefined : item.to"
            class="group flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all duration-200 relative overflow-hidden"
            :class="[
              $route.path === item.to 
                ? 'bg-primary-50 dark:bg-primary-950/30 text-primary-600 dark:text-primary-400 font-bold shadow-sm' 
                : 'text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800/50 hover:text-gray-900 dark:hover:text-white font-medium',
              item.disabled ? 'opacity-40 cursor-not-allowed grayscale pointer-events-none' : ''
            ]"
          >
            <!-- Active Indicator Dot -->
            <div v-if="$route.path === item.to" class="absolute left-0 w-1 h-5 bg-primary-500 rounded-r-full"></div>
            
            <UIcon 
              :name="item.icon" 
              class="w-5 h-5 transition-transform group-hover:scale-110"
              :class="$route.path === item.to ? 'text-primary-500' : 'text-gray-400 group-hover:text-gray-600 dark:group-hover:text-gray-300'"
            />
            <span class="flex-1">{{ item.label }}</span>
            <UBadge v-if="item.badge" size="xs" variant="soft" color="primary" class="rounded-full text-[9px] font-black">{{ item.badge }}</UBadge>
            <UIcon v-if="item.disabled" name="i-heroicons-lock-closed" class="w-3.5 h-3.5 text-gray-400" />
          </ULink>
        </div>
      </nav>

      <!-- Bottom Profile/Sync Status -->
      <div class="p-4 border-t border-gray-100 dark:border-gray-800 bg-gray-50/50 dark:bg-gray-800/30">
        <div class="p-3 bg-white dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800 shadow-sm flex items-center gap-3">
          <div class="w-8 h-8 rounded-lg bg-primary-500/15 text-primary-600 dark:text-primary-400 flex items-center justify-center font-black text-xs">
            {{ userInitials }}
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-xs font-bold text-gray-900 dark:text-white truncate leading-none">
              {{ tenant?.name || 'Modo Offline Local' }}
            </p>
            <p class="text-[10px] text-gray-400 font-medium truncate mt-1">
              {{ user ? (user.first_name || user.username) : 'Sem conta cloud' }}
            </p>
          </div>
          <UButton
            v-if="isAuthenticated"
            color="gray"
            variant="ghost"
            icon="i-heroicons-arrow-right-on-rectangle"
            size="xs"
            title="Terminar sessão"
            class="rounded-lg hover:bg-red-50 hover:text-red-500 dark:hover:bg-red-950/30"
            @click="logout"
          />
          <UButton
            v-else
            to="/login"
            color="primary"
            variant="soft"
            size="xs"
            class="rounded-lg font-bold"
          >
            Entrar
          </UButton>
        </div>
      </div>
    </aside>

    <!-- Mobile Topbar -->
    <div class="lg:hidden fixed top-0 w-full bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 h-16 flex items-center justify-between px-4 z-40">
      <div class="flex items-center gap-2">
        <UIcon name="i-heroicons-rectangle-group" class="w-7 h-7 text-primary-500" />
        <span class="font-black text-gray-900 dark:text-white tracking-tighter">AGROTRACK</span>
      </div>
      <UButton color="gray" variant="ghost" icon="i-heroicons-bars-3-bottom-right" @click="mobileMenuOpen = true" />
    </div>

    <!-- Main Content Area -->
    <div class="flex-1 flex flex-col min-w-0 lg:ml-0 overflow-hidden relative">
      <!-- Page Header with Search and Actions (Shared across pages) -->
      <header class="hidden lg:flex h-16 items-center justify-between px-8 bg-white/60 dark:bg-gray-900/60 backdrop-blur-md border-b border-gray-200 dark:border-gray-800 z-20 sticky top-0">
        <div class="flex items-center gap-4 flex-1">
          <UInput 
            icon="i-heroicons-magnifying-glass" 
            placeholder="Procurar em toda a plataforma..." 
            size="sm" 
            class="w-80" 
            :ui="{ rounded: 'rounded-full', color: { gray: { outline: 'bg-gray-100 dark:bg-gray-800/50 border-0 focus:ring-1 focus:ring-primary-500 transition-all' } } }"
          />
        </div>
        
        <div class="flex items-center gap-3">
          <UDropdown :items="[
            [{ label: 'Português', click: () => setLanguage('PT') }],
            [{ label: 'Umbundo', click: () => setLanguage('UMBUNDO') }],
            [{ label: 'Nyaneka', click: () => setLanguage('NYANEKA') }]
          ]" :popper="{ placement: 'bottom-end' }">
             <UButton color="gray" variant="ghost" class="font-bold" icon="i-heroicons-language">
                 {{ currentLanguage }}
             </UButton>
          </UDropdown>

          <UButton color="gray" variant="soft" icon="i-heroicons-qr-code" class="hidden md:flex font-bold rounded-xl" @click="isScannerOpen = true">Escanear QR</UButton>
          <UButton color="gray" variant="ghost" icon="i-heroicons-bell" class="relative">
            <span class="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full border-2 border-white dark:border-gray-900"></span>
          </UButton>
          <UButton :color="isExtremeBatteryMode ? 'yellow' : 'gray'" variant="ghost" :icon="isExtremeBatteryMode ? 'i-heroicons-battery-0-solid' : 'i-heroicons-battery-100'" class="hidden md:flex font-bold" @click="toggleBatteryMode">
            {{ isExtremeBatteryMode ? 'Modo Mato' : '' }}
          </UButton>
          <div class="w-px h-6 bg-gray-200 dark:border-gray-800 mx-1"></div>
          <UButton to="/sync" color="primary" variant="soft" size="sm" class="font-bold rounded-xl" icon="i-heroicons-cloud-arrow-up">Sync</UButton>
        </div>
      </header>

      <!-- Page Scrollable Body -->
      <main class="flex-1 overflow-y-auto custom-scrollbar p-4 lg:p-8 mt-16 lg:mt-0">
        <slot />
      </main>
    </div>

    <!-- Mobile Slideover Menu -->
    <USlideover v-model="mobileMenuOpen" side="left" class="lg:hidden">
      <div class="p-6 flex flex-col h-full bg-white dark:bg-gray-900">
        <div class="flex items-center justify-between mb-8">
           <div class="flex items-center gap-2">
            <UIcon name="i-heroicons-rectangle-group" class="w-8 h-8 text-primary-500" />
            <span class="text-xl font-black text-gray-900 dark:text-white uppercase tracking-tighter">AgroTrack</span>
          </div>
          <UButton color="gray" variant="ghost" icon="i-heroicons-x-mark" @click="mobileMenuOpen = false" />
        </div>

        <div class="flex-1 space-y-2">
          <div v-for="item in menuItems" :key="item.label">
             <p v-if="item.header" class="px-3 mb-2 text-[10px] font-black text-gray-400 uppercase tracking-[0.2em] mt-6">{{ item.header }}</p>
             <UButton
              v-else
              :to="item.disabled ? undefined : item.to"
              :icon="item.icon"
              :variant="$route.path === item.to ? 'solid' : 'ghost'"
              :color="$route.path === item.to ? 'primary' : 'gray'"
              block
              class="justify-start font-bold py-3 px-4 rounded-xl"
              :class="item.disabled ? 'opacity-40 grayscale pointer-events-none' : ''"
              @click="mobileMenuOpen = false"
            >
              {{ item.label }}
              <UIcon v-if="item.disabled" name="i-heroicons-lock-closed" class="ml-auto w-3.5 h-3.5" />
            </UButton>
          </div>
        </div>
      </div>
    </USlideover>

    <!-- Global Notifications Container -->
    <UNotifications />

    <!-- Global QR Scanner Modal -->
    <UModal v-model="isScannerOpen" fullscreen :ui="{ padding: 'p-0', margin: 'm-0', rounded: 'rounded-none' }">
      <div class="h-full bg-black flex flex-col relative">
        <div class="absolute top-4 right-4 z-50">
           <UButton color="white" variant="ghost" icon="i-heroicons-x-mark" size="xl" class="rounded-full bg-black/50 backdrop-blur" @click="isScannerOpen = false" />
        </div>
        <div class="flex-1 flex items-center justify-center">
           <QRScanner :active="isScannerOpen" @scan="handleScan" @close="isScannerOpen = false" class="w-full max-w-md h-auto" />
        </div>
        <div class="p-6 text-center text-white pb-12">
           <p class="font-bold text-lg">Aponte para o QR Code do Animal</p>
           <p class="text-xs text-gray-400 mt-2">A ficha será aberta automaticamente.</p>
        </div>
      </div>
    </UModal>

    <!-- Floating Action Button for Mobile Scanner -->
    <div class="lg:hidden fixed bottom-6 right-6 z-40">
       <UButton color="primary" class="rounded-full shadow-2xl w-14 h-14 flex items-center justify-center animate-bounce-in" @click="isScannerOpen = true">
          <UIcon name="i-heroicons-qr-code-solid" class="w-7 h-7 text-white" />
       </UButton>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import QRScanner from '../components/QRScanner.vue'
import { useExtremeBattery } from '~/composables/useExtremeBattery'
import { useTranslations } from '~/composables/useTranslations'
import { useAuth } from '~/composables/useAuth'

const mobileMenuOpen = ref(false)
const isScannerOpen = ref(false)
const { isExtremeBatteryMode, toggleBatteryMode } = useExtremeBattery()
const { currentLanguage, setLanguage, t } = useTranslations()
const { user, tenant, isAuthenticated, initAuth, fetchMe, logout } = useAuth()

onMounted(() => {
  initAuth()
  if (isAuthenticated.value && navigator.onLine) {
    fetchMe()
  }
})

const userInitials = computed(() => {
  if (user.value?.first_name) return user.value.first_name.slice(0, 2).toUpperCase()
  if (user.value?.username) return user.value.username.slice(0, 2).toUpperCase()
  return 'AT'
})

const handleScan = (uuid: string) => {
   // Optional global feedback, navigation is handled inside the component
   console.log('Scanned globally:', uuid)
}

const menuItems = computed(() => [
  { header: 'Principal' },
  { label: t('dashboard'), icon: 'i-heroicons-home', to: '/' },
  { label: t('animals'), icon: 'i-heroicons-identification', to: '/animals', badge: 'New' },
  
  { header: 'Operações' },
  { label: t('health'), icon: 'i-heroicons-heart', to: '/health' },
  { label: t('weighing'), icon: 'i-heroicons-scale', to: '/weighing' },
  { label: t('reproduction'), icon: 'i-heroicons-sparkles', to: '/reproduction' },
  
  { header: 'Gestão de Ativos' },
  { label: t('locations'), icon: 'i-heroicons-map', to: '/locations' },
  { label: 'Lotes de Venda', icon: 'i-heroicons-truck', to: '/lots' },
  { label: 'Guias de Entrega', icon: 'i-heroicons-document-check', to: '/deliveries', badge: 'Assinatura' },
  { label: t('finance'), icon: 'i-heroicons-banknotes', to: '/finance' },
  
  { header: 'Sistema' },
  { label: t('settings'), icon: 'i-heroicons-cog-8-tooth', to: '/settings' },
])
</script>

<style>
.custom-scrollbar::-webkit-scrollbar {
  width: 5px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #e2e8f0;
  border-radius: 10px;
}
.dark .custom-scrollbar::-webkit-scrollbar-thumb {
  background: #1f2937;
}

/* Modo Mato / Bateria Extrema */
.extreme-battery {
  background-color: #000 !important;
  color: #fff !important;
}
.extreme-battery * {
  animation: none !important;
  transition: none !important;
  box-shadow: none !important;
}
.extreme-battery .bg-white, 
.extreme-battery .bg-gray-50,
.extreme-battery .bg-gray-100,
.extreme-battery .bg-gray-900,
.extreme-battery .dark\:bg-gray-900,
.extreme-battery .dark\:bg-gray-800,
.extreme-battery aside,
.extreme-battery header,
.extreme-battery .shadow-xl {
  background-color: #000 !important;
  border-color: #111 !important;
}
.extreme-battery .text-gray-900 {
  color: #fff !important;
}
.extreme-battery .text-primary-500 {
  color: #fff !important;
}
.extreme-battery .bg-primary-500 {
  background-color: #333 !important;
  color: #fff !important;
}
</style>
