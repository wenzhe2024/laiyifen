<template>
  <div class="container">
    <!-- 图片上传区域 -->
    <div class="card">
      <h2>上传产品图片</h2>
      
      <!-- 产品白底图上传 -->
      <div class="upload-section">
        <h3>产品白底图</h3>
        <div class="upload-area" @click="$refs.productImageInput.click()">
        <i class="fas fa-image"></i>
          <p>点击上传产品白底图</p>
          <input 
            ref="productImageInput" 
            type="file" 
            accept="image/*"
            @change="handleProductImageSelect" 
            style="display:none"
          >
        </div>
        <div v-if="productImageFile" class="file-item">
          <span>{{ productImageFile.name }}</span>
          <button @click="removeProductImage">删除</button>
        </div>
      </div>

      <!-- 包装白底图上传 -->
      <div class="upload-section">
        <h3>包装白底图</h3>
        <div class="upload-area" @click="$refs.packageImageInput.click()">
          <i class="fas fa-box"></i>
          <p>点击上传包装白底图</p>
          <input 
            ref="packageImageInput" 
            type="file" 
            accept="image/*"
            @change="handlePackageImageSelect" 
            style="display:none"
          >
        </div>
        <div v-if="packageImageFile" class="file-item">
          <span>{{ packageImageFile.name }}</span>
          <button @click="removePackageImage">删除</button>
        </div>
      </div>

      <div v-if="uploading" class="progress">
        上传中... {{ uploadPercent }}%
      </div>

      <!-- 产品特性输入 -->
      <div class="form-group">
        <label>产品特性</label>
        <textarea 
          v-model="productFeatures" 
          rows="4" 
          placeholder="请描述产品的特性，如成分、口味、特点等..."
        ></textarea>
      </div>

      <!-- 场景类别选择 -->
      <div class="form-group">
        <label>场景类别</label>
        <div class="checkbox-group">
          <label class="checkbox-label">
            <input type="checkbox" value="日常生活场景" v-model="selectedScenes">
            <span>日常生活场景</span>
          </label>
          <label class="checkbox-label">
            <input type="checkbox" value="商务办公场景" v-model="selectedScenes">
            <span>商务办公场景</span>
          </label>
          <label class="checkbox-label">
            <input type="checkbox" value="户外休闲场景" v-model="selectedScenes">
            <span>户外休闲场景</span>
          </label>
        </div>
      </div>

      <!-- 人群分类选择 -->
      <div class="form-group">
        <label>人群分类</label>
        <div class="checkbox-group">
          <label class="checkbox-label">
            <input type="checkbox" value="年轻潮流人群" v-model="selectedAudiences">
            <span>年轻潮流人群</span>
          </label>
          <label class="checkbox-label">
            <input type="checkbox" value="家庭主力人群" v-model="selectedAudiences">
            <span>家庭主力人群</span>
          </label>
          <label class="checkbox-label">
            <input type="checkbox" value="品质生活人群" v-model="selectedAudiences">
            <span>品质生活人群</span>
          </label>
        </div>
      </div>

      <button 
        @click="generateImages" 
        :disabled="!canGenerate || generating"
      >
        生成图片
      </button>
    </div>

    <!-- 加载状态 -->
    <div v-if="generating" class="loading">
      <div class="spinner"></div>
      <p>正在生成图片，请稍候...</p>
      <p class="loading-tip">这可能需要几分钟时间</p>
    </div>

    <!-- 生成结果展示 -->
    <div v-if="showResult" class="card report">
      <h2>生成的图片</h2>
      
      <div class="images-grid">
        <!-- Product Detail Image -->
        <div class="image-item">
          <h3>1. Product Detail Image</h3>
          <p class="image-desc">产品详情图（产品+包装）</p>
          <div v-if="generatedImages[0]" class="generated-image-container">
            <img :src="generatedImages[0]" alt="Product Detail Image" class="generated-image">
            <button @click="downloadImage(generatedImages[0], 'product_detail')" class="download-btn">
              <i class="fas fa-download"></i> 下载
            </button>
          </div>
          <div v-else class="image-loading">
            <div class="spinner-small"></div>
            <p>生成中...</p>
          </div>
        </div>

        <!-- Product + Lifestyle Background Image -->
        <div class="image-item">
          <h3>2. Product + Lifestyle Background</h3>
          <p class="image-desc">产品+生活场景背景图</p>
          <div v-if="generatedImages[1]" class="generated-image-container">
            <img :src="generatedImages[1]" alt="Lifestyle Background" class="generated-image">
            <button @click="downloadImage(generatedImages[1], 'lifestyle_background')" class="download-btn">
              <i class="fas fa-download"></i> 下载
            </button>
          </div>
          <div v-else class="image-loading">
            <div class="spinner-small"></div>
            <p>生成中...</p>
          </div>
        </div>

        <!-- Product Texture / Detail Close-up -->
        <div class="image-item">
          <h3>3. Product Texture / Detail Close-up</h3>
          <p class="image-desc">产品纹理/细节特写</p>
          <div v-if="generatedImages[2]" class="generated-image-container">
            <img :src="generatedImages[2]" alt="Texture Close-up" class="generated-image">
            <button @click="downloadImage(generatedImages[2], 'texture_closeup')" class="download-btn">
              <i class="fas fa-download"></i> 下载
            </button>
          </div>
          <div v-else class="image-loading">
            <div class="spinner-small"></div>
            <p>生成中...</p>
          </div>
        </div>

        <!-- Raw Ingredient Image -->
        <div class="image-item">
          <h3>4. Raw Ingredient Image</h3>
          <p class="image-desc">原材料图片</p>
          <div v-if="generatedImages[3]" class="generated-image-container">
            <img :src="generatedImages[3]" alt="Raw Ingredient" class="generated-image">
            <button @click="downloadImage(generatedImages[3], 'raw_ingredient')" class="download-btn">
              <i class="fas fa-download"></i> 下载
            </button>
          </div>
          <div v-else class="image-loading">
            <div class="spinner-small"></div>
            <p>生成中...</p>
          </div>
        </div>

        <!-- Ingredient Origin / Source Scene -->
        <div class="image-item">
          <h3>5. Ingredient Origin / Source Scene</h3>
          <p class="image-desc">原料产地/来源场景</p>
          <div v-if="generatedImages[4]" class="generated-image-container">
            <img :src="generatedImages[4]" alt="Ingredient Origin" class="generated-image">
            <button @click="downloadImage(generatedImages[4], 'ingredient_origin')" class="download-btn">
              <i class="fas fa-download"></i> 下载
            </button>
          </div>
          <div v-else class="image-loading">
            <div class="spinner-small"></div>
            <p>生成中...</p>
          </div>
        </div>

        <!-- Ingredient Composition / Seasoning Image -->
        <div class="image-item">
          <h3>6. Ingredient Composition / Seasoning</h3>
          <p class="image-desc">原料组成/调味料图片</p>
          <div v-if="generatedImages[5]" class="generated-image-container">
            <img :src="generatedImages[5]" alt="Ingredient Composition" class="generated-image">
            <button @click="downloadImage(generatedImages[5], 'ingredient_composition')" class="download-btn">
              <i class="fas fa-download"></i> 下载
            </button>
          </div>
          <div v-else class="image-loading">
            <div class="spinner-small"></div>
            <p>生成中...</p>
          </div>
        </div>
      </div>

      <button @click="reset" class="reset-btn">重置</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import axios from 'axios'

