<template>
  <div class="grid-container">
    <div class="grid-item">
      <a-card title="loss">
        <v-chart :option="option" autoresize class="chart" />
      </a-card>
    </div>
    <div class="grid-item">
      <a-card title="acc">
        <v-chart :option="option" autoresize class="chart" />
      </a-card>
    </div>
    <div class="grid-item-wide">
      <a-card title="confusion matrix">
        <v-chart :option="option" autoresize class="chart" />
      </a-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { use } from 'echarts/core';
import { CanvasRenderer } from 'echarts/renderers';
import { LineChart } from 'echarts/charts';
import { GridComponent, TooltipComponent, LegendComponent, TitleComponent } from 'echarts/components';
import VChart from 'vue-echarts';

// 注册 ECharts 组件
use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent, TitleComponent]);

const option = {
  xAxis: {
    type: 'category',
    data: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
  },
  yAxis: {
    type: 'value'
  },
  series: [
    {
      data: [150, 230, 224, 218, 135, 147, 260],
      type: 'line'
    }
  ]
};

const props = defineProps<{
  value?: String;
}>();
</script>

<style scoped>
.grid-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: auto auto;
  gap: 16px;
  width: 100%;
}

.grid-item {
  grid-column: span 1;
}

.grid-item-wide {
  grid-column: span 2;
}

.chart {
  height: 400px;
  width: 100%;
}

:deep(.ant-card-body) {
  padding: 12px;
}
</style>
