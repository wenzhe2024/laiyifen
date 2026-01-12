<template>
  <div class="scenario-container">
    <h1 class="page-title">
      <i class="fas fa-file-alt"></i>
      新品提案报告
    </h1>

    <!-- 文件上传区域 -->
    <div class="card">
      <h3>上传供应商资料</h3>
      
      <!-- 简单的文件上传 -->
      <div 
        class="upload-area"
        :class="{ 'drag-over': isDragOver }"
        @click="$refs.fileInput.click()"
        @dragover.prevent="isDragOver = true"
        @dragleave.prevent="isDragOver = false"
        @drop.prevent="handleDrop"
      >
        <i class="fas fa-cloud-upload-alt"></i>
        <p>点击或拖拽文件到此处上传</p>
        <p class="upload-hint">支持PDF、Word、Excel、图片等格式</p>
        <input 
          ref="fileInput"
          type="file"
          multiple
          @change="handleFileSelect"
          style="display: none"
        >
      </div>

      <!-- 文件列表 -->
      <div v-if="selectedFiles.length > 0" class="file-list">
        <div v-for="(file, index) in selectedFiles" :key="index" class="file-item">
          <i class="fas fa-file"></i>
          <span class="file-name">{{ file.name }}</span>
          <span class="file-size">({{ formatFileSize(file.size) }})</span>
          <button @click="removeFile(index)" class="file-remove">
            <i class="fas fa-times"></i>
          </button>
        </div>
      </div>

      <!-- 上传进度 -->
      <div v-if="uploading" class="upload-progress">
        <div class="progress-header">
          <span>{{ uploadStatus }}</span>
          <span>{{ uploadPercentage }}%</span>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: uploadPercentage + '%' }"></div>
        </div>
      </div>

      <!-- 生成报告按钮 -->
      <button 
        class="btn btn-primary"
        :disabled="fileIds.length === 0 || analyzing"
        @click="generateReport"
      >
        <i class="fas fa-magic"></i> 生成提案报告
      </button>
    </div>

    <!-- 分析加载状态 -->
    <div v-if="analyzing" class="loading-state">
      <div class="spinner"></div>
      <p>正在智能分析产品信息，生成提案报告...</p>
    </div>

    <!-- 报告表单 -->
    <div v-if="showReport" class="report-form card">
      <h2 class="form-title">
        <i class="fas fa-chart-line"></i>
        提案报告
      </h2>

      <div class="form-grid">
        <!-- 基本信息 -->
        <div class="form-section">
          <h3>基本信息</h3>
          <div class="form-row">
            <label>产品名称</label>
            <input v-model="reportData.productName" type="text" class="form-input">
          </div>
          <div class="form-row">
            <label>产品编号</label>
            <input v-model="reportData.productCode" type="text" class="form-input">
          </div>
          <div class="form-row">
            <label>一品多商类型</label>
            <input v-model="reportData.multiMerchantType" type="text" class="form-input">
          </div>
          <div class="form-row">
            <label>品类</label>
            <input v-model="reportData.category" type="text" class="form-input">
          </div>
          <div class="form-row">
            <label>原SAP分类</label>
            <input v-model="reportData.sapCategory" type="text" class="form-input">
          </div>
          <div class="form-row">
            <label>SPU类型</label>
            <input v-model="reportData.spuType" type="text" class="form-input">
          </div>
          <div class="form-row">
            <label>价格</label>
            <input v-model="reportData.price" type="text" class="form-input">
          </div>
          <div class="form-row">
            <label>渠道</label>
            <input v-model="reportData.channel" type="text" class="form-input">
          </div>
        </div>

        <!-- 市场分析 -->
        <div class="form-section full-width">
          <h3>市场分析</h3>
          
          <div class="form-row">
            <label>看行业</label>
            <textarea v-model="reportData.industryAnalysis" class="form-textarea" rows="4"></textarea>
          </div>

          <div class="form-row">
            <label>看竞争</label>
            <textarea v-model="reportData.competitionAnalysis" class="form-textarea" rows="4"></textarea>
          </div>

          <div class="form-row">
            <label>看客户</label>
            <textarea v-model="reportData.customerAnalysis" class="form-textarea" rows="4"></textarea>
          </div>

          <div class="form-row">
            <label>看机会</label>
            <textarea v-model="reportData.opportunityAnalysis" class="form-textarea" rows="4"></textarea>
          </div>

          <div class="form-row">
            <label>市场细分</label>
            <textarea v-model="reportData.marketSegmentation" class="form-textarea" rows="4"></textarea>
          </div>

          <div class="form-row">
            <label>目标市场</label>
            <textarea v-model="reportData.targetMarket" class="form-textarea" rows="4"></textarea>
          </div>

          <div class="form-row">
            <label>定位</label>
            <textarea v-model="reportData.positioning" class="form-textarea" rows="4"></textarea>
          </div>

          <div class="form-row">
            <label>应用场景</label>
            <textarea v-model="reportData.applicationScenario" class="form-textarea" rows="4"></textarea>
          </div>

          <div class="form-row">
            <label>目标用户</label>
            <textarea v-model="reportData.targetUser" class="form-textarea" rows="4"></textarea>
          </div>
        </div>
      </div>

      <div class="form-actions">
        <button class="btn btn-secondary" @click="resetForm">
          <i class="fas fa-redo"></i> 重置
        </button>
        <button class="btn btn-success">
          <i class="fas fa-save"></i> 保存报告
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

