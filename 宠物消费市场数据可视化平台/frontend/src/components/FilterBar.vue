<script setup>
import { onMounted, ref, watch } from 'vue'
import http from '../api/http'
import { useFiltersStore } from '../stores/filters'

const emit = defineEmits(['change'])

const filters = useFiltersStore()

const meta = ref({
  star_min: 0,
  star_max: 5,
  sold_min: 0,
  sold_max: 0,
  wish_min: 0,
  wish_max: 0,
  qty_min: 0,
  qty_max: 0
})
const loading = ref(false)

async function loadMeta() {
  loading.value = true
  try {
    const resp = await http.get('/meta')
    meta.value = resp.data || meta.value
  } finally {
    loading.value = false
  }
}

function onReset() {
  filters.reset()
  emit('change')
}

function onApply() {
  emit('change')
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
  () => emit('change'),
  { deep: false }
)

onMounted(loadMeta)
</script>

<template>
  <div class="pv-card filter-card">
    <el-form :inline="true" label-position="top" class="filter-form" :disabled="loading">
      <el-form-item label="关键词（title）">
        <el-input v-model="filters.keyword" placeholder="包含关键词" clearable style="width: 240px" />
      </el-form-item>

      <el-form-item label="评分（averageStar）">
        <div class="age-row">
          <el-input v-model="filters.star_min" :placeholder="`最小 ${meta.star_min}`" style="width: 120px" />
          <span class="age-sep">—</span>
          <el-input v-model="filters.star_max" :placeholder="`最大 ${meta.star_max}`" style="width: 120px" />
        </div>
      </el-form-item>

      <el-form-item label="销量（soldCount）">
        <div class="age-row">
          <el-input v-model="filters.sold_min" :placeholder="`最小 ${meta.sold_min}`" style="width: 120px" />
          <span class="age-sep">—</span>
          <el-input v-model="filters.sold_max" :placeholder="`最大 ${meta.sold_max}`" style="width: 120px" />
        </div>
      </el-form-item>

      <el-form-item label="收藏（wishedCount）">
        <div class="age-row">
          <el-input v-model="filters.wish_min" :placeholder="`最小 ${meta.wish_min}`" style="width: 120px" />
          <span class="age-sep">—</span>
          <el-input v-model="filters.wish_max" :placeholder="`最大 ${meta.wish_max}`" style="width: 120px" />
        </div>
      </el-form-item>

      <el-form-item label="quantity">
        <div class="age-row">
          <el-input v-model="filters.qty_min" :placeholder="`最小 ${meta.qty_min}`" style="width: 120px" />
          <span class="age-sep">—</span>
          <el-input v-model="filters.qty_max" :placeholder="`最大 ${meta.qty_max}`" style="width: 120px" />
        </div>
      </el-form-item>

      <el-form-item label="操作">
        <el-button type="primary" @click="onApply">应用</el-button>
        <el-button @click="onReset">重置</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<style scoped>
.filter-card {
  padding: 14px 14px 6px;
}

.filter-form :deep(.el-form-item) {
  margin-right: 16px;
  margin-bottom: 8px;
}

.age-row {
  display: flex;
  align-items: center;
}

.age-sep {
  margin: 0 8px;
  color: #64748b;
}
</style>
