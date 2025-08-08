<template>
  <v-card class="image-analyzer" elevation="2">
    <v-card-title class="d-flex align-center">
      <v-icon class="mr-3" color="primary">mdi-image-search</v-icon>
      图片适用性分析
    </v-card-title>
    
    <v-card-text>
      <!-- 上传区域 -->
      <div
        v-if="!selectedFile"
        class="upload-area"
        @drop="handleDrop"
        @dragover.prevent="isDragOver = true"
        @dragleave.prevent="isDragOver = false"
        @click="triggerFileInput"
        :class="{ 'drag-over': isDragOver }"
      >
        <input
          ref="fileInput"
          type="file"
          accept="image/*"
          @change="handleFileSelect"
          style="display: none"
        />
        
        <div class="upload-content">
          <v-icon size="48" color="grey-lighten-1" class="mb-4">mdi-cloud-upload</v-icon>
          <p class="text-h6 text-grey-darken-1 mb-2">拖拽图片到此处或点击上传</p>
          <p class="text-body-2 text-grey-600">支持 JPG、PNG 格式，最大 10MB</p>
        </div>
      </div>
      
      <!-- 已选择文件 -->
      <div v-else class="selected-file">
        <v-row align="center">
          <v-col cols="3">
            <v-img
              :src="previewUrl"
              height="120"
              cover
              class="rounded-lg"
            ></v-img>
          </v-col>
          <v-col cols="6">
            <div class="file-info">
              <h4 class="text-h6 mb-1">{{ selectedFile.name }}</h4>
              <p class="text-body-2 text-grey-600 mb-2">{{ formatFileSize(selectedFile.size) }}</p>
              <v-btn
                color="error"
                variant="outlined"
                size="small"
                @click="removeFile"
              >
                <v-icon left>mdi-delete</v-icon>
                移除
              </v-btn>
            </div>
          </v-col>
          <v-col cols="3" class="text-right">
            <v-btn
              color="primary"
              @click="analyzeImage"
              :loading="analyzing"
              :disabled="analyzing"
            >
              <v-icon left>mdi-magnify</v-icon>
              开始分析
            </v-btn>
          </v-col>
        </v-row>
      </div>
      
      <!-- 分析结果 -->
      <div v-if="analysisResult" class="analysis-result mt-6">
        <v-divider class="mb-4"></v-divider>
        
        <h4 class="text-h6 mb-4">分析结果</h4>
        
        <!-- 总体评分 -->
        <v-card variant="outlined" class="mb-4">
          <v-card-text>
            <div class="d-flex align-center justify-space-between">
              <div>
                <h5 class="text-h6 mb-1">总体适用性评分</h5>
                <p class="text-body-2 text-grey-600">基于图片质量、光照、背景等因素</p>
              </div>
              <div class="text-center">
                <div class="score-circle" :class="getScoreClass(analysisResult.overall_score)">
                  {{ analysisResult.overall_score }}/100
                </div>
              </div>
            </div>
          </v-card-text>
        </v-card>
        
        <!-- 详细分析 -->
        <v-row>
          <v-col cols="12" md="6">
            <v-card variant="outlined" class="h-100">
              <v-card-title class="text-h6">图片质量</v-card-title>
              <v-card-text>
                <div class="metric-item">
                  <span>分辨率:</span>
                  <v-chip :color="getQualityColor(analysisResult.resolution_score)" size="small">
                    {{ analysisResult.resolution_score }}/100
                  </v-chip>
                </div>
                <div class="metric-item">
                  <span>清晰度:</span>
                  <v-chip :color="getQualityColor(analysisResult.clarity_score)" size="small">
                    {{ analysisResult.clarity_score }}/100
                  </v-chip>
                </div>
                <div class="metric-item">
                  <span>对比度:</span>
                  <v-chip :color="getQualityColor(analysisResult.contrast_score)" size="small">
                    {{ analysisResult.contrast_score }}/100
                  </v-chip>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" md="6">
            <v-card variant="outlined" class="h-100">
              <v-card-title class="text-h6">内容分析</v-card-title>
              <v-card-text>
                <div class="metric-item">
                  <span>人体姿态:</span>
                  <v-chip :color="getQualityColor(analysisResult.pose_score)" size="small">
                    {{ analysisResult.pose_score }}/100
                  </v-chip>
                </div>
                <div class="metric-item">
                  <span>背景复杂度:</span>
                  <v-chip :color="getQualityColor(analysisResult.background_score)" size="small">
                    {{ analysisResult.background_score }}/100
                  </v-chip>
                </div>
                <div class="metric-item">
                  <span>光照条件:</span>
                  <v-chip :color="getQualityColor(analysisResult.lighting_score)" size="small">
                    {{ analysisResult.lighting_score }}/100
                  </v-chip>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
        
        <!-- 建议 -->
        <v-card variant="outlined" class="mt-4">
          <v-card-title class="text-h6">
            <v-icon left color="info">mdi-lightbulb</v-icon>
            改进建议
          </v-card-title>
          <v-card-text>
            <v-list>
              <v-list-item v-for="(suggestion, index) in analysisResult.suggestions" :key="index">
                <template v-slot:prepend>
                  <v-icon color="info">mdi-check-circle</v-icon>
                </template>
                <v-list-item-title>{{ suggestion }}</v-list-item-title>
              </v-list-item>
            </v-list>
          </v-card-text>
        </v-card>
      </div>
      
      <!-- 错误信息 -->
      <v-alert
        v-if="error"
        type="error"
        variant="tonal"
        class="mt-4"
        closable
        @click:close="error = ''"
      >
        {{ error }}
      </v-alert>
    </v-card-text>
  </v-card>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { innovationAPI } from '@/services/api'
