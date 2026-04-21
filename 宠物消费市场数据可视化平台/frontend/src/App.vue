<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  DataAnalysis,
  Document,
  FolderOpened,
  HomeFilled,
  MagicStick,
  Monitor,
  UploadFilled
} from '@element-plus/icons-vue'
import http from './api/http'

const route = useRoute()
const router = useRouter()

const active = computed(() => route.path)

const backendOk = ref(true)
const backendMessage = ref('后端已连接')

async function checkBackend() {
  try {
    const resp = await http.get('/health')
    backendOk.value = true
    backendMessage.value = resp?.data?.message || '后端已连接'
  } catch (e) {
    backendOk.value = false
    backendMessage.value = '后端未连接'
  }
}

onMounted(() => {
  checkBackend()
})

function go(path) {
  router.push(path)
}
</script>

<template>
  <el-config-provider>
    <el-container class="app-shell">
      <el-aside width="240px" class="app-aside">
        <div class="brand" @click="go('/dashboard')">
          <div class="brand-logo">PV</div>
          <div class="brand-text">
            <div class="brand-title">宠物消费市场</div>
            <div class="brand-sub">数据可视化平台</div>
          </div>
        </div>

        <el-menu :default-active="active" class="app-menu" router>
          <el-menu-item index="/dashboard">
            <el-icon><HomeFilled /></el-icon>
            <span>首页仪表盘</span>
          </el-menu-item>
          <el-menu-item index="/upload">
            <el-icon><UploadFilled /></el-icon>
            <span>数据导入</span>
          </el-menu-item>
          <el-menu-item index="/charts">
            <el-icon><DataAnalysis /></el-icon>
            <span>商品分析</span>
          </el-menu-item>
          <el-menu-item index="/data">
            <el-icon><Document /></el-icon>
            <span>商品数据查看</span>
          </el-menu-item>
          <el-menu-item index="/predict">
            <el-icon><MagicStick /></el-icon>
            <span>销量预测</span>
          </el-menu-item>
          <el-menu-item index="/history">
            <el-icon><FolderOpened /></el-icon>
            <span>历史记录</span>
          </el-menu-item>
          <el-menu-item index="/board">
            <el-icon><Monitor /></el-icon>
            <span>数据看板</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <el-header class="app-header">
          <div class="header-left">
            <div class="header-title">{{ route.meta?.title || '数据平台' }}</div>
          </div>
          <div class="header-right">
            <el-tag :type="backendOk ? 'success' : 'danger'" effect="light" @click="checkBackend">
              {{ backendMessage }}
            </el-tag>
          </div>
        </el-header>

        <el-main class="app-main">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </el-config-provider>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
}

.app-aside {
  background: linear-gradient(180deg, #ffffff 0%, #fbfdff 100%);
  border-right: 1px solid #e8eef8;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 18px 16px;
  cursor: pointer;
}

.brand-logo {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: linear-gradient(135deg, #1677ff 0%, #69b1ff 100%);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  letter-spacing: 1px;
}

.brand-title {
  font-size: 14px;
  font-weight: 800;
  color: #0f172a;
  line-height: 1.1;
}

.brand-sub {
  font-size: 12px;
  color: #64748b;
  margin-top: 2px;
}

.app-menu {
  border-right: none;
  padding: 6px;
}

.app-header {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(245, 247, 251, 0.8);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid #e8eef8;
}

.header-title {
  font-size: 16px;
  font-weight: 800;
  color: #0f172a;
}

.app-main {
  padding: 18px;
}
</style>
