<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import http from '../api/http'
import { useFiltersStore } from '../stores/filters'

const props = defineProps({
  widget: { type: Object, required: true }
})
const emit = defineEmits(['update', 'remove'])

const filters = useFiltersStore()

const title = ref(props.widget.title || '')
const chartType = ref(props.widget.chart_type || 'bar')
const palette = ref(props.widget.palette || '蓝色科技')

const palettes = [
  { label: '蓝色科技', value: '蓝色科技', colors: ['#1677ff', '#2f54eb', '#13c2c2', '#36cfc9', '#722ed1'] },
  { label: '清新蓝绿', value: '清新蓝绿', colors: ['#1677ff', '#36cfc9', '#52c41a', '#73d13d', '#95de64'] },
  { label: '稳重商务', value: '稳重商务', colors: ['#1d4ed8', '#0ea5e9', '#334155', '#475569', '#64748b'] }
]

const paletteColors = computed(() => {
  const row = palettes.find((p) => p.value === palette.value)
  return row ? row.colors : palettes[0].colors
})

const wrapRef = ref()
const elRef = ref()
let chart = null
let ro = null
let boxRo = null
const loading = ref(false)

function syncBoxSize(width, height) {
  const w = Math.max(360, Math.round(width))
  const h = Math.max(260, Math.round(height))
  if (w === props.widget.boxWidth && h === props.widget.boxHeight) return
  emit('update', { ...props.widget, boxWidth: w, boxHeight: h, title: title.value, chart_type: chartType.value, palette: palette.value })
}

async function load() {
  loading.value = true
  try {
    const resp = await http.get(props.widget.endpoint, {
      params: {
        ...filters.toQuery(),
        title: title.value || props.widget.fallbackTitle || '',
        chart_type: chartType.value,
        palette: paletteColors.value.join(',')
      }
    })
    const option = resp?.data?.option || {}
    await nextTick()
    if (!chart && elRef.value) {
      chart = echarts.init(elRef.value)
      ro = new ResizeObserver(() => chart?.resize())
      ro.observe(elRef.value)
    }
    if (chart) chart.setOption(option, true)
  } finally {
    loading.value = false
  }
}

function syncUp() {
  emit('update', {
    ...props.widget,
    title: title.value,
    chart_type: chartType.value,
    palette: palette.value
  })
}

watch(
  () => props.widget,
  (w) => {
    title.value = w.title || ''
    chartType.value = w.chart_type || 'bar'
    palette.value = w.palette || '蓝色科技'
    load()
  },
  { deep: true }
)

watch([title, chartType, palette], () => {
  syncUp()
  load()
})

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

onMounted(load)
onMounted(() => {
  if (!wrapRef.value) return
  boxRo = new ResizeObserver((entries) => {
    const entry = entries?.[0]
    if (!entry) return
    syncBoxSize(entry.contentRect.width, entry.contentRect.height)
  })
  boxRo.observe(wrapRef.value)
})

onBeforeUnmount(() => {
  if (ro && elRef.value) ro.disconnect()
  if (boxRo && wrapRef.value) boxRo.disconnect()
  if (chart) {
    chart.dispose()
    chart = null
  }
})
</script>

<template>
  <div
    ref="wrapRef"
    class="pv-card widget"
    :style="{ width: `${widget.boxWidth || 560}px`, height: `${widget.boxHeight || 380}px` }"
  >
    <div class="head">
      <el-input v-model="title" placeholder="标题" size="small" style="width: 180px" />
      <div class="right">
        <el-select v-model="chartType" size="small" style="width: 120px">
          <el-option label="柱状图" value="bar" />
          <el-option label="折线图" value="line" />
          <el-option label="饼图" value="pie" />
        </el-select>
        <el-select v-model="palette" size="small" style="width: 120px">
          <el-option v-for="p in palettes" :key="p.value" :label="p.label" :value="p.value" />
        </el-select>
        <el-button type="danger" plain size="small" @click="emit('remove', widget.id)">移除</el-button>
      </div>
    </div>
    <div class="body">
      <div v-loading="loading" class="chart" ref="elRef"></div>
    </div>
  </div>
</template>

<style scoped>
.widget {
  padding: 12px;
  resize: both;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 8px;
}

.body {
  flex: 1;
  min-height: 0;
}

.right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.chart {
  width: 100%;
  height: 100%;
}
</style>
