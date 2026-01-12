<template>
  <div class="container">
    <!-- 文件上传 -->
    <div class="card">
      <h2>上传商品相关资料</h2>
      <div class="upload-area" @click="$refs.fileInput.click()">
        <i class="fas fa-cloud-upload-alt"></i>
        <p>点击选择文件</p>
        <p class="hint">支持PDF、Excel等格式</p>
        <input ref="fileInput" type="file" multiple @change="handleFileSelect" style="display:none">
      </div>

      <div v-if="files.length > 0" class="file-list">
        <div v-for="(file, i) in files" :key="i" class="file-item">
          <i class="fas fa-file"></i>
          <span>{{ file.name }}</span>
          <button @click="removeFile(i)" class="delete-btn">删除</button>
        </div>
      </div>

      <div v-if="uploading" class="progress">
        上传中... {{ uploadPercent }}%
      </div>

      <button 
        @click="generateExcel" 
        :disabled="!fileIds.length || generating"
        class="btn-generate"
      >
        <i class="fas fa-file-excel"></i>
        {{ generating ? '生成中...' : '生成产品信息登记表' }}
      </button>
    </div>

    <!-- 加载状态 -->
    <div v-if="generating" class="loading">
      <div class="spinner"></div>
      <p>正在生成产品信息登记表，请稍候...</p>
    </div>

    <!-- 下载区域 -->
    <div v-if="generatedFileId" class="card result">
      <h2><i class="fas fa-check-circle"></i> 生成成功</h2>
      <p class="success-message">产品信息登记表已生成完成！</p>
      
      <button @click="downloadExcel" class="btn-download">
        <i class="fas fa-download"></i>
        下载产品信息登记表
      </button>

      <button @click="reset" class="btn-reset">
        <i class="fas fa-redo"></i>
        重新生成
      </button>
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
const generating = ref(false)
const generatedFileId = ref(null)

// 选择文件后立即上传
const handleFileSelect = async (e) => {
  const newFiles = Array.from(e.target.files)
  files.value = [...files.value, ...newFiles]
  e.target.value = ''
  
  if (newFiles.length > 0) {
    await uploadFiles(newFiles)
  }
}

// 删除文件
const removeFile = (index) => {
  files.value.splice(index, 1)
  fileIds.value.splice(index, 1)
}

// 上传文件到后端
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
    const response = await axios.post('http://localhost:8000/api/scenario3/v2/upload', formData, {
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

// 生成产品信息登记表
const generateExcel = async () => {
  if (!fileIds.value.length) {
    alert('请先上传文件！')
    return
  }

  generating.value = true

  try {
    console.log('开始生成Excel，file_ids:', fileIds.value)
    
    const response = await axios.post('http://localhost:8000/api/scenario3/v2/generate', {
      file_ids: fileIds.value
    })

    console.log('生成成功:', response.data)

    if (response.data.success && response.data.data) {
      generatedFileId.value = response.data.data.file_id
      alert('产品信息登记表生成成功！')
    }
  } catch (error) {
    console.error('生成错误:', error)
    alert('生成失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    generating.value = false
  }
}

// 下载Excel文件
const downloadExcel = () => {
  if (!generatedFileId.value) {
    alert('没有可下载的文件')
    return
  }

  const downloadUrl = `http://localhost:8000/api/scenario3/v2/download/${generatedFileId.value}`
  console.log('下载URL:', downloadUrl)
  
  // 创建一个隐藏的a标签来触发下载
  const link = document.createElement('a')
  link.href = downloadUrl
  link.download = '新品引进产品信息登记表_已填充.xls'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 重置
const reset = () => {
  if (confirm('确定重置？')) {
    files.value = []
    fileIds.value = []
    generatedFileId.value = null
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
  display: flex;
  align-items: center;
  gap: 10px;
}

.upload-area {
  border: 2px dashed #ccc;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  margin: 20px 0;
  border-radius: 4px;
  transition: all 0.3s;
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

.upload-area p {
  margin: 5px 0;
  font-size: 16px;
  color: #333;
}

.upload-area .hint {
  font-size: 14px;
  color: #999;
}

.file-list {
  margin: 20px 0;
}

.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: #f5f5f5;
  margin: 8px 0;
  border-radius: 4px;
}

.file-item i {
  color: #e60000;
  margin-right: 10px;
}

.file-item span {
  flex: 1;
  color: #333;
}

.delete-btn {
  background: #ff4444;
  color: white;
  border: none;
  padding: 5px 15px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.delete-btn:hover {
  background: #cc0000;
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

.btn-generate,
.btn-download,
.btn-reset {
  background: linear-gradient(135deg, #e60000, #b30000);
  color: white;
  border: none;
  padding: 14px 30px;
  font-size: 16px;
  border-radius: 6px;
  cursor: pointer;
  margin-top: 20px;
  margin-right: 10px;
  transition: all 0.3s;
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.btn-generate:hover:not(:disabled),
.btn-download:hover,
.btn-reset:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(230,0,0,0.3);
}

.btn-generate:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-reset {
  background: linear-gradient(135deg, #666, #444);
}

.btn-reset:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.3);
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

.result {
  animation: fadeIn 0.5s;
}

.result h2 {
  color: #28a745;
}

.result h2 i {
  color: #28a745;
}

.success-message {
  font-size: 16px;
  color: #666;
  margin: 15px 0;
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
