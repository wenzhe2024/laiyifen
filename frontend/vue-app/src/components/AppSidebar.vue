<template>
  <aside class="sidebar">
    <nav class="nav-menu">
      <RouterLink 
        v-for="item in menuItems" 
        :key="item.path"
        :to="item.path"
        class="nav-item"
        :class="{ active: currentRoute === item.path }"
      >
        <i :class="item.icon"></i>
        <span>{{ item.title }}</span>
      </RouterLink>
    </nav>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const currentRoute = computed(() => route.path)

const menuItems = [
  { path: '/scenario1', title: '新品提案报告', icon: 'fas fa-file-alt' },
  { path: '/scenario2', title: '商品卖点生成', icon: 'fas fa-lightbulb' },
  { path: '/scenario3', title: '商品规格书编写', icon: 'fas fa-book' },
  { path: '/scenario4', title: '商品图片制作', icon: 'fas fa-image' },
  { path: '/scenario5', title: '商品图片审核', icon: 'fas fa-check-circle' },
  { path: '/scenario6', title: 'AI巡店计划', icon: 'fas fa-route' },
  { path: '/scenario7', title: 'AI返图审核', icon: 'fas fa-camera' },
  { path: '/scenario8', title: 'AI门店评价', icon: 'fas fa-star' }
]
</script>

<style scoped>
.sidebar {
  width: 250px;
  background-color: var(--white);
  box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
  overflow-y: auto;
}

.nav-menu {
  padding: 1rem 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 1.5rem;
  color: var(--text-dark);
  text-decoration: none;
  transition: all 0.3s ease;
  border-left: 3px solid transparent;
}

.nav-item:hover {
  background-color: var(--primary-light);
  border-left-color: var(--primary-color);
}

.nav-item.active {
  background-color: var(--primary-light);
  border-left-color: var(--primary-color);
  color: var(--primary-color);
  font-weight: 600;
}

.nav-item i {
  font-size: 1.2rem;
  width: 1.5rem;
  text-align: center;
}

.nav-item span {
  flex: 1;
}
</style>

