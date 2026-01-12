<template>
  <div class="scenario-container">
    <h1 class="page-title">
      <i class="fas fa-lightbulb"></i>
      商品卖点生成
    </h1>
    <div class="card placeholder">
      <i class="fas fa-construction"></i>
      <p>功能开发中...</p>
    </div>
  </div>
</template>

<style scoped>
.scenario-container {
  max-width: 1400px;
  margin: 0 auto;
}

.page-title {
  font-size: 2rem;
  color: var(--text-dark);
  margin-bottom: 2rem;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.page-title i {
  color: var(--primary-color);
}

.card {
  background-color: var(--white);
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
}

.placeholder {
  text-align: center;
  padding: 5rem 2rem;
  color: var(--text-light);
}

.placeholder i {
  font-size: 4rem;
  margin-bottom: 1rem;
  display: block;
}

.placeholder p {
  font-size: 1.2rem;
  margin: 0;
}
</style>

