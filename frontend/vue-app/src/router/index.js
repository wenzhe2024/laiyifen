import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      redirect: '/scenario1'
    },
    {
      path: '/scenario1',
      name: 'scenario1',
      component: () => import('@/views/Scenario1ViewSimple.vue'),
      meta: { title: '新品提案报告' }
    },
    {
      path: '/scenario2',
      name: 'scenario2',
      component: () => import('@/views/Scenario2View.vue'),
      meta: { title: '商品卖点生成' }
    },
    {
      path: '/scenario3',
      name: 'scenario3',
      component: () => import('@/views/Scenario3View.vue'),
      meta: { title: '商品规格书编写' }
    },
    {
      path: '/scenario4',
      name: 'scenario4',
      component: () => import('@/views/Scenario4View.vue'),
      meta: { title: '商品图片制作' }
    },
    {
      path: '/scenario5',
      name: 'scenario5',
      component: () => import('@/views/Scenario5View.vue'),
      meta: { title: '商品图片审核' }
    },
    {
      path: '/scenario6',
      name: 'scenario6',
      component: () => import('@/views/Scenario6View.vue'),
      meta: { title: 'AI巡店计划' }
    },
    {
      path: '/scenario7',
      name: 'scenario7',
      component: () => import('@/views/Scenario7View.vue'),
      meta: { title: 'AI返图审核' }
    },
    {
      path: '/scenario8',
      name: 'scenario8',
      component: () => import('@/views/Scenario8View.vue'),
      meta: { title: 'AI门店评价' }
    }
  ]
})

export default router

