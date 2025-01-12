import { createRouter, createWebHistory } from 'vue-router';
import Layout from '@/layouts/Layout.vue';

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/Login.vue')
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/views/Register.vue')
  },
  {
    path: '/',
    component: Layout,
    children: [
      {
        path: '',
        name: 'home',
        component: () => import('@/views/Home.vue')
      },
      {
        path: 'data-manage',
        name: 'dataManage',
        component: () => import('@/views/DataManage.vue')
      },
      {
        path: 'algorithm-manage',
        name: 'algorithmManage',
        component: () => import('@/views/AlgorithmManage.vue')
      },
      {
        path: 'algorithm-execute',
        name: 'algorithmExecute',
        component: () => import('@/views/AlgorithmExecute.vue')
      },
      {
        path: 'result-compare',
        name: 'resultCompare',
        component: () => import('@/views/ResultCompare.vue')
      }
    ]
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to, from, next) => {
  const accessToken = localStorage.getItem('accessToken');
  if (to.path !== '/login' && !accessToken) {
    next('/login');
  } else {
    next();
  }
});

export default router;
