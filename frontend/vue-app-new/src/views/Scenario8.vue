<template>
  <div class="container">
    <!-- 统计概览卡片 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon">
          <i class="fas fa-store"></i>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ statistics.total_stores }}</div>
          <div class="stat-label">总门店数</div>
        </div>
      </div>
      
      <div class="stat-card level-a">
        <div class="stat-icon">
          <i class="fas fa-star"></i>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ statistics.a_level_count }}</div>
          <div class="stat-label">A级门店 ({{ statistics.a_level_percent }}%)</div>
        </div>
      </div>
      
      <div class="stat-card level-b">
        <div class="stat-icon">
          <i class="fas fa-certificate"></i>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ statistics.b_level_count }}</div>
          <div class="stat-label">B级门店 ({{ statistics.b_level_percent }}%)</div>
        </div>
      </div>
      
      <div class="stat-card level-c">
        <div class="stat-icon">
          <i class="fas fa-exclamation-triangle"></i>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ statistics.c_level_count }}</div>
          <div class="stat-label">C级门店 ({{ statistics.c_level_percent }}%)</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon">
          <i class="fas fa-chart-line"></i>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ statistics.average_score }}</div>
          <div class="stat-label">平均得分</div>
        </div>
      </div>
    </div>

    <!-- 门店列表 -->
    <div class="card">
      <div class="card-header">
        <h2>
          <i class="fas fa-store-alt"></i>
          门店评价列表
        </h2>
        <div class="filters">
          <select v-model="filterLevel" @change="applyFilters">
            <option value="all">全部等级</option>
            <option value="A">A级门店</option>
            <option value="B">B级门店</option>
            <option value="C">C级门店</option>
          </select>
          <input 
            v-model="searchKeyword" 
            @input="applyFilters"
            type="text" 
            placeholder="搜索门店名称..."
            class="search-input"
          >
        </div>
      </div>

      <div v-if="loading" class="loading">
        <div class="spinner"></div>
        <p>加载中...</p>
      </div>

      <div v-else class="stores-grid">
        <div 
          v-for="store in filteredStores" 
          :key="store.id"
          class="store-card"
          :class="`level-${store.level.toLowerCase()}`"
          @click="viewStoreDetail(store.id)"
        >
          <div class="store-level-badge" :class="`badge-${store.level.toLowerCase()}`">
            {{ store.level }}级
          </div>
          
          <div class="store-info">
            <h3>{{ store.name }}</h3>
            <div class="store-location">
              <i class="fas fa-map-marker-alt"></i>
              {{ store.adname || store.business_area || '北京' }}
            </div>
            <div class="store-address">{{ truncateAddress(store.location) }}</div>
          </div>
          
          <div class="store-score">
            <div class="score-circle" :class="`score-${store.level.toLowerCase()}`">
              <span class="score-value">{{ store.score }}</span>
              <span class="score-label">综合得分</span>
            </div>
          </div>
          
          <div class="store-metrics-preview">
            <div 
              v-for="(value, idx) in store.metrics_preview" 
              :key="idx"
              class="metric-bar"
            >
              <div class="metric-label">{{ metricLabels[idx] }}</div>
              <div class="metric-progress">
                <div 
                  class="metric-fill" 
                  :style="{ width: value + '%' }"
                  :class="getMetricClass(value)"
                ></div>
                <span class="metric-value">{{ value }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 门店详情弹窗 -->
    <div v-if="showDetail" class="modal-overlay" @click="closeDetail">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2>
            <i class="fas fa-store"></i>
            {{ currentStore.name }}
          </h2>
          <button class="close-btn" @click="closeDetail">
            <i class="fas fa-times"></i>
          </button>
        </div>

        <div class="modal-body">
          <!-- 基本信息 -->
          <div class="detail-section">
            <div class="detail-info-grid">
              <div class="info-item">
                <label>门店等级</label>
                <span class="level-badge" :class="`badge-${currentStore.level?.toLowerCase()}`">
                  {{ currentStore.level }}级
                </span>
              </div>
              <div class="info-item">
                <label>综合得分</label>
                <span class="score-badge" :class="`score-${currentStore.level?.toLowerCase()}`">
                  {{ currentStore.score }}分
                </span>
              </div>
              <div class="info-item full-width">
                <label>门店位置</label>
                <span>{{ currentStore.address || currentStore.location }}</span>
              </div>
            </div>
          </div>

          <!-- 雷达图和详细指标 -->
          <div class="detail-section">
            <h3>多维度评分分析</h3>
            <div class="charts-container">
              <!-- 雷达图 -->
              <div class="chart-wrapper">
                <canvas ref="radarChart"></canvas>
              </div>
              
              <!-- 详细指标 -->
              <div class="metrics-detail">
                <div 
                  v-for="(label, idx) in metricLabels" 
                  :key="idx"
                  class="metric-item"
                >
                  <div class="metric-header">
                    <span class="metric-name">
                      <i :class="getMetricIcon(label)"></i>
                      {{ label }}
                    </span>
                    <span 
                      class="metric-score"
                      :class="getMetricClass(currentStore.metrics?.[idx])"
                    >
                      {{ currentStore.metrics?.[idx] || 0 }}分
                    </span>
                  </div>
                  <div class="metric-bar-large">
                    <div 
                      class="metric-fill" 
                      :style="{ width: (currentStore.metrics?.[idx] || 0) + '%' }"
                      :class="getMetricClass(currentStore.metrics?.[idx])"
                    ></div>
                  </div>
                  <!-- 评分理由说明 -->
                  <div v-if="currentStore.metric_reasons && currentStore.metric_reasons[label]" class="metric-reason">
                    <i class="fas fa-info-circle"></i>
                    <span>{{ currentStore.metric_reasons[label] }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 经营建议 -->
          <div class="detail-section">
            <h3>
              <i class="fas fa-lightbulb"></i>
              AI 经营建议
            </h3>
            
            <div v-if="loadingSuggestion" class="loading-suggestion">
              <div class="spinner-small"></div>
              <p>AI正在分析中...</p>
            </div>
            
            <div v-else-if="currentStore.suggestion" class="suggestion-content">
              <div v-html="formatSuggestion(currentStore.suggestion)"></div>
            </div>
            
            <div v-else class="suggestion-actions">
              <button @click="generateSuggestion(false)" class="btn-primary">
                <i class="fas fa-robot"></i>
                生成AI建议
              </button>
              <button @click="generateSuggestion(true)" class="btn-secondary">
                <i class="fas fa-bolt"></i>
                快速生成（Mock）
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, nextTick } from 'vue'
import axios from 'axios'
import Chart from 'chart.js/auto'

// 状态
const loading = ref(true)
const loadingSuggestion = ref(false)
const stores = ref([])
const statistics = ref({
  total_stores: 0,
  a_level_count: 0,
  b_level_count: 0,
  c_level_count: 0,
  a_level_percent: 0,
  b_level_percent: 0,
  c_level_percent: 0,
  average_score: 0
})
const showDetail = ref(false)
const currentStore = ref({})
const radarChart = ref(null)
const chartInstance = ref(null)

// 筛选
const filterLevel = ref('all')
const searchKeyword = ref('')

// 指标标签
const metricLabels = ['巡检记录', '盈利状况', '店铺评分', '租金成本', '运营效率', '位置优势']

// 筛选后的门店列表
const filteredStores = computed(() => {
  let result = stores.value

  // 按等级筛选
  if (filterLevel.value !== 'all') {
    result = result.filter(s => s.level === filterLevel.value)
  }

  // 按关键词搜索
  if (searchKeyword.value.trim()) {
    const keyword = searchKeyword.value.trim().toLowerCase()
    result = result.filter(s => 
      s.name.toLowerCase().includes(keyword) ||
      s.location.toLowerCase().includes(keyword)
    )
  }

  return result
})

// 加载门店列表
const loadStores = async () => {
  loading.value = true
  try {
    const response = await axios.get('http://localhost:8000/api/scenario8/stores')
    if (response.data.success) {
      stores.value = response.data.data.stores
    }
  } catch (error) {
    console.error('加载门店列表失败:', error)
    alert('加载失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
  }
}

// 加载统计信息
const loadStatistics = async () => {
  try {
    const response = await axios.get('http://localhost:8000/api/scenario8/statistics')
    if (response.data.success) {
      statistics.value = response.data.data
    }
  } catch (error) {
    console.error('加载统计信息失败:', error)
  }
}

// 查看门店详情
const viewStoreDetail = async (storeId) => {
  try {
    const response = await axios.get(`http://localhost:8000/api/scenario8/store/${storeId}`)
    if (response.data.success) {
      currentStore.value = response.data.data
      showDetail.value = true
      
      // 等待DOM更新后绘制雷达图
      await nextTick()
      drawRadarChart()
    }
  } catch (error) {
    console.error('加载门店详情失败:', error)
    alert('加载失败: ' + (error.response?.data?.detail || error.message))
  }
}

// 生成经营建议
const generateSuggestion = async (useMock = false) => {
  loadingSuggestion.value = true
  try {
    const response = await axios.post(
      `http://localhost:8000/api/scenario8/evaluate/${currentStore.value.id}?use_mock=${useMock}`
    )
    if (response.data.success) {
      currentStore.value = response.data.data
    }
  } catch (error) {
    console.error('生成建议失败:', error)
    alert('生成失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    loadingSuggestion.value = false
  }
}

// 绘制雷达图
const drawRadarChart = () => {
  if (!radarChart.value) return

  // 销毁旧图表
  if (chartInstance.value) {
    chartInstance.value.destroy()
  }

  const ctx = radarChart.value.getContext('2d')
  
  chartInstance.value = new Chart(ctx, {
    type: 'radar',
    data: {
      labels: metricLabels,
      datasets: [{
        label: '得分',
        data: currentStore.value.metrics || [0, 0, 0, 0, 0, 0],
        backgroundColor: 'rgba(230, 0, 0, 0.2)',
        borderColor: 'rgba(230, 0, 0, 1)',
        borderWidth: 2,
        pointBackgroundColor: 'rgba(230, 0, 0, 1)',
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: 'rgba(230, 0, 0, 1)',
        pointRadius: 4,
        pointHoverRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      scales: {
        r: {
          beginAtZero: true,
          max: 100,
          min: 0,
          ticks: {
            stepSize: 20,
            font: {
              size: 12
            }
          },
          pointLabels: {
            font: {
              size: 13,
              weight: 'bold'
            }
          }
        }
      },
      plugins: {
        legend: {
          display: false
        }
      }
    }
  })
}

// 关闭详情
const closeDetail = () => {
  showDetail.value = false
  currentStore.value = {}
  if (chartInstance.value) {
    chartInstance.value.destroy()
    chartInstance.value = null
  }
}

// 应用筛选
const applyFilters = () => {
  // 触发computed重新计算
}

// 截断地址
const truncateAddress = (address) => {
  if (!address) return ''
  return address.length > 40 ? address.substring(0, 40) + '...' : address
}

// 获取指标样式类
const getMetricClass = (value) => {
  if (value >= 85) return 'metric-high'
  if (value >= 70) return 'metric-medium'
  return 'metric-low'
}

// 获取指标图标
const getMetricIcon = (label) => {
  const iconMap = {
    '巡检记录': 'fas fa-clipboard-check',
    '盈利状况': 'fas fa-dollar-sign',
    '店铺评分': 'fas fa-star',
    '租金成本': 'fas fa-building',
    '运营效率': 'fas fa-tachometer-alt',
    '位置优势': 'fas fa-map-marker-alt'
  }
  return iconMap[label] || 'fas fa-chart-bar'
}

// 格式化建议文本
const formatSuggestion = (text) => {
  if (!text) return ''
  
  // 将markdown格式的文本转换为HTML
  let html = text
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n\n/g, '</p><p>')
    .replace(/\n/g, '<br>')
    .replace(/^(.+?)$/gm, '<p>$1</p>')
  
  return html
}

// 组件挂载时加载数据
onMounted(() => {
  loadStores()
  loadStatistics()
})
</script>

<style scoped>
.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

/* 统计卡片 */
.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  display: flex;
  align-items: center;
  gap: 20px;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f5f5;
  color: #e60000;
  font-size: 28px;
}

.stat-card.level-a .stat-icon {
  background: #d4edda;
  color: #28a745;
}

.stat-card.level-b .stat-icon {
  background: #fff3cd;
  color: #ffc107;
}

.stat-card.level-c .stat-icon {
  background: #f8d7da;
  color: #dc3545;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #333;
  line-height: 1;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

/* 卡片 */
.card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.card-header {
  padding: 25px 30px;
  border-bottom: 2px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 15px;
}

.card-header h2 {
  margin: 0;
  color: #e60000;
  font-size: 24px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.filters {
  display: flex;
  gap: 15px;
  align-items: center;
}

.filters select,
.search-input {
  padding: 10px 15px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.filters select:focus,
.search-input:focus {
  border-color: #e60000;
}

.search-input {
  width: 250px;
}

/* 门店网格 */
.stores-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
  padding: 25px;
}

.store-card {
  background: white;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
  overflow: hidden;
}

.store-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 20px rgba(0,0,0,0.15);
  border-color: #e60000;
}

.store-card.level-a {
  border-left: 4px solid #28a745;
}

.store-card.level-b {
  border-left: 4px solid #ffc107;
}

.store-card.level-c {
  border-left: 4px solid #dc3545;
}

.store-level-badge {
  position: absolute;
  top: 15px;
  right: 15px;
  padding: 5px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: bold;
  color: white;
}

.badge-a {
  background: #28a745;
}

.badge-b {
  background: #ffc107;
}

.badge-c {
  background: #dc3545;
}

.store-info h3 {
  margin: 0 0 10px 0;
  font-size: 18px;
  color: #333;
  padding-right: 60px;
}

.store-location {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
  font-size: 14px;
  margin-bottom: 5px;
}

.store-location i {
  color: #e60000;
}

.store-address {
  font-size: 13px;
  color: #999;
  margin-bottom: 15px;
  line-height: 1.4;
}

.store-score {
  display: flex;
  justify-content: center;
  margin: 20px 0;
}

.score-circle {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border: 4px solid;
  background: #f9f9f9;
}

.score-circle.score-a {
  border-color: #28a745;
  color: #28a745;
}

.score-circle.score-b {
  border-color: #ffc107;
  color: #ffc107;
}

.score-circle.score-c {
  border-color: #dc3545;
  color: #dc3545;
}

.score-value {
  font-size: 32px;
  font-weight: bold;
  line-height: 1;
}

.score-label {
  font-size: 12px;
  margin-top: 5px;
}

.store-metrics-preview {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metric-bar {
  display: flex;
  align-items: center;
  gap: 10px;
}

.metric-label {
  font-size: 12px;
  color: #666;
  width: 70px;
  flex-shrink: 0;
}

.metric-progress {
  flex: 1;
  height: 20px;
  background: #f0f0f0;
  border-radius: 10px;
  position: relative;
  overflow: hidden;
}

.metric-fill {
  height: 100%;
  border-radius: 10px;
  transition: width 0.3s;
}

.metric-fill.metric-high {
  background: linear-gradient(90deg, #28a745, #20c997);
}

.metric-fill.metric-medium {
  background: linear-gradient(90deg, #ffc107, #fd7e14);
}

.metric-fill.metric-low {
  background: linear-gradient(90deg, #dc3545, #e83e8c);
}

.metric-value {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 11px;
  font-weight: bold;
  color: #333;
}

/* 加载状态 */
.loading {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

.spinner {
  border: 4px solid #f3f3f3;
  border-top: 4px solid #e60000;
  border-radius: 50%;
  width: 50px;
  height: 50px;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 模态框 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal-content {
  background: white;
  border-radius: 12px;
  max-width: 1200px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  padding: 25px 30px;
  border-bottom: 2px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h2 {
  margin: 0;
  color: #e60000;
  font-size: 24px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  color: #999;
  cursor: pointer;
  padding: 5px 10px;
  transition: color 0.2s;
}

.close-btn:hover {
  color: #e60000;
}

.modal-body {
  padding: 30px;
  overflow-y: auto;
  flex: 1;
}

.detail-section {
  margin-bottom: 35px;
}

.detail-section h3 {
  margin: 0 0 20px 0;
  color: #333;
  font-size: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-bottom: 2px solid #e60000;
  padding-bottom: 10px;
}

.detail-info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-item.full-width {
  grid-column: 1 / -1;
}

.info-item label {
  font-size: 14px;
  color: #666;
  font-weight: 500;
}

.info-item span {
  font-size: 16px;
  color: #333;
}

.level-badge,
.score-badge {
  display: inline-block;
  padding: 6px 14px;
  border-radius: 20px;
  font-weight: bold;
  font-size: 16px;
}

.level-badge.badge-a {
  background: #d4edda;
  color: #28a745;
}

.level-badge.badge-b {
  background: #fff3cd;
  color: #856404;
}

.level-badge.badge-c {
  background: #f8d7da;
  color: #dc3545;
}

.score-badge {
  background: #e60000;
  color: white;
}

.score-badge.score-a {
  background: #28a745;
}

.score-badge.score-b {
  background: #ffc107;
}

.score-badge.score-c {
  background: #dc3545;
}

/* 图表容器 */
.charts-container {
  display: grid;
  grid-template-columns: 400px 1fr;
  gap: 40px;
  align-items: start;
}

.chart-wrapper {
  background: #f9f9f9;
  padding: 30px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.chart-wrapper canvas {
  max-width: 100%;
  height: auto !important;
}

.metrics-detail {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.metric-item {
  background: #f9f9f9;
  padding: 20px;
  border-radius: 8px;
  transition: all 0.3s;
}

.metric-item:hover {
  background: #f0f0f0;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.metric-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.metric-name {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  display: flex;
  align-items: center;
  gap: 8px;
}

.metric-name i {
  color: #e60000;
  font-size: 16px;
}

.metric-score {
  font-size: 18px;
  font-weight: bold;
}

.metric-score.metric-high {
  color: #28a745;
}

.metric-score.metric-medium {
  color: #ffc107;
}

.metric-score.metric-low {
  color: #dc3545;
}

.metric-bar-large {
  height: 12px;
  background: #e0e0e0;
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 12px;
}

.metric-reason {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px;
  background: white;
  border-radius: 6px;
  border-left: 3px solid #e60000;
  margin-top: 12px;
  font-size: 13px;
  line-height: 1.6;
  color: #555;
}

.metric-reason i {
  color: #e60000;
  margin-top: 3px;
  flex-shrink: 0;
}

.metric-reason span {
  flex: 1;
}

/* 建议内容 */
.suggestion-content {
  background: #f9f9f9;
  padding: 25px;
  border-radius: 8px;
  line-height: 1.8;
  font-size: 15px;
  color: #333;
}

.suggestion-content :deep(p) {
  margin: 0 0 15px 0;
}

.suggestion-content :deep(strong) {
  color: #e60000;
  font-weight: 600;
}

.loading-suggestion {
  text-align: center;
  padding: 40px;
  color: #999;
}

.spinner-small {
  border: 3px solid #f3f3f3;
  border-top: 3px solid #e60000;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  animation: spin 1s linear infinite;
  margin: 0 auto 15px;
}

.suggestion-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
  padding: 30px 0;
}

.btn-primary,
.btn-secondary {
  padding: 12px 30px;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: all 0.3s;
}

.btn-primary {
  background: #e60000;
  color: white;
}

.btn-primary:hover {
  background: #cc0000;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(230, 0, 0, 0.3);
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background: #5a6268;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(108, 117, 125, 0.3);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .charts-container {
    grid-template-columns: 1fr;
  }
  
  .chart-wrapper {
    max-width: 400px;
    margin: 0 auto;
  }
}

@media (max-width: 768px) {
  .stats-cards {
    grid-template-columns: 1fr;
  }
  
  .stores-grid {
    grid-template-columns: 1fr;
  }
  
  .card-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .filters {
    width: 100%;
    flex-direction: column;
  }
  
  .search-input {
    width: 100%;
  }
  
  .modal-content {
    margin: 10px;
    max-height: 95vh;
  }
  
  .detail-info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
