import { HomeOutlined, DatabaseOutlined, AppstoreOutlined, PlayCircleOutlined, LineChartOutlined } from '@ant-design/icons-vue';
import type { Component } from 'vue';

export interface MenuItem {
  key: string;
  title: string;
  icon: Component;
  path: string;
}

export const menuItems: MenuItem[] = [
  {
    key: 'home',
    title: '首页',
    icon: HomeOutlined,
    path: '/'
  },
  {
    key: 'data-manage',
    title: '数据管理',
    icon: DatabaseOutlined,
    path: '/data-manage'
  },
  {
    key: 'algorithm-manage',
    title: '算法管理',
    icon: AppstoreOutlined,
    path: '/algorithm-manage'
  },
  {
    key: 'algorithm-execute',
    title: '算法执行',
    icon: PlayCircleOutlined,
    path: '/algorithm-execute'
  },
  {
    key: 'result-compare',
    title: '结果对比',
    icon: LineChartOutlined,
    path: '/result-compare'
  }
];
