<template>
  <div class="container">
    <!-- 文件上传 -->
    <div class="card">
      <h2>上传商品资料</h2>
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

      <button @click="generateSellingPoints" :disabled="!fileIds.length || analyzing">
        生成商品卖点
      </button>
    </div>

    <!-- 加载状态 -->
    <div v-if="analyzing" class="loading">
      <div class="spinner"></div>
      <p>正在分析中，请稍候...</p>
    </div>

    <!-- 卖点展示 -->
    <div v-if="showResult" class="card report">
      <h2>商品卖点</h2>
      
      <div class="form-group">
        <label>生成的卖点文案</label>
        <textarea v-model="sellingPointsText" rows="20"></textarea>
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
const showResult = ref(false)

// 卖点文案
const sellingPointsText = ref('')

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
    const response = await axios.post('http://localhost:8000/api/scenario2/v2/upload', formData, {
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

// 生成卖点 - 直接用完整URL
const generateSellingPoints = async () => {
  if (fileIds.value.length === 0) {
    alert('请先上传文件')
    return
  }

  analyzing.value = true

  try {
    const response = await axios.post('http://localhost:8000/api/scenario2/v2/analyze', {
      file_ids: fileIds.value,
      use_mock: false
    })

    const result = response.data

    if (result.success && result.data) {
      // 直接获取卖点文案
      sellingPointsText.value = result.data.卖点文案 || ''
      showResult.value = true
    }
  } catch (error) {
    console.error('分析错误:', error)
    alert('生成卖点失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    analyzing.value = false
  }
}

// 重置
const reset = () => {
  if (confirm('确定重置？')) {
    files.value = []
    fileIds.value = []
    sellingPointsText.value = ''
    showResult.value = false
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
  margin-top: 20px;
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
