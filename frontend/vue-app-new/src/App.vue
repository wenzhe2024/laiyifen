<template>
  <div id="app">
    <header class="header">
      <h1>来伊份Demo系统</h1>
    </header>
    <div class="layout">
      <nav class="sidebar">
        <RouterLink to="/scenario1" class="nav-item">
          <i class="fas fa-file-alt"></i> 新品提案报告
        </RouterLink>
        <RouterLink to="/scenario2" class="nav-item">
          <i class="fas fa-lightbulb"></i> 商品卖点生成
        </RouterLink>
        <RouterLink to="/scenario3" class="nav-item">
          <i class="fas fa-book"></i> 商品规格书编写
        </RouterLink>
        <RouterLink to="/scenario4" class="nav-item">
          <i class="fas fa-image"></i> 商品图片制作
        </RouterLink>
        <RouterLink to="/scenario5" class="nav-item">
          <i class="fas fa-check-circle"></i> 商品图片审核
        </RouterLink>
        <RouterLink to="/scenario6" class="nav-item">
          <i class="fas fa-route"></i> AI巡店计划
        </RouterLink>
        <RouterLink to="/scenario7" class="nav-item">
          <i class="fas fa-camera"></i> AI返图审核
        </RouterLink>
        <RouterLink to="/scenario8" class="nav-item">
          <i class="fas fa-star"></i> AI门店评价
        </RouterLink>
      </nav>
      <main class="main">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<script setup>
import { RouterView, RouterLink } from 'vue-router'
</script>

<style>
#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.layout {
  display: flex;
  flex: 1;
}

.sidebar {
  width: 250px;
  background: white;
  box-shadow: 2px 0 8px rgba(0,0,0,0.1);
  padding: 20px 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px 25px;
  color: #333;
  text-decoration: none;
  transition: all 0.3s;
  border-left: 3px solid transparent;
}

.nav-item:hover {
  background: #fff5f5;
  border-left-color: #e60000;
}

.nav-item.router-link-active {
  background: #fff5f5;
  border-left-color: #e60000;
  color: #e60000;
  font-weight: 600;
}

.nav-item i {
  font-size: 18px;
  width: 20px;
  text-align: center;
}

.main {
  flex: 1;
  overflow-y: auto;
}
</style>

