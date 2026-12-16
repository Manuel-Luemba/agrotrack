<template>
  <div class="relative flex flex-col items-center">
    <!-- QR Reader -->
    <div v-show="mode === 'qr'" id="qr-reader" class="w-full rounded-xl overflow-hidden shadow-lg border border-gray-200 dark:border-gray-800 bg-black min-h-[250px]"></div>
    
    <!-- OCR Simulation Reader -->
    <div v-if="mode === 'ocr'" class="w-full h-[250px] bg-gray-900 rounded-xl overflow-hidden shadow-lg border border-gray-200 dark:border-gray-800 relative flex flex-col items-center justify-center">
       <UIcon name="i-heroicons-viewfinder-circle" class="w-24 h-24 text-gray-700 mb-2" />
       <div class="absolute inset-0 bg-blue-500/10 animate-pulse pointer-events-none"></div>
       <div class="absolute top-1/2 left-0 right-0 h-0.5 bg-blue-500 shadow-[0_0_10px_#3b82f6] animate-bounce pointer-events-none"></div>
       <p class="text-xs font-black text-blue-400 uppercase tracking-widest text-center mt-4 px-4 relative z-10">
         IA: A tentar recuperar números apagados...
       </p>
    </div>

    <!-- Mode Switcher -->
    <div class="mt-6 flex gap-2 w-full px-4">
       <UButton :color="mode === 'qr' ? 'primary' : 'gray'" :variant="mode === 'qr' ? 'solid' : 'soft'" size="sm" class="flex-1 justify-center rounded-xl font-bold" @click="setMode('qr')">
         Scanner QR
       </UButton>
       <UButton :color="mode === 'ocr' ? 'primary' : 'gray'" :variant="mode === 'ocr' ? 'solid' : 'soft'" size="sm" class="flex-1 justify-center rounded-xl font-bold" @click="setMode('ocr')">
         Ler Brinco Físico (IA)
       </UButton>
    </div>
    
    <div class="mt-4 w-full px-4">
       <UButton color="red" size="lg" block icon="i-heroicons-x-circle" @click="handleCancel" class="font-bold rounded-xl shadow-xl shadow-red-500/20">
         Cancelar Leitura
       </UButton>
    </div>

    <div v-if="error" class="text-red-500 text-sm mt-4 text-center p-3 bg-red-50 dark:bg-red-900/20 rounded-lg w-full font-bold">
      {{ error }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { Html5Qrcode } from 'html5-qrcode'
import { useRouter } from 'vue-router'

const props = defineProps({
  active: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['scan', 'close'])
const router = useRouter()
const error = ref('')
const mode = ref('qr')

let html5QrCode: Html5Qrcode | null = null

const startScanner = async () => {
  try {
    error.value = ''
    html5QrCode = new Html5Qrcode("qr-reader")
    
    await html5QrCode.start(
      { facingMode: "environment" }, // Prefer back camera
      {
        fps: 10,
        qrbox: { width: 250, height: 250 },
        aspectRatio: 1.0,
      },
      (decodedText, decodedResult) => {
        // Success callback
        console.log(`Scan result: ${decodedText}`)
        handleScan(decodedText)
      },
      (errorMessage) => {
        // Warning callback (fires constantly, usually ignore unless debugging)
      }
    )
  } catch (err) {
    console.error("Error starting QR Scanner", err)
    error.value = "Não foi possível aceder à câmara. Verifique as permissões."
  }
}

const stopScanner = async () => {
  if (html5QrCode && html5QrCode.isScanning) {
    try {
      await html5QrCode.stop()
      html5QrCode.clear()
    } catch (err) {
      console.error("Error stopping scanner", err)
    }
  }
}

const handleCancel = async () => {
  await stopScanner()
  emit('close')
}

const handleScan = (text: string) => {
  // O QR Code gerado no passaporte tem o formato: agrotrack://animal/UUID
  if (text.startsWith('agrotrack://animal/')) {
    const uuid = text.replace('agrotrack://animal/', '')
    emit('scan', uuid)
    
    // Stop scanner and navigate
    stopScanner().then(() => {
      emit('close')
      router.push(`/animals/${uuid}`)
    })
  } else {
    // Tenta ser tolerante se o QR Code for só o UUID
    if (text.length > 10 && text.includes('-')) {
       emit('scan', text)
       stopScanner().then(() => {
          emit('close')
          router.push(`/animals/${text}`)
       })
    } else {
       error.value = "QR Code inválido. Aponte para o brinco de um animal."
    }
  }
}

const setMode = (newMode: string) => {
  mode.value = newMode
  error.value = ''
  
  if (newMode === 'ocr') {
    stopScanner()
    
    // Simulação do processamento de OCR num ambiente de demonstração
    setTimeout(() => {
      if (mode.value === 'ocr') {
         error.value = 'Aviso OCR: Brinco demasiado danificado/sujo. O algoritmo conseguiu ler parcialmente "AOF...", mas a certeza é inferior a 80%. Digite o brinco manualmente.'
      }
    }, 4000)
  } else {
    startScanner()
  }
}

onMounted(() => {
  if (props.active) {
    startScanner()
  }
})

onUnmounted(() => {
  stopScanner()
})

// Allow parent to stop/start manually if needed
defineExpose({
  stopScanner,
  startScanner
})
</script>

<style scoped>
/* Remove Html5Qrcode default borders */
#qr-reader {
  border: none !important;
}
</style>
