<template>
  <div class="scenario-container">
    <div class="card">
      <h2>AI巡店规划助手</h2>

      <!-- 门店列表展示 -->
      <div class="stores-section">
        <h3>所有门店</h3>
        <div class="store-select">
          <select v-model="selectedStoreId" @change="onStoreSelect">
            <option value="">-- 选择门店 --</option>
            <option v-for="store in allStores" :key="store.id" :value="store.id">
              {{ store.name }} - {{ store.adname }} ({{ store.store_level }}级, {{ store.revenue }}万)
            </option>
          </select>
        </div>
        
        <div v-if="selectedStore" class="selected-store-info">
          <h4>门店详情</h4>
          <p><strong>名称：</strong>{{ selectedStore.name }}</p>
          <p><strong>地址：</strong>{{ selectedStore.address }}</p>
          <p><strong>区域：</strong>{{ selectedStore.adname }} - {{ selectedStore.business_area }}</p>
          <p><strong>等级：</strong>{{ selectedStore.store_level }}级</p>
          <p><strong>营收：</strong>{{ selectedStore.revenue }}万元</p>
          <p><strong>装修风格：</strong>{{ selectedStore.decoration_style }}</p>
        </div>
      </div>

      <!-- 筛选条件 -->
      <div class="filter-mode">
        <h3>筛选条件</h3>
        
        <div class="form-group">
          <label>营收规模：</label>
          <select v-model="filterParams.revenue_range">
            <option value="">不限</option>
            <option value="<500">小于500万</option>
            <option value="500-1000">500-1000万</option>
            <option value="1000-2000">1000-2000万</option>
            <option value=">2000">大于2000万</option>
          </select>
        </div>

        <div class="form-group">
          <label>门店等级：</label>
          <select v-model="filterParams.store_level">
            <option value="">不限</option>
            <option value="A">A级</option>
            <option value="B">B级</option>
            <option value="C">C级</option>
            <option value="D">D级</option>
          </select>
        </div>

        <div class="form-group">
          <label>装修风格：</label>
          <select v-model="filterParams.decoration_style">
            <option value="">不限</option>
            <option value="现代简约">现代简约</option>
            <option value="传统中式">传统中式</option>
            <option value="温馨家居">温馨家居</option>
            <option value="时尚潮流">时尚潮流</option>
          </select>
        </div>

        <button @click="filterStores" class="btn-primary">筛选门店</button>

        <div v-if="filteredStores.length > 0" class="filtered-results">
          <h4>筛选结果（{{ filteredStores.length }}家）</h4>
          <div class="store-list">
            <div 
              v-for="store in filteredStores" 
              :key="store.id"
              class="store-item"
            >
              <input 
                type="checkbox" 
                :value="store.id" 
                v-model="selectedStoreIds"
              />
              <span>{{ store.name }} - {{ store.adname }} ({{ store.store_level }}级, {{ store.revenue }}万)</span>
            </div>
          </div>

          <!-- 巡店配置 -->
          <div class="tour-config">
            <h4>巡店配置</h4>
            
            <div class="config-row">
              <div class="config-item">
                <label>从哪儿出发：</label>
                <select v-model="tourConfig.start_store_id">
                  <option value="">请选择出发门店</option>
                  <option v-for="store in filteredStores" :key="store.id" :value="store.id">
                    {{ store.name }}
                  </option>
                </select>
              </div>

              <div class="config-item">
                <label>出发时间：</label>
                <select v-model="tourConfig.start_time">
                  <option value="">请选择时间</option>
                  <option value="09:00">上午 09:00</option>
                  <option value="10:00">上午 10:00</option>
                  <option value="11:00">上午 11:00</option>
                  <option value="13:00">下午 13:00</option>
                  <option value="14:00">下午 14:00</option>
                  <option value="15:00">下午 15:00</option>
                  <option value="16:00">下午 16:00</option>
                </select>
              </div>
            </div>

            <div class="config-row">
              <div class="config-item">
                <label>巡检时间：</label>
                <select v-model="tourConfig.total_duration">
                  <option value="">请选择时长</option>
                  <option value="120">2小时</option>
                  <option value="180">3小时</option>
                  <option value="240">4小时</option>
                  <option value="300">5小时</option>
                  <option value="360">6小时</option>
                  <option value="480">8小时</option>
                </select>
              </div>

              <div class="config-item">
                <label>停留时间：</label>
                <select v-model="tourConfig.duration_per_store">
                  <option value="">请选择时长</option>
                  <option value="20">20分钟/店</option>
                  <option value="30">30分钟/店</option>
                  <option value="40">40分钟/店</option>
                  <option value="50">50分钟/店</option>
                  <option value="60">60分钟/店</option>
                </select>
              </div>
            </div>

            <div class="action-button-area">
              <p class="tip-info">
                {{ selectedStoreIds.length > 0 ? `已选择 ${selectedStoreIds.length} 家门店` : `未选择门店将对所有筛选结果（${filteredStores.length}家）生成规划` }}
              </p>
              <button 
                @click="generateSimplePlan" 
                class="btn-generate-plan"
                :disabled="!isConfigComplete"
                :class="{ disabled: !isConfigComplete }"
              >
                AI生成巡店计划
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 加载状态 -->
      <div v-if="isGenerating" class="loading">
        <div class="spinner"></div>
        <p>AI正在生成巡店计划...</p>
      </div>

      <!-- 巡店计划展示 -->
      <div v-if="tourPlan" class="tour-plan-result">
        <h3>巡店规划结果</h3>
        
        <!-- 高德地图 -->
        <div v-if="tourPlan.map_points && tourPlan.map_points.length > 0" class="map-container">
          <div id="amap-container"></div>
        </div>
        
        <div class="plan-text">
          <pre>{{ tourPlan.plan }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API_BASE = 'http://localhost:8000'

// 门店数据
const allStores = ref([])
const selectedStoreId = ref('')
const selectedStore = ref(null)

// 筛选模式
const filterParams = ref({
  revenue_range: '',
  store_level: '',
  decoration_style: ''
})
const filteredStores = ref([])
const selectedStoreIds = ref([])

// 巡店配置
const tourConfig = ref({
  start_store_id: '',
  start_time: '',
  total_duration: '',
  duration_per_store: ''
})

// 结果
const isGenerating = ref(false)
const tourPlan = ref(null)

// 地图实例
let mapInstance = null

// 检查配置是否完整
const isConfigComplete = computed(() => {
  return tourConfig.value.start_store_id !== '' &&
         tourConfig.value.start_time !== '' &&
         tourConfig.value.total_duration !== '' &&
         tourConfig.value.duration_per_store !== ''
})

// 加载所有门店
const loadAllStores = async () => {
  try {
    const response = await axios.get(`${API_BASE}/api/scenario6/stores`)
    if (response.data.success) {
      allStores.value = response.data.data.stores
      console.log('加载门店列表成功:', allStores.value.length)
    }
  } catch (error) {
    console.error('加载门店列表失败:', error)
    alert('加载门店列表失败: ' + (error.response?.data?.detail || error.message))
  }
}

// 选择门店
const onStoreSelect = () => {
  if (selectedStoreId.value) {
    selectedStore.value = allStores.value.find(s => s.id === parseInt(selectedStoreId.value))
  } else {
    selectedStore.value = null
  }
}

// 筛选门店
const filterStores = async () => {
  try {
    const response = await axios.post(`${API_BASE}/api/scenario6/filter-stores`, filterParams.value)
    if (response.data.success) {
      filteredStores.value = response.data.data.stores
      selectedStoreIds.value = []
      tourPlan.value = null // 清空之前的计划
      // 重置配置
      tourConfig.value = {
        start_store_id: '',
        start_time: '',
        total_duration: '',
        duration_per_store: ''
      }
      console.log('筛选到门店:', filteredStores.value.length)
    }
  } catch (error) {
    console.error('筛选门店失败:', error)
    alert('筛选门店失败: ' + (error.response?.data?.detail || error.message))
  }
}

// 生成简化的巡店规划
const generateSimplePlan = async () => {
  if (!isConfigComplete.value) {
    alert('请完成所有配置选项')
    return
  }

  // 如果用户没有选择门店，则使用所有筛选结果
  const storeIdsToUse = selectedStoreIds.value.length > 0 
    ? selectedStoreIds.value 
    : filteredStores.value.map(store => store.id)

  if (storeIdsToUse.length === 0) {
    alert('没有可用的门店')
    return
  }

  isGenerating.value = true
  tourPlan.value = null

  try {
    const response = await axios.post(`${API_BASE}/api/scenario6/generate-simple-plan`, {
      store_ids: storeIdsToUse,
      start_store_id: parseInt(tourConfig.value.start_store_id),
      start_time: tourConfig.value.start_time,
      total_duration: parseInt(tourConfig.value.total_duration),
      duration_per_store: parseInt(tourConfig.value.duration_per_store)
    })

    if (response.data.success) {
      tourPlan.value = response.data.data
      console.log('巡店规划生成成功')
      
      // 滚动到结果区域
      setTimeout(() => {
        const resultElement = document.querySelector('.tour-plan-result')
        if (resultElement) {
          resultElement.scrollIntoView({ behavior: 'smooth', block: 'start' })
        }
        
        // 渲染地图
        renderMap()
      }, 100)
    }
  } catch (error) {
    console.error('生成巡店规划失败:', error)
    alert('生成巡店规划失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    isGenerating.value = false
  }
}

// 渲染高德地图
const renderMap = () => {
  if (!tourPlan.value || !tourPlan.value.map_points || tourPlan.value.map_points.length === 0) {
    console.log('没有地图数据')
    return
  }

  // 确保AMap已加载
  if (typeof AMap === 'undefined') {
    console.error('高德地图未加载')
    return
  }

  // 销毁旧地图
  if (mapInstance) {
    mapInstance.destroy()
  }

  const points = tourPlan.value.map_points
  console.log('渲染地图，点数量:', points.length)

  // 创建地图
  mapInstance = new AMap.Map('amap-container', {
    zoom: 11,
    center: [points[0].lng, points[0].lat]
  })

  // 添加标记点
  points.forEach((point, index) => {
    let iconUrl = ''
    let labelContent = ''
    
    if (point.type === 'start') {
      iconUrl = 'https://webapi.amap.com/theme/v1.3/markers/n/start.png'
      labelContent = '出发'
    } else if (point.type === 'end') {
      iconUrl = 'https://webapi.amap.com/theme/v1.3/markers/n/end.png'
      labelContent = '终点'
    } else {
      iconUrl = `https://webapi.amap.com/theme/v1.3/markers/n/mark_b${index}.png`
      labelContent = `${index}`
    }

    const marker = new AMap.Marker({
      position: [point.lng, point.lat],
      title: point.name,
      icon: iconUrl,
      offset: new AMap.Pixel(-13, -30)
    })

    // 添加信息窗口
    const infoWindow = new AMap.InfoWindow({
      content: `
        <div style="padding: 10px;">
          <h4 style="margin: 0 0 8px 0; color: #333;">${point.name}</h4>
          <p style="margin: 4px 0; font-size: 13px; color: #666;">${point.address}</p>
          ${point.stay_time ? `<p style="margin: 4px 0; font-size: 13px; color: #1890ff;">停留时间: ${point.stay_time}分钟</p>` : ''}
        </div>
      `,
      offset: new AMap.Pixel(0, -30)
    })

    marker.on('click', () => {
      infoWindow.open(mapInstance, marker.getPosition())
    })

    mapInstance.add(marker)
  })

  // 绘制路线
  if (points.length > 1) {
    const path = points.map(p => [p.lng, p.lat])
    
    const polyline = new AMap.Polyline({
      path: path,
      strokeColor: '#1890ff',
      strokeWeight: 5,
      strokeOpacity: 0.8,
      showDir: true
    })
    
    mapInstance.add(polyline)
    
    // 自动调整视野
    mapInstance.setFitView()
  }
}

// 加载高德地图API
const loadAmapScript = () => {
  return new Promise((resolve, reject) => {
    if (typeof AMap !== 'undefined') {
      resolve()
      return
    }

    window._AMapSecurityConfig = {
      securityJsCode: '9ea8585a52377d707deb641275398ddb'
    }

    const script = document.createElement('script')
    script.src = 'https://webapi.amap.com/maps?v=2.0&key=9ea8585a52377d707deb641275398ddb'
    script.async = true
    script.onload = resolve
    script.onerror = reject
    document.head.appendChild(script)
  })
}

// 组件挂载时加载门店
onMounted(async () => {
  loadAllStores()
  
  // 加载高德地图
  try {
    await loadAmapScript()
    console.log('高德地图加载成功')
  } catch (error) {
    console.error('高德地图加载失败:', error)
  }
})
</script>

<style scoped>
.scenario-container {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

h2 {
  margin-top: 0;
  margin-bottom: 24px;
  color: #1f2937;
}

h3 {
  margin-top: 32px;
  margin-bottom: 16px;
  color: #374151;
  font-size: 18px;
}

h4 {
  margin-top: 20px;
  margin-bottom: 12px;
  color: #4b5563;
  font-size: 16px;
}

.stores-section {
  margin-bottom: 32px;
}

.store-select select {
  width: 100%;
  padding: 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
}

.selected-store-info {
  margin-top: 16px;
  padding: 16px;
  background: #f9fafb;
  border-radius: 6px;
}

.selected-store-info p {
  margin: 8px 0;
  font-size: 14px;
  color: #374151;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-weight: 500;
  font-size: 14px;
  color: #374151;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}

.btn-primary {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 12px 32px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
  margin-top: 16px;
}

.btn-primary:hover {
  background: #2563eb;
}

.btn-generate {
  background: white;
  color: #667eea;
  font-size: 18px;
  padding: 14px 48px;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.btn-generate:hover {
  background: #f0f0f0;
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
}

.filtered-results {
  margin-top: 24px;
  padding: 16px;
  background: #f9fafb;
  border-radius: 6px;
}

.store-list {
  max-height: 300px;
  overflow-y: auto;
  margin-bottom: 16px;
}

.store-item {
  padding: 10px;
  margin: 8px 0;
  background: white;
  border-radius: 4px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.store-item input[type="checkbox"] {
  width: auto;
  cursor: pointer;
}

.tour-config {
  margin-top: 24px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}

.tour-config h4 {
  margin-top: 0;
  margin-bottom: 16px;
  color: #334155;
}

.config-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

.config-item {
  display: flex;
  flex-direction: column;
}

.config-item label {
  font-size: 14px;
  font-weight: 500;
  color: #475569;
  margin-bottom: 8px;
}

.config-item select {
  padding: 10px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  font-size: 14px;
  background: white;
  cursor: pointer;
}

.config-item select:focus {
  outline: none;
  border-color: #3b82f6;
}

.action-button-area {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e2e8f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.tip-info {
  color: #64748b;
  font-size: 14px;
  margin: 0;
}

.btn-generate-plan {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 10px 24px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-generate-plan:hover:not(.disabled) {
  background: #2563eb;
}

.btn-generate-plan.disabled {
  background: #cbd5e1;
  cursor: not-allowed;
  opacity: 0.6;
}

.action-section {
  margin-top: 24px;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 8px;
  text-align: center;
}

.selected-count {
  color: white;
  font-size: 16px;
  font-weight: 500;
  margin: 0 0 16px 0;
}

.tip-text {
  color: rgba(255, 255, 255, 0.9);
  font-size: 13px;
  margin: 12px 0 0 0;
  font-style: italic;
}

.time-settings {
  margin-top: 24px;
  padding: 20px;
  background: #eff6ff;
  border-radius: 6px;
  border: 2px solid #3b82f6;
}

.loading {
  text-align: center;
  padding: 40px;
}

.spinner {
  border: 4px solid #f3f4f6;
  border-top: 4px solid #3b82f6;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.tour-plan-result {
  margin-top: 32px;
  padding: 20px;
  background: #f0fdf4;
  border-radius: 8px;
  border: 2px solid #10b981;
}

.map-container {
  margin-bottom: 24px;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

#amap-container {
  width: 100%;
  height: 500px;
}

.plan-text {
  padding: 20px;
  background: white;
  border-radius: 6px;
  margin-bottom: 0;
}

.plan-text pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: inherit;
  font-size: 14px;
  line-height: 1.8;
  margin: 0;
  color: #374151;
}
</style>
