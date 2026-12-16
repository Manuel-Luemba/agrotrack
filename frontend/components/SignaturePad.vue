<template>
  <div class="space-y-2">
    <div class="flex items-center justify-between">
      <label class="text-xs font-black uppercase tracking-wider text-gray-500 dark:text-gray-400">
        {{ label }}
      </label>
      <div class="flex items-center gap-2">
        <span
          v-if="hasStroke"
          class="text-[11px] font-bold text-emerald-600 dark:text-emerald-400 flex items-center gap-1"
        >
          <UIcon name="i-heroicons-check-circle" class="w-3.5 h-3.5" />
          Assinatura capturada
        </span>
        <UButton
          type="button"
          color="gray"
          variant="soft"
          size="xs"
          icon="i-heroicons-arrow-uturn-left"
          :disabled="!hasStroke"
          @click="clear"
        >
          Limpar
        </UButton>
      </div>
    </div>

    <div
      ref="containerRef"
      class="relative w-full h-52 rounded-2xl border-2 border-dashed transition-colors overflow-hidden select-none bg-white dark:bg-gray-950"
      :class="
        hasStroke
          ? 'border-emerald-400 dark:border-emerald-600'
          : 'border-gray-300 dark:border-gray-700 hover:border-primary-400'
      "
    >
      <!-- Watermark / Guide line -->
      <div
        v-if="!hasStroke"
        class="absolute inset-0 flex flex-col items-center justify-center pointer-events-none text-gray-400 dark:text-gray-600 px-4 text-center"
      >
        <UIcon name="i-heroicons-pencil-square" class="w-8 h-8 mb-1.5 opacity-60" />
        <p class="text-sm font-bold">Assine aqui com o dedo, caneta ou rato</p>
        <p class="text-[11px] opacity-75 mt-0.5">A assinatura será guardada como prova legal da entrega</p>
      </div>

      <!-- Baseline guide -->
      <div class="absolute bottom-9 left-8 right-8 border-b border-gray-200 dark:border-gray-800 pointer-events-none" />
      <span class="absolute bottom-3 left-8 text-[10px] font-bold uppercase tracking-widest text-gray-300 dark:text-gray-700 pointer-events-none">
        X ______________________________
      </span>

      <canvas
        ref="canvasRef"
        class="w-full h-full cursor-crosshair block touch-none"
        @pointerdown="startDrawing"
        @pointermove="draw"
        @pointerup="stopDrawing"
        @pointercancel="stopDrawing"
        @pointerleave="stopDrawing"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'

const props = withDefaults(
  defineProps<{
    modelValue?: string
    label?: string
    penColor?: string
  }>(),
  {
    modelValue: '',
    label: 'Assinatura Digital do Receptor',
    penColor: '#0f172a',
  },
)

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
}>()

const containerRef = ref<HTMLDivElement | null>(null)
const canvasRef = ref<HTMLCanvasElement | null>(null)
const isDrawing = ref(false)
const hasStroke = ref(false)
let ctx: CanvasRenderingContext2D | null = null
let lastX = 0
let lastY = 0

const setupCanvas = () => {
  const canvas = canvasRef.value
  const container = containerRef.value
  if (!canvas || !container) return

  const rect = container.getBoundingClientRect()
  if (rect.width === 0 || rect.height === 0) return

  const dpr = Math.max(window.devicePixelRatio || 1, 1)
  canvas.width = Math.floor(rect.width * dpr)
  canvas.height = Math.floor(rect.height * dpr)

  ctx = canvas.getContext('2d')
  if (!ctx) return

  ctx.scale(dpr, dpr)
  ctx.lineCap = 'round'
  ctx.lineJoin = 'round'
  ctx.lineWidth = 2.6
  ctx.strokeStyle = props.penColor
}

const getPoint = (e: PointerEvent) => {
  const canvas = canvasRef.value!
  const rect = canvas.getBoundingClientRect()
  return {
    x: e.clientX - rect.left,
    y: e.clientY - rect.top,
  }
}

const startDrawing = (e: PointerEvent) => {
  if (!ctx || !canvasRef.value) {
    setupCanvas()
  }
  if (!ctx || !canvasRef.value) return

  canvasRef.value.setPointerCapture(e.pointerId)
  isDrawing.value = true
  const pt = getPoint(e)
  lastX = pt.x
  lastY = pt.y

  ctx.beginPath()
  ctx.moveTo(lastX, lastY)
  ctx.lineTo(lastX + 0.1, lastY + 0.1)
  ctx.stroke()
  hasStroke.value = true
}

const draw = (e: PointerEvent) => {
  if (!isDrawing.value || !ctx) return
  const pt = getPoint(e)

  ctx.beginPath()
  ctx.moveTo(lastX, lastY)
  ctx.lineTo(pt.x, pt.y)
  ctx.stroke()

  lastX = pt.x
  lastY = pt.y
}

const stopDrawing = () => {
  if (!isDrawing.value) return
  isDrawing.value = false
  if (canvasRef.value && hasStroke.value) {
    emit('update:modelValue', canvasRef.value.toDataURL('image/png'))
  }
}

const clear = () => {
  const canvas = canvasRef.value
  if (canvas && ctx) {
    ctx.save()
    ctx.setTransform(1, 0, 0, 1, 0, 0)
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    ctx.restore()
  }
  hasStroke.value = false
  emit('update:modelValue', '')
}

defineExpose({ clear })

onMounted(async () => {
  await nextTick()
  setupCanvas()
  window.addEventListener('resize', setupCanvas)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', setupCanvas)
})
</script>