// 状态
const productImageInput = ref(null)
const packageImageInput = ref(null)
const productImageFile = ref(null)
const packageImageFile = ref(null)
const productImageId = ref('')
const packageImageId = ref('')

const uploading = ref(false)
const uploadPercent = ref(0)

const productFeatures = ref('')
const selectedScenes = ref([])
const selectedAudiences = ref([])

const generating = ref(false)
const showResult = ref(false)
const generatedImages = ref([null, null, null, null, null, null])

// 是否可以生成
const canGenerate = computed(() => {
  return productImageId.value && 
         packageImageId.value && 
         productFeatures.value.trim() &&
         selectedScenes.value.length > 0 &&
         selectedAudiences.value.length > 0
})

// 处理产品图片选择并立即上传
const handleProductImageSelect = async (e) => {
  const file = e.target.files[0]
  if (file) {
    productImageFile.value = file
    await uploadSingleFile(file, 'product')
  }
  e.target.value = ''
}

// 处理包装图片选择并立即上传
const handlePackageImageSelect = async (e) => {
  const file = e.target.files[0]
  if (file) {
    packageImageFile.value = file
    await uploadSingleFile(file, 'package')
  }
  e.target.value = ''
}

// 上传单个文件到后端（参考scenario2，但改为单文件上传）
const uploadSingleFile = async (file, type) => {
  uploading.value = true
  uploadPercent.value = 0

  const formData = new FormData()
  formData.append('file', file)  // 注意：这里是 'file'，不是 'files'

  try {
    console.log('开始上传文件:', file.name, file.size)
    const response = await axios.post('http://localhost:8000/api/scenario4/upload', formData, {
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total) {
          uploadPercent.value = Math.round((progressEvent.loaded / progressEvent.total) * 100)
        }
      }
    })

    console.log('上传成功:', response.data)

    if (response.data.success && response.data.data && response.data.data.files) {
      const fileId = response.data.data.files[0].file_id
      
      // 根据类型保存file_id
      if (type === 'product') {
        productImageId.value = fileId
        console.log('产品图片ID:', fileId)
      } else if (type === 'package') {
        packageImageId.value = fileId
        console.log('包装图片ID:', fileId)
      }
    }
  } catch (error) {
    console.error('上传错误:', error)
    alert('上传失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    uploading.value = false
  }
}