// ============= 数据状态 =============
const fileInput = ref(null)
const selectedFiles = ref([])
const fileIds = ref([])
const isDragOver = ref(false)

// 上传相关
const uploading = ref(false)
const uploadStatus = ref('')
const uploadPercentage = ref(0)

// 分析相关
const analyzing = ref(false)
const showReport = ref(false)

// 报告数据
const reportData = ref({
  productName: '',
  productCode: '',
  multiMerchantType: '',
  category: '',
  sapCategory: '',
  spuType: '',
  price: '',
  channel: '',
  industryAnalysis: '',
  competitionAnalysis: '',
  customerAnalysis: '',
  opportunityAnalysis: '',
  marketSegmentation: '',
  targetMarket: '',
  positioning: '',
  applicationScenario: '',
  targetUser: ''
})

// ============= 文件处理函数 =============
const handleFileSelect = async (event) => {
  const files = Array.from(event.target.files)
  selectedFiles.value = [...selectedFiles.value, ...files]
  event.target.value = ''
  
  // 选择文件后立即上传
  await uploadFiles(files)
}

const handleDrop = async (event) => {
  isDragOver.value = false
  const files = Array.from(event.dataTransfer.files)
  selectedFiles.value = [...selectedFiles.value, ...files]
  
  // 拖拽文件后立即上传
  await uploadFiles(files)
}

const removeFile = (index) => {
  selectedFiles.value.splice(index, 1)
}

const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i]
}

// ============= 上传文件到后端 =============
const uploadFiles = async (files) => {
  if (!files || files.length === 0) return
  
  uploading.value = true
  uploadStatus.value = '正在上传文件...'
  uploadPercentage.value = 0

  const formData = new FormData()
  files.forEach(file => {
    formData.append('files', file)
  })

  try {
    // 使用XMLHttpRequest以支持进度监控
    const result = await new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest()

      // 监听上传进度
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
          uploadPercentage.value = Math.round((e.loaded / e.total) * 100)
        }
      })

      // 上传完成
      xhr.addEventListener('load', () => {
        if (xhr.status === 200) {
          const response = JSON.parse(xhr.responseText)
          resolve(response)
        } else {
          reject(new Error(`上传失败: ${xhr.status}`))
        }
      })

      xhr.addEventListener('error', () => reject(new Error('网络错误')))
      xhr.addEventListener('timeout', () => reject(new Error('上传超时')))

      xhr.open('POST', '/api/scenario1/v2/upload')
      xhr.timeout = 60000
      xhr.send(formData)
    })

    if (result.success && result.data && result.data.files) {
      const newFileIds = result.data.files.map(f => f.file_id)
      fileIds.value = [...fileIds.value, ...newFileIds]
      uploadStatus.value = '✓ 文件上传成功'
      console.log('文件已上传到tmp目录，file_ids:', newFileIds)
    }

  } catch (error) {
    console.error('上传失败:', error)
    alert(`文件上传失败: ${error.message}`)
  } finally {
    setTimeout(() => {
      uploading.value = false
    }, 1000)
  }
}

// ============= 生成报告 =============
const generateReport = async () => {
  if (fileIds.value.length === 0) {
    alert('请先上传文件')
    return
  }

  analyzing.value = true

  try {
    // 调用分析接口
    const response = await fetch('/api/scenario1/v2/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        file_ids: fileIds.value,
        use_mock: false
      })
    })

    const result = await response.json()

    if (result.success && result.data) {
      // 填充基本信息
      if (result.data.产品列表 && result.data.产品列表.length > 0) {
        const product = result.data.产品列表[0]
        reportData.value.productName = product.产品名称 || ''
        reportData.value.productCode = product.产品编号 || ''
        reportData.value.multiMerchantType = product.一品多商类型 || ''
        reportData.value.category = product.品类 || ''
        reportData.value.sapCategory = product.原SAP分类 || ''
        reportData.value.spuType = product.SPU类型 || ''
        reportData.value.price = product.价格 || ''
        reportData.value.channel = Array.isArray(product.渠道) 
          ? product.渠道.join(', ') 
          : product.渠道 || ''
      }

      // 填充分析结果
      if (result.data.分析结果) {
        const analysis = result.data.分析结果
        reportData.value.industryAnalysis = analysis.看行业 || ''
        reportData.value.competitionAnalysis = analysis.看竞争 || ''
        reportData.value.customerAnalysis = analysis.看客户 || ''
        reportData.value.opportunityAnalysis = analysis.看机会 || ''
        reportData.value.marketSegmentation = analysis.市场细分 || ''
        reportData.value.targetMarket = analysis.目标市场 || ''
        reportData.value.positioning = analysis.定位 || ''
        reportData.value.applicationScenario = analysis.应用场景 || ''
        reportData.value.targetUser = analysis.目标用户 || ''
      }

      showReport.value = true

      // 滚动到报告区域
      setTimeout(() => {
        document.querySelector('.report-form')?.scrollIntoView({ 
          behavior: 'smooth', 
          block: 'start' 
        })
      }, 300)

    } else {
      throw new Error('分析结果异常')
    }

  } catch (error) {
    console.error('分析失败:', error)
    alert(`生成报告失败: ${error.message}`)
  } finally {
    analyzing.value = false
  }
}

