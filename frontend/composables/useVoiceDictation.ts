import { ref, onMounted, onUnmounted } from 'vue'
import { useToast } from '#ui/composables/useToast'

export const useVoiceDictation = () => {
  const isListening = ref(false)
  const isSupported = ref(false)
  let recognition: any = null
  const toast = useToast()

  onMounted(() => {
    // @ts-ignore
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (SpeechRecognition) {
      isSupported.value = true
      recognition = new SpeechRecognition()
      recognition.continuous = false
      recognition.interimResults = false
      recognition.lang = 'pt-PT' // Or pt-BR based on preference

      recognition.onstart = () => {
        isListening.value = true
        if (navigator.vibrate) navigator.vibrate(50) // Haptic on start
      }

      recognition.onend = () => {
        isListening.value = false
      }

      recognition.onerror = (event: any) => {
        isListening.value = false
        console.error('Speech recognition error', event.error)
        toast.add({ title: 'Erro no microfone', description: 'Não foi possível ouvir a sua voz.', color: 'red' })
      }
    }
  })

  onUnmounted(() => {
    if (recognition) {
      recognition.stop()
    }
  })

  const startDictation = (onResult: (text: string) => void) => {
    if (!isSupported.value || !recognition) {
      toast.add({ title: 'Não Suportado', description: 'O seu navegador não suporta ditado de voz.', color: 'orange' })
      return
    }

    recognition.onresult = (event: any) => {
      const text = event.results[0][0].transcript
      onResult(text)
      if (navigator.vibrate) navigator.vibrate([50, 50, 50]) // Haptic on success
    }

    if (isListening.value) {
      recognition.stop()
    } else {
      recognition.start()
    }
  }

  return {
    isListening,
    isSupported,
    startDictation
  }
}