// 删除产品图片
const removeProductImage = () => {
  productImageFile.value = null
  productImageId.value = ''
}

// 删除包装图片
const removePackageImage = () => {
  packageImageFile.value = null
  packageImageId.value = ''
}

// 生成图片
const generateImages = async () => {
  if (!canGenerate.value) {
    alert('请填写完整信息')
    return
  }

  generating.value = true
  showResult.value = true
  generatedImages.value = [null, null, null, null, null, null]

  try {
    const response = await axios.post('http://localhost:8000/api/scenario4/generate', {
      product_image_id: productImageId.value,
      package_image_id: packageImageId.value,
      product_features: productFeatures.value,
      scenes: selectedScenes.value,
      audiences: selectedAudiences.value
    })

    if (response.data.success && response.data.data) {
      // 更新生成的图片 - 文件名列表，转换为URL
      const imageFilenames = response.data.data.images || []
      generatedImages.value = imageFilenames.map(filename => {
        // filename可能是字符串或null
        if (filename && typeof filename === 'string') {
          return `http://localhost:8000/static/scenario4/tmp/${filename}`
        }
        return null
      })
      console.log('生成的图片URLs:', generatedImages.value)
    }
  } catch (error) {
    console.error('生成图片错误:', error)
    alert('生成图片失败: ' + (error.response?.data?.detail || error.message))
    showResult.value = false
  } finally {
    generating.value = false
  }
}

// 下载图片
const downloadImage = (imageUrl, name) => {
  const link = document.createElement('a')
  link.href = imageUrl
  link.download = `${name}_${Date.now()}.png`
  link.click()
}

// 重置
const reset = () => {
  if (confirm('确定重置？')) {
    productImageFile.value = null
    packageImageFile.value = null
    productImageId.value = ''
    packageImageId.value = ''
    productFeatures.value = ''
    selectedScenes.value = []
    selectedAudiences.value = []
    showResult.value = false
    generatedImages.value = [null, null, null, null, null, null]
  }
}
</script>

<style scoped>
.container {
  max-width: 1400px;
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
  margin-top: 20px;
  margin-bottom: 15px;
  color: #e60000;
  font-size: 18px;
}

.upload-section {
  margin-bottom: 30px;
  padding-bottom: 30px;
  border-bottom: 1px solid #eee;
}

.upload-section:last-of-type {
  border-bottom: none;
}

.upload-area {
  border: 2px dashed #ccc;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  margin: 15px 0;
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

.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background: #f5f5f5;
  margin: 10px 0;
  border-radius: 4px;
}

.file-item button {
  background: #ff4444;
  color: white;
  border: none;
  padding: 5px 15px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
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

.form-group {
  margin-bottom: 25px;
}

.form-group label {
  display: block;
  margin-bottom: 10px;
  font-weight: bold;
  color: #333;
  font-size: 16px;
}

.form-group textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  font-family: inherit;
  resize: vertical;
}

.form-group textarea:focus {
  outline: none;
  border-color: #e60000;
  box-shadow: 0 0 0 3px rgba(230,0,0,0.1);
}

.checkbox-group {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.checkbox-label {
  display: flex;
  align-items: center;
  cursor: pointer;
  font-size: 15px;
}

.checkbox-label input[type="checkbox"] {
  margin-right: 8px;
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.checkbox-label span {
  user-select: none;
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

.loading-tip {
  color: #666;
  font-size: 14px;
  margin-top: 10px;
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

.spinner-small {
  width: 30px;
  height: 30px;
  margin: 0 auto 10px;
  border: 3px solid #f3f3f3;
  border-top: 3px solid #e60000;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.report {
  animation: fadeIn 0.5s;
}

.images-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 30px;
  margin-top: 30px;
}

.image-item {
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 20px;
  background: #fafafa;
}

.image-item h3 {
  margin: 0 0 10px 0;
  color: #e60000;
  font-size: 16px;
}

.image-desc {
  color: #666;
  font-size: 14px;
  margin-bottom: 15px;
}

.generated-image-container {
  position: relative;
}

.generated-image {
  width: 100%;
  height: auto;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.download-btn {
  width: 100%;
  margin-top: 10px;
  background: #4CAF50;
  padding: 10px;
  font-size: 14px;
}

.download-btn:hover {
  background: #45a049;
  transform: translateY(-1px);
}

.image-loading {
  padding: 40px;
  text-align: center;
  color: #999;
}

.reset-btn {
  width: 100%;
  margin-top: 30px;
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
