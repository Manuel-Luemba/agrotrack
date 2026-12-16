<template>
  <div class="h-64 w-full">
    <Line v-if="chartData.labels.length > 0" :data="chartData" :options="chartOptions" />
    <div v-else class="h-full flex items-center justify-center text-gray-400 italic text-sm">
      Dados insuficientes para gerar o gráfico.
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import { Line } from 'vue-chartjs'
import type { Weight } from '~/shared/composables/useDatabase'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const props = defineProps<{
  weights: Weight[]
}>()

const chartData = computed(() => {
  // Ordenar por data crescente
  const sorted = [...props.weights].sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
  
  return {
    labels: sorted.map(w => {
      const d = new Date(w.date)
      return `${d.getDate()}/${d.getMonth() + 1}`
    }),
    datasets: [
      {
        label: 'Peso (kg)',
        backgroundColor: 'rgba(16, 185, 129, 0.2)', // Tailwind emerald-500
        borderColor: '#10b981',
        pointBackgroundColor: '#10b981',
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: '#10b981',
        fill: true,
        tension: 0.4,
        data: sorted.map(w => w.weight)
      }
    ]
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false
    },
    tooltip: {
      mode: 'index' as const,
      intersect: false,
      backgroundColor: 'rgba(17, 24, 39, 0.9)',
      titleFont: { size: 13, weight: 'bold' as const },
      bodyFont: { size: 14, weight: 'bold' as const },
      padding: 12,
      cornerRadius: 8,
      displayColors: false
    }
  },
  scales: {
    y: {
      beginAtZero: false,
      grid: {
        display: true,
        color: 'rgba(200, 200, 200, 0.1)',
        drawBorder: false,
      },
      ticks: {
        font: { size: 11, weight: 'bold' as const },
        color: '#9ca3af'
      }
    },
    x: {
      grid: {
        display: false,
        drawBorder: false,
      },
      ticks: {
        font: { size: 11, weight: 'bold' as const },
        color: '#9ca3af'
      }
    }
  },
  interaction: {
    mode: 'nearest' as const,
    axis: 'x' as const,
    intersect: false
  }
}
</script>
