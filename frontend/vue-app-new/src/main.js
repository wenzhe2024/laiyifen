import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import './assets/main.css'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/scenario1'
    },
    {
      path: '/scenario1',
      component: () => import('./views/Scenario1.vue')
    },
    {
      path: '/scenario2',
      component: () => import('./views/Scenario2.vue')
    },
    {
      path: '/scenario3',
      component: () => import('./views/Scenario3.vue')
    },
    {
      path: '/scenario4',
      component: () => import('./views/Scenario4.vue')
    },
    {
      path: '/scenario5',
      component: () => import('./views/Scenario5.vue')
    },
    {
      path: '/scenario6',
      component: () => import('./views/Scenario6.vue')
    },
    {
      path: '/scenario7',
      component: () => import('./views/Scenario7.vue')
    },
    {
      path: '/scenario8',
      component: () => import('./views/Scenario8.vue')
    }
  ]
})

createApp(App).use(router).mount('#app')

