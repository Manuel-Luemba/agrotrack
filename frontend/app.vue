<template>
  <div>
    
    <div v-if="!isOnline" class="bg-red-500 text-white px-4 py-2 text-center text-sm font-semibold fixed top-0 w-full z-50">
      🔴 Offline Mode - Changes will sync when connection is restored
    </div>

    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>
  </div>
</template>

<script setup lang="ts">
import { useOnline } from '@vueuse/core'

const isOnline = useOnline()
</script>