// ============= 重置表单 =============
const resetForm = () => {
  if (confirm('确定要重置所有内容吗？')) {
    selectedFiles.value = []
    fileIds.value = []
    showReport.value = false
    Object.keys(reportData.value).forEach(key => {
      reportData.value[key] = ''
    })
  }
}
</script>

<style scoped>
/* 容器样式 */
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
  margin-bottom: 2rem;
}

.card h3 {
  margin-top: 0;
  margin-bottom: 1.5rem;
  color: var(--text-dark);
}

/* 上传区域样式 */
.upload-area {
  border: 2px dashed var(--border-color);
  border-radius: 8px;
  padding: 3rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background-color: var(--bg-light);
}

.upload-area:hover,
.upload-area.drag-over {
  border-color: var(--primary-color);
  background-color: var(--primary-light);
}

.upload-area i {
  font-size: 3rem;
  color: var(--primary-color);
  margin-bottom: 1rem;
}

.upload-area p {
  color: var(--text-light);
  margin: 0.5rem 0;
}

.upload-hint {
  font-size: 0.9rem;
}

/* 文件列表样式 */
.file-list {
  margin-top: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.file-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  background-color: var(--bg-light);
  border-radius: 4px;
  border: 1px solid var(--border-color);
}

.file-item i.fa-file {
  color: var(--primary-color);
  font-size: 1.2rem;
}

.file-name {
  flex: 1;
  font-weight: 500;
}

.file-size {
  color: var(--text-light);
  font-size: 0.9rem;
}

.file-remove {
  background: none;
  border: none;
  color: var(--text-light);
  cursor: pointer;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  transition: all 0.2s;
}

.file-remove:hover {
  background-color: #ffebee;
  color: #d32f2f;
}

/* 上传进度样式 */
.upload-progress {
  margin: 1.5rem 0;
  padding: 1.5rem;
  background-color: var(--bg-light);
  border-radius: 8px;
  border: 1px solid var(--border-color);
}

.progress-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.8rem;
  font-weight: bold;
  color: var(--text-dark);
}

.progress-bar {
  width: 100%;
  height: 10px;
  background-color: #e0e0e0;
  border-radius: 5px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--primary-color) 0%, var(--accent-color) 100%);
  border-radius: 5px;
  transition: width 0.2s ease-out;
}

/* 按钮样式 */
.btn {
  padding: 0.75rem 2rem;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 1rem;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-primary {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-dark) 100%);
  color: var(--white);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(230, 0, 0, 0.3);
}

.btn-secondary {
  background-color: var(--text-light);
  color: var(--white);
}

.btn-secondary:hover {
  background-color: #757575;
}

.btn-success {
  background: linear-gradient(135deg, var(--success-color) 0%, #45a049 100%);
  color: var(--white);
}

.btn-success:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

/* 加载状态样式 */
.loading-state {
  text-align: center;
  padding: 3rem;
  background-color: var(--bg-light);
  border-radius: 8px;
  margin: 2rem 0;
}

.spinner {
  width: 50px;
  height: 50px;
  margin: 0 auto 1rem;
  border: 4px solid var(--border-color);
  border-top-color: var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 报告表单样式 */
.report-form {
  animation: slideIn 0.5s ease;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.form-title {
  font-size: 1.8rem;
  margin-top: 0;
  margin-bottom: 2rem;
  color: var(--text-dark);
  display: flex;
  align-items: center;
  gap: 1rem;
  border-bottom: 2px solid var(--primary-color);
  padding-bottom: 1rem;
}

.form-title i {
  color: var(--primary-color);
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
  margin-bottom: 2rem;
}

.form-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.form-section.full-width {
  grid-column: 1 / -1;
}

.form-section h3 {
  margin: 0 0 1rem 0;
  color: var(--primary-color);
  font-size: 1.3rem;
  border-left: 4px solid var(--primary-color);
  padding-left: 0.75rem;
}

.form-row {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-row label {
  font-weight: 600;
  color: var(--text-dark);
  font-size: 0.95rem;
}

.form-input,
.form-textarea {
  padding: 0.75rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 1rem;
  font-family: inherit;
  transition: all 0.3s ease;
}

.form-input:focus,
.form-textarea:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(230, 0, 0, 0.1);
}

.form-textarea {
  resize: vertical;
  min-height: 100px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  padding-top: 2rem;
  border-top: 1px solid var(--border-color);
}

@media (max-width: 768px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>

