import { Component } from 'vue';
import {
  HomeOutlined,
  DatabaseOutlined,
  AppstoreOutlined,
  PlayCircleOutlined,
  LineChartOutlined,
  SettingOutlined,
  ClockCircleOutlined
} from '@ant-design/icons-vue';

export interface MenuItem {
  key: string;
  path: string;
  title: string;
  icon?: Component;
  component: () => Promise<any>;
}

export const menuItems: MenuItem[] = [
  {
    key: 'home',
    path: '/',
    title: '首页',
    icon: HomeOutlined,
    component: () => import('@/views/Home.vue')
  },
  {
    key: 'dataManage',
    path: '/data-manage',
    title: '数据管理',
    icon: DatabaseOutlined,
    component: () => import('@/views/algorithm/DataManager.vue')
  },
  {
    key: 'algorithmManage',
    path: '/algorithm-manage',
    title: '算法列表',
    icon: AppstoreOutlined,
    component: () => import('@/views/algorithm/AlgorithmManager.vue')
  },
  {
    key: 'algorithmExecute',
    path: '/algorithm-execute',
    title: '算法执行',
    icon: PlayCircleOutlined,
    component: () => import('@/views/algorithm/AlgorithmExecutor.vue')
  },
  {
    key: 'resultCompare',
    path: '/result-compare',
    title: '结果对比',
    icon: LineChartOutlined,
    component: () => import('@/views/algorithm/ResultCompare.vue')
  },
  {
    key: 'systemConfig',
    path: '/system-config',
    title: '配置管理',
    icon: SettingOutlined,
    component: () => import('@/views/algorithm/SystemConfig.vue')
  },
  {
    key: 'schedulerManager',
    path: '/system/scheduler',
    title: '定时任务',
    icon: ClockCircleOutlined,
    component: () => import('@/views/system/SchedulerManager.vue')
  }
];
