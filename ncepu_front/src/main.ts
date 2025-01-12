import { createApp } from 'vue';
import type { App as VueApp } from 'vue';
import App from './App.vue';
import router from './router/index';
import { createPinia } from 'pinia';
import Antd from 'ant-design-vue';
import 'ant-design-vue/dist/reset.css';
import './index.css';
import VChart from 'vue-echarts';

const app: VueApp = createApp(App);

app.use(router);
app.use(createPinia());
app.use(Antd);
app.component('v-chart', VChart);

app.mount('#app');
