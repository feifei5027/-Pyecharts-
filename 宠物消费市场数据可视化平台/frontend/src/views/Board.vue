<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import draggable from 'vuedraggable'
import { ElMessage } from 'element-plus'
import FilterBar from '../components/FilterBar.vue'
import ChartWidget from '../components/ChartWidget.vue'
import http from '../api/http'
import { useLayoutStore } from '../stores/layout'

const store = useLayoutStore()

const chartOptions = [
  { label: '销量 Top 商品', value: 'region', endpoint: '/chart/region', chart_type: 'bar' },
  { label: '收藏分档销量汇总', value: 'trend', endpoint: '/chart/trend', chart_type: 'bar' },
  { label: '评分分布', value: 'category', endpoint: '/chart/category', chart_type: 'pie' },
  { label: 'quantity 分布', value: 'age', endpoint: '/chart/age', chart_type: 'bar' },
  { label: '收藏 Top 商品', value: 'pet_type', endpoint: '/chart/pet_type', chart_type: 'bar' }
]

const addType = ref('region')
const boardRef = ref()

const widgets = computed({
  get() {
    return store.widgets
  },
  set(v) {
    store.setWidgets(v)
  }
})

function uid() {
  return `${Date.now()}_${Math.random().toString(16).slice(2)}`
}

function defaultWidgets() {
  return chartOptions.map((c) => ({
    id: uid(),
    endpoint: c.endpoint,
    title: c.label,
    fallbackTitle: c.label,
    chart_type: c.chart_type,
    palette: '蓝色科技',
    boxWidth: 560,
    boxHeight: 380
  }))
}

function getAutoWidth() {
  const el = boardRef.value?.$el || boardRef.value
  const w = Math.floor(el?.clientWidth || 0)
  if (!w) return 560
  const gap = 14
  const cols = w >= 980 ? 2 : 1
  const width = Math.floor((w - gap * (cols - 1)) / cols)
  return Math.max(360, Math.min(width, 980))
}

async function autoFitDefaultWidgets() {
  await nextTick()
  const targetWidth = getAutoWidth()
  const next = widgets.value.map((w) => {
    if (!w || (w.boxWidth != null && Number(w.boxWidth) !== 560)) return w
    return { ...w, boxWidth: targetWidth }
  })
  store.setWidgets(next)
}

async function loadLayout() {
  try {
    const resp = await http.get('/layout', { params: { user_id: 1 } })
    const cfg = resp.data?.layout_config
    if (cfg?.widgets?.length) {
      store.setWidgets(cfg.widgets)
      await autoFitDefaultWidgets()
      return
    }
  } catch (e) {
  }
  store.setWidgets(defaultWidgets())
  await autoFitDefaultWidgets()
}

async function saveLayout() {
  try {
    await http.post('/layout?user_id=1', { layout_config: { widgets: widgets.value } })
    ElMessage.success('布局已保存')
  } catch (e) {
    ElMessage.error('保存失败，请确认后端服务正常')
  }
}

function addWidget() {
  const item = chartOptions.find((c) => c.value === addType.value) || chartOptions[0]
  const targetWidth = getAutoWidth()
  widgets.value = [
    ...widgets.value,
    {
      id: uid(),
      endpoint: item.endpoint,
      title: item.label,
      fallbackTitle: item.label,
      chart_type: item.chart_type,
      palette: '蓝色科技',
      boxWidth: targetWidth,
      boxHeight: 380
    }
  ]
}

function updateWidget(next) {
  widgets.value = widgets.value.map((w) => (w.id === next.id ? next : w))
}

function removeWidget(id) {
  widgets.value = widgets.value.filter((w) => w.id !== id)
}

function onResize() {
  autoFitDefaultWidgets()
}

onMounted(async () => {
  await loadLayout()
  window.addEventListener('resize', onResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
})
</script>

<template>
  <div>
    <div class="pv-page-title">
      <h2>数据看板</h2>
      <div class="top-tools">
        <el-select v-model="addType" style="width: 200px">
          <el-option v-for="c in chartOptions" :key="c.value" :label="c.label" :value="c.value" />
        </el-select>
        <el-button type="primary" @click="addWidget">添加图表</el-button>
        <el-button @click="saveLayout">保存布局</el-button>
      </div>
    </div>

    <FilterBar />

    <draggable v-model="widgets" item-key="id" handle=".drag-handle" class="board" ref="boardRef">
      <template #item="{ element }">
        <div class="board-item" :style="{ width: `${element.boxWidth || 560}px` }">
          <div class="drag-handle">拖拽排序</div>
          <ChartWidget :widget="element" @update="updateWidget" @remove="removeWidget" />
        </div>
      </template>
    </draggable>
  </div>
</template>

<style scoped>
.top-tools {
  display: flex;
  align-items: center;
  gap: 10px;
}

.board {
  margin-top: 14px;
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  width: 100%;
  justify-content: space-between;
}

.board-item {
  min-width: 360px;
}

.drag-handle {
  user-select: none;
  cursor: grab;
  font-size: 12px;
  color: #64748b;
  padding: 10px 12px 0;
}
</style>
