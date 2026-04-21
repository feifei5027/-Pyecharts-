<script setup>
import FilterBar from '../components/FilterBar.vue'
import ChartCard from '../components/ChartCard.vue'
</script>

<template>
  <div>
    <div class="pv-page-title">
      <h2>首页仪表盘</h2>
    </div>

    <FilterBar />

    <div class="grid">
      <ChartCard endpoint="/chart/region" default-title="销量 Top 商品" default-chart-type="bar" :height="280" :show-controls="false" />
      <ChartCard endpoint="/chart/trend" default-title="收藏分档销量汇总" default-chart-type="bar" :height="280" :show-controls="false" />
      <ChartCard endpoint="/chart/category" default-title="评分分布" default-chart-type="pie" :height="280" :show-controls="false" />
      <ChartCard endpoint="/chart/age" default-title="quantity 分布" default-chart-type="bar" :height="280" :show-controls="false" />
      <ChartCard endpoint="/chart/pet_type" default-title="收藏 Top 商品" default-chart-type="bar" :height="280" :show-controls="false" />
    </div>
  </div>
</template>

<style scoped>
.grid {
  margin-top: 14px;
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 14px;
}

.grid :deep(.chart-card) {
  grid-column: span 6;
}

.grid :deep(.chart-card:nth-child(3)),
.grid :deep(.chart-card:nth-child(4)),
.grid :deep(.chart-card:nth-child(5)) {
  grid-column: span 4;
}

@media (max-width: 1100px) {
  .grid {
    grid-template-columns: 1fr;
  }
  .grid :deep(.chart-card) {
    grid-column: auto;
  }
}
</style>
