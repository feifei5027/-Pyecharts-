<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '../api/http'

const loading = ref(false)
const items = ref([])

async function load() {
  loading.value = true
  try {
    const resp = await http.get('/history')
    items.value = resp.data?.items || []
  } finally {
    loading.value = false
  }
}

async function removeRow(row) {
  try {
    await ElMessageBox.confirm(`确认删除导入记录「${row.file_name}」？`, '删除确认', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await http.delete(`/history/${row.id}`)
    ElMessage.success('删除成功')
    load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

onMounted(load)
</script>

<template>
  <div>
    <div class="pv-page-title">
      <h2>历史记录</h2>
      <div>
        <el-button @click="load">刷新</el-button>
      </div>
    </div>

    <div class="pv-card table-card">
      <el-table v-loading="loading" :data="items" style="width: 100%">
        <el-table-column prop="file_name" label="文件名" min-width="260" />
        <el-table-column prop="upload_time" label="上传时间" width="200" />
        <el-table-column prop="record_count" label="记录数" width="100" />
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button type="danger" plain size="small" @click="removeRow(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<style scoped>
.table-card {
  padding: 14px;
}
</style>

