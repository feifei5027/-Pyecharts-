<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '../api/http'

const uploading = ref(false)
const lastResult = ref(null)

async function customUpload({ file }) {
  uploading.value = true
  lastResult.value = null
  try {
    const form = new FormData()
    form.append('file', file)
    const resp = await http.post('/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    lastResult.value = resp.data
    ElMessage.success(`导入成功：${resp.data?.record_count || 0} 条`)
  } catch (e) {
    const msg = e?.response?.data?.message || '导入失败，请检查 CSV 格式与字段'
    ElMessage.error(msg)
  } finally {
    uploading.value = false
  }
}
</script>

<template>
  <div>
    <div class="pv-page-title">
      <h2>数据导入</h2>
    </div>

    <div class="pv-card upload-card">
      <div class="tips">
        <div class="tips-title">CSV 字段要求</div>
        <div class="tips-list">
          <div>title、averageStar、quantity、tradeAmount、wishedCount</div>
          <div>校验规则：title 不能为空；其余字段需要为可解析数字（tradeAmount 用于解析 soldCount）</div>
          <div>推荐格式：.csv（UTF-8）</div>
        </div>
      </div>

      <el-upload
        drag
        :auto-upload="true"
        :show-file-list="false"
        :http-request="customUpload"
        accept=".csv"
        :disabled="uploading"
      >
        <div class="upload-area">
          <div class="upload-title">拖拽 CSV 到此处，或点击上传</div>
          <div class="upload-sub">上传后自动解析、清洗并写入数据库</div>
        </div>
      </el-upload>

      <div v-if="lastResult" class="result">
        <el-alert type="success" show-icon :closable="false">
          <template #title>导入成功</template>
          <template #default>
            <div>记录数：{{ lastResult.record_count }}</div>
            <div>历史ID：{{ lastResult.history_id }}</div>
          </template>
        </el-alert>
      </div>
    </div>
  </div>
</template>

<style scoped>
.upload-card {
  padding: 18px;
}

.tips {
  padding: 14px;
  border: 1px dashed #cfe0ff;
  border-radius: 12px;
  background: linear-gradient(180deg, rgba(22, 119, 255, 0.06) 0%, rgba(22, 119, 255, 0.02) 100%);
  margin-bottom: 14px;
}

.tips-title {
  font-weight: 800;
  color: #0f172a;
  margin-bottom: 8px;
}

.tips-list {
  color: #334155;
  font-size: 13px;
  line-height: 1.8;
}

.upload-area {
  padding: 24px 0;
}

.upload-title {
  font-weight: 800;
  color: #0f172a;
  margin-bottom: 6px;
}

.upload-sub {
  color: #64748b;
  font-size: 13px;
}

.result {
  margin-top: 14px;
}
</style>
