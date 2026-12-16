import { ref, watch } from 'vue'

const isExtremeBatteryMode = ref(false)

export const useExtremeBattery = () => {
  const toggleBatteryMode = () => {
    isExtremeBatteryMode.value = !isExtremeBatteryMode.value
  }

  if (typeof window !== 'undefined') {
    watch(isExtremeBatteryMode, (val) => {
      if (val) {
        document.documentElement.classList.add('extreme-battery')
        document.body.classList.add('extreme-battery')
      } else {
        document.documentElement.classList.remove('extreme-battery')
        document.body.classList.remove('extreme-battery')
      }
    }, { immediate: true })
  }

  return {
    isExtremeBatteryMode,
    toggleBatteryMode
  }
}
