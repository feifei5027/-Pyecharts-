<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import FilterBar from '../components/FilterBar.vue'
import http from '../api/http'
import { useFiltersStore } from '../stores/filters'

const filters = useFiltersStore()
const months = ref(10)
const title = ref('销量预测（基于评分/收藏）')

const elRef = ref()
let chart = null
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const resp = await http.get('/predict', {
      params: {
        ...filters.toQuery(),
        months: months.value,
        title: title.value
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
watch([months, title], load)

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
  <div>
    <div class="pv-page-title">
      <h2>销量预测</h2>
      <div class="tools">
        <el-input v-model="title" placeholder="标题" style="width: 200px" />
        <el-select v-model="months" style="width: 160px">
          <el-option label="展示 Top 10" :value="10" />
          <el-option label="展示 Top 20" :value="20" />
          <el-option label="展示 Top 50" :value="50" />
        </el-select>
      </div>
    </div>

    <FilterBar />

    <div class="pv-card chart-wrap">
      <div v-loading="loading" class="chart" ref="elRef"></div>
    </div>
  </div>
</template>

<style scoped>
.tools {
  display: flex;
  align-items: center;
  gap: 10px;
}

.chart-wrap {
  margin-top: 14px;
  padding: 14px;
}

.chart {
  width: 100%;
  height: 420px;
}
</style>
