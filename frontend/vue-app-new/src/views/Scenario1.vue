<template>
  <div class="container">
    <!-- 文件上传 -->
    <div class="card">
      <h2>上传供应商资料</h2>
      <div class="upload-area" @click="$refs.fileInput.click()">
        <i class="fas fa-cloud-upload-alt"></i>
        <p>点击选择文件</p>
        <input ref="fileInput" type="file" multiple @change="handleFileSelect" style="display:none">
      </div>

      <div v-if="files.length > 0" class="file-list">
        <div v-for="(file, i) in files" :key="i" class="file-item">
          <span>{{ file.name }}</span>
          <button @click="files.splice(i, 1)">删除</button>
        </div>
      </div>

      <div v-if="uploading" class="progress">
        上传中... {{ uploadPercent }}%
      </div>

      <button @click="generateReport" :disabled="!fileIds.length || analyzing">
        生成提案报告
      </button>
    </div>

    <!-- 加载状态 -->
    <div v-if="analyzing" class="loading">
      <div class="spinner"></div>
      <p>正在分析中，请稍候...</p>
    </div>

    <!-- 报告表单 -->
    <div v-if="showReport" class="card report">
      <h2>提案报告</h2>
      
      <!-- 产品列表表格 -->
      <div class="products-section">
        <h3>产品列表</h3>
        <table class="products-table">
          <thead>
            <tr>
              <th>产品名称</th>
              <th>产品编号</th>
              <th>一品多商类型</th>
              <th>品类</th>
              <th>原SAP分类</th>
              <th>SPU类型</th>
              <th>价格</th>
              <th>渠道</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(product, index) in productList" :key="index">
              <td>{{ product.产品名称 }}</td>
              <td>{{ product.产品编号 }}</td>
              <td>{{ product.一品多商类型 }}</td>
              <td>{{ product.品类 }}</td>
              <td>{{ product.原SAP分类 }}</td>
              <td>{{ product.SPU类型 }}</td>
              <td>{{ product.价格 }}</td>
              <td>{{ Array.isArray(product.渠道) ? product.渠道.join(', ') : product.渠道 }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <h3>市场分析</h3>

      <div class="form-group">
        <label>看行业</label>
        <textarea v-model="report.industryAnalysis" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>看竞争</label>
        <textarea v-model="report.competitionAnalysis" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>看客户</label>
        <textarea v-model="report.customerAnalysis" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>看机会</label>
        <textarea v-model="report.opportunityAnalysis" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>市场细分</label>
        <textarea v-model="report.marketSegmentation" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>目标市场</label>
        <textarea v-model="report.targetMarket" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>定位</label>
        <textarea v-model="report.positioning" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>应用场景</label>
        <textarea v-model="report.applicationScenario" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>目标用户</label>
        <textarea v-model="report.targetUser" rows="4"></textarea>
      </div>

      <button @click="reset">重置</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

// 状态
const fileInput = ref(null)
const files = ref([])
const fileIds = ref([])
const uploading = ref(false)
const uploadPercent = ref(0)
const analyzing = ref(false)
const showReport = ref(false)

// 产品列表（用于表格展示）
const productList = ref([])

// 分析结果（其他字段）
const report = ref({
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

// 选择文件后立即上传
const handleFileSelect = async (e) => {
  const newFiles = Array.from(e.target.files)
  files.value = [...files.value, ...newFiles]
  e.target.value = ''
  
  if (newFiles.length > 0) {
    await uploadFiles(newFiles)
  }
}

// 上传文件到后端 - 直接用完整URL
const uploadFiles = async (filesToUpload) => {
  uploading.value = true
  uploadPercent.value = 0

  const formData = new FormData()
  filesToUpload.forEach(file => {
    console.log('添加文件:', file.name, file.size)
    formData.append('files', file)
  })

  try {
    console.log('开始上传...')
    const response = await axios.post('http://localhost:8000/api/scenario1/v2/upload', formData, {
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total) {
          uploadPercent.value = Math.round((progressEvent.loaded / progressEvent.total) * 100)
        }
      }
    })

    console.log('上传成功:', response.data)

    if (response.data.success && response.data.data && response.data.data.files) {
      const newIds = response.data.data.files.map(f => f.file_id)
      fileIds.value = [...fileIds.value, ...newIds]
    }
  } catch (error) {
    console.error('上传错误:', error)
    alert('上传失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    uploading.value = false
  }
}

// 生成报告 - 直接用完整URL
const generateReport = async () => {
  if (fileIds.value.length === 0) {
    alert('请先上传文件')
    return
  }

  analyzing.value = true

  try {
    const response = await axios.post('http://localhost:8000/api/scenario1/v2/analyze', {
      file_ids: fileIds.value,
      use_mock: false
    })

    const result = response.data

    if (result.success && result.data) {
      // 填充产品列表（支持多个产品）
      if (result.data.产品列表 && result.data.产品列表.length > 0) {
        productList.value = result.data.产品列表
      }

      // 填充分析结果
      if (result.data.分析结果) {
        const a = result.data.分析结果
        report.value.industryAnalysis = a.看行业 || ''
        report.value.competitionAnalysis = a.看竞争 || ''
        report.value.customerAnalysis = a.看客户 || ''
        report.value.opportunityAnalysis = a.看机会 || ''
        report.value.marketSegmentation = a.市场细分 || ''
        report.value.targetMarket = a.目标市场 || ''
        report.value.positioning = a.定位 || ''
        report.value.applicationScenario = a.应用场景 || ''
        report.value.targetUser = a.目标用户 || ''
      }

      showReport.value = true
    }
  } catch (error) {
    console.error('分析错误:', error)
    alert('分析失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    analyzing.value = false
  }
}

// 重置
const reset = () => {
  if (confirm('确定重置？')) {
    files.value = []
    fileIds.value = []
    productList.value = []
    showReport.value = false
    Object.keys(report.value).forEach(k => report.value[k] = '')
  }
}
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.card {
  background: white;
  padding: 30px;
  margin-bottom: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.card h2 {
  margin-top: 0;
  color: #e60000;
}

.card h3 {
  margin-top: 30px;
  color: #e60000;
  border-bottom: 2px solid #e60000;
  padding-bottom: 10px;
}

.upload-area {
  border: 2px dashed #ccc;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  margin: 20px 0;
  border-radius: 4px;
}

.upload-area:hover {
  border-color: #e60000;
  background: #fff5f5;
}

.upload-area i {
  font-size: 3rem;
  color: #e60000;
  display: block;
  margin-bottom: 10px;
}

.file-list {
  margin: 20px 0;
}

.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background: #f5f5f5;
  margin: 5px 0;
  border-radius: 4px;
}

.file-item button {
  background: #ff4444;
  color: white;
  border: none;
  padding: 5px 15px;
  border-radius: 4px;
  cursor: pointer;
}

.progress {
  padding: 15px;
  background: #f0f0f0;
  margin: 15px 0;
  border-radius: 4px;
  text-align: center;
  font-weight: bold;
  color: #e60000;
}

button {
  background: linear-gradient(135deg, #e60000, #b30000);
  color: white;
  border: none;
  padding: 12px 30px;
  font-size: 16px;
  border-radius: 6px;
  cursor: pointer;
  margin-top: 20px;
}

button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(230,0,0,0.3);
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.loading {
  text-align: center;
  padding: 40px;
  background: #f5f5f5;
  border-radius: 8px;
  margin: 20px 0;
}

.spinner {
  width: 40px;
  height: 40px;
  margin: 0 auto 20px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #e60000;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
  color: #333;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  font-family: inherit;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #e60000;
  box-shadow: 0 0 0 3px rgba(230,0,0,0.1);
}

.form-group textarea {
  resize: vertical;
}

.report {
  animation: fadeIn 0.5s;
}

.products-section {
  margin: 30px 0;
}

.products-section h3 {
  color: #e60000;
  margin-bottom: 15px;
  font-size: 20px;
}

.card h3 {
  margin-top: 40px;
  margin-bottom: 20px;
  color: #e60000;
}

.products-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 20px;
}

.products-table th,
.products-table td {
  border: 1px solid #ddd;
  padding: 12px;
  text-align: left;
}

.products-table th {
  background: linear-gradient(135deg, #e60000, #b30000);
  color: white;
  font-weight: 600;
}

.products-table tbody tr:nth-child(even) {
  background-color: #f9f9f9;
}

.products-table tbody tr:hover {
  background-color: #fff5f5;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>

