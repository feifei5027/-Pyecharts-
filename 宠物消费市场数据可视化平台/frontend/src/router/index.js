import { createRouter, createWebHistory } from 'vue-router'

const Dashboard = () => import('../views/Dashboard.vue')
const Upload = () => import('../views/Upload.vue')
const Charts = () => import('../views/Charts.vue')
const DataTable = () => import('../views/DataTable.vue')
const History = () => import('../views/History.vue')
const Predict = () => import('../views/Predict.vue')
const Board = () => import('../views/Board.vue')

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/dashboard', name: 'dashboard', component: Dashboard, meta: { title: '首页仪表盘' } },
    { path: '/upload', name: 'upload', component: Upload, meta: { title: '数据导入' } },
    { path: '/charts', name: 'charts', component: Charts, meta: { title: '商品分析' } },
    { path: '/data', name: 'data', component: DataTable, meta: { title: '商品数据查看' } },
    { path: '/predict', name: 'predict', component: Predict, meta: { title: '销量预测' } },
    { path: '/history', name: 'history', component: History, meta: { title: '历史记录' } },
    { path: '/board', name: 'board', component: Board, meta: { title: '数据看板' } }
  ],
  scrollBehavior() {
    return { top: 0 }
  }
})

router.afterEach((to) => {
  const title = to.meta?.title ? `${to.meta.title} - 宠物消费市场数据平台` : '宠物消费市场数据平台'
  document.title = title
})

export default router
