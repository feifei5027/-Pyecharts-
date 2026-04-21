<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import http from '../api/http'
import { useFiltersStore } from '../stores/filters'

const props = defineProps({
  endpoint: { type: String, required: true },
  defaultTitle: { type: String, default: '' },
  defaultChartType: { type: String, default: 'bar' },
  height: { type: Number, default: 320 },
  showControls: { type: Boolean, default: true }
})

const filters = useFiltersStore()

const title = ref(props.defaultTitle)
const chartType = ref(props.defaultChartType)
const palette = ref('蓝色科技')

const palettes = [
  { label: '蓝色科技', value: '蓝色科技', colors: ['#1677ff', '#2f54eb', '#13c2c2', '#36cfc9', '#722ed1'] },
  { label: '清新蓝绿', value: '清新蓝绿', colors: ['#1677ff', '#36cfc9', '#52c41a', '#73d13d', '#95de64'] },
  { label: '稳重商务', value: '稳重商务', colors: ['#1d4ed8', '#0ea5e9', '#334155', '#475569', '#64748b'] }
]

const paletteColors = computed(() => {
  const row = palettes.find((p) => p.value === palette.value)
  return row ? row.colors : palettes[0].colors
})

const elRef = ref()
let chart = null
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const resp = await http.get(props.endpoint, {
      params: {
        ...filters.toQuery(),
        title: title.value,
        chart_type: chartType.value,
        palette: paletteColors.value.join(',')
      }
    })
    const option = resp?.data?.option || {}
    await nextTick()
    if (!chart && elRef.value) {
      chart = echarts.init(elRef.value)
      window.addEventListener('resize', resize)
    }
    if (chart) chart.setOption(option, true)
  } finally {
    loading.value = false
  }
}

function resize() {
  if (chart) chart.resize()
}

watch(
  () => [
    filters.keyword,
    filters.star_min,
    filters.star_max,
    filters.sold_min,
    filters.sold_max,
    filters.wish_min,
    filters.wish_max,
    filters.qty_min,
    filters.qty_max
  ],
  load
)

watch([title, chartType, palette], load)

onMounted(load)

onBeforeUnmount(() => {
  window.removeEventListener('resize', resize)
  if (chart) {
    chart.dispose()
    chart = null
  }
})
</script>

<template>
  <div class="pv-card chart-card">
    <div class="card-head">
      <div class="card-title">{{ defaultTitle }}</div>
      <div v-if="showControls" class="card-tools">
        <el-input v-model="title" placeholder="标题" size="small" style="width: 180px" />
        <el-select v-model="chartType" size="small" style="width: 120px">
          <el-option label="柱状图" value="bar" />
          <el-option label="折线图" value="line" />
          <el-option label="饼图" value="pie" />
        </el-select>
        <el-select v-model="palette" size="small" style="width: 120px">
          <el-option v-for="p in palettes" :key="p.value" :label="p.label" :value="p.value" />
        </el-select>
      </div>
    </div>
    <div class="chart-body">
      <div v-loading="loading" class="chart-inner" :style="{ height: `${height}px` }" ref="elRef"></div>
    </div>
  </div>
</template>

<style scoped>
.chart-card {
  padding: 14px;
}

.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;
}

.card-title {
  font-size: 14px;
  font-weight: 800;
  color: #0f172a;
}

.card-tools {
  display: flex;
  align-items: center;
  gap: 10px;
}

.chart-inner {
  width: 100%;
}
</style>