import { toast } from 'vue3-toastify'

const fileInput = ref<HTMLInputElement>()
const selectedFile = ref<File | null>(null)
const previewUrl = ref<string>('')
const isDragOver = ref(false)
const analyzing = ref(false)
const analysisResult = ref<any>(null)
const error = ref('')

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileSelect = (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (file) {
    processFile(file)
  }
}

const handleDrop = (event: DragEvent) => {
  event.preventDefault()
  isDragOver.value = false

  const files = event.dataTransfer?.files
  if (files && files.length > 0) {
    const file = files[0]
    if (file.type.startsWith('image/')) {
      processFile(file)
    } else {
      toast.error('请选择图片文件')
    }
  }
}

const processFile = (file: File) => {
  if (file.size > 10 * 1024 * 1024) {
    toast.error('文件大小不能超过10MB')
    return
  }

  selectedFile.value = file
  previewUrl.value = URL.createObjectURL(file)
  analysisResult.value = null
  error.value = ''
}

const removeFile = () => {
  selectedFile.value = null
  previewUrl.value = ''
  analysisResult.value = null
  error.value = ''
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const analyzeImage = async () => {
  if (!selectedFile.value) return

  analyzing.value = true
  error.value = ''
  
  try {
    const response = await innovationAPI.analyzeImage(selectedFile.value)
    analysisResult.value = response.data.analysis
    toast.success('图片分析完成！')
  } catch (err: any) {
    error.value = err.response?.data?.error || '图片分析失败，请稍后重试'
    toast.error('图片分析失败')
  } finally {
    analyzing.value = false
  }
}

const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const getScoreClass = (score: number): string => {
  if (score >= 80) return 'score-excellent'
  if (score >= 60) return 'score-good'
  if (score >= 40) return 'score-fair'
  return 'score-poor'
}

const getQualityColor = (score: number): string => {
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'error'
}
</script>

<style scoped>
.image-analyzer {
  border-radius: 12px;
}

.upload-area {
  border: 2px dashed #e0e0e0;
  border-radius: 12px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background-color: #fafafa;
}

.upload-area:hover,
.upload-area.drag-over {
  border-color: var(--v-primary-base);
  background-color: #f3f8ff;
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.selected-file {
  padding: 16px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background-color: #fafafa;
}

.file-info h4 {
  margin: 0;
}

.analysis-result {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.score-circle {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 14px;
  color: white;
}

.score-excellent {
  background: linear-gradient(135deg, #4caf50, #66bb6a);
}

.score-good {
  background: linear-gradient(135deg, #ff9800, #ffb74d);
}

.score-fair {
  background: linear-gradient(135deg, #f44336, #ef5350);
}

.score-poor {
  background: linear-gradient(135deg, #9c27b0, #ba68c8);
}

.metric-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.metric-item span {
  font-weight: 500;
}
</style>
