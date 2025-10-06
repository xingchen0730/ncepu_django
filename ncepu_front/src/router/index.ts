import { createRouter, createWebHistory } from 'vue-router';
import Layout from '@/layouts/Layout.vue';
import { menuItems } from '@/config/menu';

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/user/Login.vue')
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/views/user/Register.vue')
  },
  {
    path: '/',
    component: Layout,
    children: menuItems.map((item) => ({
      path: item.path,
      name: item.key,
      component: item.component
    }))
  },
  {
    path: '/execution-history/:id',
    name: 'execution-history',
    component: () => import('@/views/algorithm/ExecutionHistory.vue')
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
