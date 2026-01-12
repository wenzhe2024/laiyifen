<template>
  <div class="scenario-container">
    <h1 class="page-title">
      <i class="fas fa-book"></i>
      商品规格书编写
    </h1>

    <!-- 文件上传区域 -->
    <div class="card">
      <h3>上传商品相关资料</h3>
      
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
        <p class="upload-hint">支持PDF、Excel等格式</p>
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
          <span>上传中...</span>
          <span>{{ uploadPercentage }}%</span>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: uploadPercentage + '%' }"></div>
        </div>
      </div>

      <!-- 生成按钮 -->
      <button 
        class="btn btn-primary"
        :disabled="fileIds.length === 0 || generating"
        @click="generateExcel"
      >
        <i class="fas fa-file-excel"></i>
        {{ generating ? '生成中...' : '生成产品信息登记表' }}
      </button>
    </div>

    <!-- 生成中状态 -->
    <div v-if="generating" class="card loading-card">
      <div class="loading-spinner">
        <div class="spinner"></div>
        <p>正在生成产品信息登记表，请稍候...</p>
      </div>
    </div>

    <!-- 下载区域 -->
    <div v-if="generatedFileId" class="card success-card">
      <div class="success-icon">
        <i class="fas fa-check-circle"></i>
      </div>
      <h3>生成成功</h3>
      <p class="success-message">产品信息登记表已生成完成！</p>
      
      <div class="action-buttons">
        <button class="btn btn-success" @click="downloadExcel">
          <i class="fas fa-download"></i>
          下载产品信息登记表
        </button>
        <button class="btn btn-secondary" @click="reset">
          <i class="fas fa-redo"></i>
          重新生成
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'Scenario3View',
  data() {
    return {
      selectedFiles: [],
      fileIds: [],
      isDragOver: false,
      uploading: false,
      uploadPercentage: 0,
      generating: false,
      generatedFileId: null
    }
  },
  methods: {
    handleFileSelect(event) {
      const files = Array.from(event.target.files)
      this.addFiles(files)
      event.target.value = '' // 重置input
    },
    
    handleDrop(event) {
      this.isDragOver = false
      const files = Array.from(event.dataTransfer.files)
      this.addFiles(files)
    },
    
    async addFiles(files) {
      this.selectedFiles = [...this.selectedFiles, ...files]
      
      // 立即上传
      if (files.length > 0) {
        await this.uploadFiles(files)
      }
    },
    
    removeFile(index) {
      this.selectedFiles.splice(index, 1)
      this.fileIds.splice(index, 1)
    },
    
    async uploadFiles(files) {
      this.uploading = true
      this.uploadPercentage = 0
      
      const formData = new FormData()
      files.forEach(file => {
        formData.append('files', file)
      })
      
      try {
        const response = await axios.post(
          'http://localhost:8000/api/scenario3/v2/upload',
          formData,
          {
            onUploadProgress: (progressEvent) => {
              if (progressEvent.total) {
                this.uploadPercentage = Math.round(
                  (progressEvent.loaded / progressEvent.total) * 100
                )
              }
            }
          }
        )
        
        if (response.data.success && response.data.data && response.data.data.files) {
          const newIds = response.data.data.files.map(f => f.file_id)
          this.fileIds = [...this.fileIds, ...newIds]
        }
      } catch (error) {
        console.error('上传错误:', error)
        alert('上传失败: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.uploading = false
      }
    },
    
    async generateExcel() {
      if (!this.fileIds.length) {
        alert('请先上传文件！')
        return
      }
      
      this.generating = true
      
      try {
        const response = await axios.post(
          'http://localhost:8000/api/scenario3/v2/generate',
          {
            file_ids: this.fileIds
          }
        )
        
        if (response.data.success && response.data.data) {
          this.generatedFileId = response.data.data.file_id
        }
      } catch (error) {
        console.error('生成错误:', error)
        alert('生成失败: ' + (error.response?.data?.detail || error.message))
      } finally {
        this.generating = false
      }
    },
    
    downloadExcel() {
      if (!this.generatedFileId) {
        alert('没有可下载的文件')
        return
      }
      
      const downloadUrl = `http://localhost:8000/api/scenario3/v2/download/${this.generatedFileId}`
      
      const link = document.createElement('a')
      link.href = downloadUrl
      link.download = '新品引进产品信息登记表_已填充.xls'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    },
    
    reset() {
      if (confirm('确定重置？')) {
        this.selectedFiles = []
        this.fileIds = []
        this.generatedFileId = null
      }
    },
    
    formatFileSize(bytes) {
      if (bytes === 0) return '0 Bytes'
      const k = 1024
      const sizes = ['Bytes', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
    }
  }
}
</script>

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
  margin-bottom: 2rem;
}

.card h3 {
  margin-top: 0;
  margin-bottom: 1.5rem;
  color: var(--text-dark);
  font-size: 1.3rem;
}

.upload-area {
  border: 2px dashed #ddd;
  border-radius: 8px;
  padding: 3rem 2rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background-color: #fafafa;
}

.upload-area:hover,
.upload-area.drag-over {
  border-color: var(--primary-color);
  background-color: #fff5f5;
}

.upload-area i {
  font-size: 3rem;
  color: var(--primary-color);
  margin-bottom: 1rem;
  display: block;
}

.upload-area p {
  margin: 0.5rem 0;
  font-size: 1rem;
  color: var(--text-dark);
}

.upload-hint {
  font-size: 0.9rem !important;
  color: var(--text-light) !important;
}

.file-list {
  margin: 1.5rem 0;
}

.file-item {
  display: flex;
  align-items: center;
  padding: 1rem;
  background-color: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 0.5rem;
  transition: all 0.2s ease;
}

.file-item:hover {
  background-color: #e9ecef;
}

.file-item i {
  color: var(--primary-color);
  margin-right: 1rem;
  font-size: 1.2rem;
}

.file-name {
  flex: 1;
  color: var(--text-dark);
  font-weight: 500;
}

.file-size {
  color: var(--text-light);
  margin-right: 1rem;
  font-size: 0.9rem;
}

.file-remove {
  background-color: transparent;
  border: none;
  color: #dc3545;
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 4px;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.file-remove:hover {
  background-color: #dc3545;
  color: white;
}

.upload-progress {
  margin: 1.5rem 0;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  color: var(--text-light);
}

.progress-bar {
  height: 8px;
  background-color: #e9ecef;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--primary-color), #ff4444);
  transition: width 0.3s ease;
}

.btn {
  padding: 0.8rem 2rem;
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
  margin-right: 1rem;
}

.btn-primary {
  background: linear-gradient(135deg, var(--primary-color), #b30000);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(230, 0, 0, 0.3);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-success {
  background: linear-gradient(135deg, #28a745, #218838);
  color: white;
}

.btn-success:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(40, 167, 69, 0.3);
}

.btn-secondary {
  background: linear-gradient(135deg, #6c757d, #545b62);
  color: white;
}

.btn-secondary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(108, 117, 125, 0.3);
}

.loading-card {
  text-align: center;
  padding: 3rem;
}

.loading-spinner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.success-card {
  text-align: center;
  animation: fadeIn 0.5s ease;
}

.success-icon {
  font-size: 4rem;
  color: #28a745;
  margin-bottom: 1rem;
}

.success-card h3 {
  color: #28a745;
  font-size: 1.8rem;
  margin-bottom: 0.5rem;
}

.success-message {
  color: var(--text-light);
  margin-bottom: 2rem;
  font-size: 1.1rem;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 1rem;
  flex-wrap: wrap;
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
