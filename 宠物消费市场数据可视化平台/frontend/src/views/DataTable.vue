<script setup>
import { onMounted, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import FilterBar from '../components/FilterBar.vue'
import http from '../api/http'
import { useFiltersStore } from '../stores/filters'

const filters = useFiltersStore()

const loading = ref(false)
const rows = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)

async function load() {
  loading.value = true
  try {
    const resp = await http.get('/data', {
      params: {
        ...filters.toQuery(),
        page: page.value,
        page_size: pageSize.value
      }
    })
    rows.value = resp.data?.items || []
    total.value = resp.data?.total || 0
  } finally {
    loading.value = false
  }
}

async function exportExcel() {
  try {
    const resp = await http.get('/export', {
      params: { ...filters.toQuery() },
      responseType: 'blob'
    })
    const blob = new Blob([resp.data], {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'aliexpress_pet_supplies.xlsx'
    a.click()
    window.URL.revokeObjectURL(url)
  } catch (e) {
    ElMessage.error('导出失败，请确认后端服务正常')
  }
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
  () => {
    page.value = 1
    load()
  }
)

onMounted(load)
</script>

<template>
  <div>
    <div class="pv-page-title">
      <h2>商品数据查看</h2>
      <div>
        <el-button type="primary" @click="exportExcel">Excel 导出</el-button>
      </div>
    </div>

    <FilterBar />

    <div class="pv-card table-card">
      <el-table v-loading="loading" :data="rows" style="width: 100%">
        <el-table-column prop="title" label="title" min-width="260" show-overflow-tooltip />
        <el-table-column prop="average_star" label="averageStar" width="120" />
        <el-table-column prop="quantity" label="quantity" width="120" />
        <el-table-column prop="trade_amount" label="tradeAmount" width="140" />
        <el-table-column prop="sold_count" label="soldCount" width="120" />
        <el-table-column prop="wished_count" label="wishedCount" width="120" />
        <el-table-column prop="created_at" label="createdAt" width="180" />
      </el-table>

      <div class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @change="load"
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
.table-card {
  margin-top: 14px;
  padding: 14px;
}

.pager {
  display: flex;
  justify-content: flex-end;
  padding: 14px 0 0;
}
</style>
