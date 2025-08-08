<template>
  <v-card class="scale-calibrator" elevation="2">
    <v-card-title class="d-flex align-center">
      <v-icon class="mr-3" color="primary">mdi-ruler</v-icon>
      尺寸校准系统
    </v-card-title>
    
    <v-card-text>
      <!-- 校准方法选择 -->
      <div class="calibration-methods mb-6">
        <h4 class="text-h6 mb-4">选择校准方法</h4>
        
        <v-row>
          <v-col cols="12" md="4">
            <v-card
              variant="outlined"
              :class="{ 'selected-method': selectedMethod === 'height' }"
              @click="selectedMethod = 'height'"
              class="method-card"
            >
              <v-card-text class="text-center">
                <v-icon size="48" color="primary" class="mb-3">mdi-human-male-height</v-icon>
                <h5 class="text-h6 mb-2">身高校准</h5>
                <p class="text-body-2 text-grey-600">基于已知身高进行比例校准</p>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" md="4">
            <v-card
              variant="outlined"
              :class="{ 'selected-method': selectedMethod === 'reference_object' }"
              @click="selectedMethod = 'reference_object'"
              class="method-card"
            >
              <v-card-text class="text-center">
                <v-icon size="48" color="primary" class="mb-3">mdi-credit-card</v-icon>
                <h5 class="text-h6 mb-2">参考物体</h5>
                <p class="text-body-2 text-grey-600">使用信用卡、A4纸等标准物体</p>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" md="4">
            <v-card
              variant="outlined"
              :class="{ 'selected-method': selectedMethod === 'aruco' }"
              @click="selectedMethod = 'aruco'"
              class="method-card"
            >
              <v-card-text class="text-center">
                <v-icon size="48" color="primary" class="mb-3">mdi-qrcode</v-icon>
                <h5 class="text-h6 mb-2">Aruco标记</h5>
                <p class="text-body-2 text-grey-600">使用精确的Aruco标记进行校准</p>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
      </div>
      
      <!-- 校准参数配置 -->
      <div v-if="selectedMethod" class="calibration-config">
        <v-divider class="mb-6"></v-divider>
        
        <h4 class="text-h6 mb-4">校准参数</h4>
        
        <!-- 模型文件选择 -->
        <v-row class="mb-4">
          <v-col cols="12" md="6">
            <v-file-input
              v-model="modelFile"
              accept=".obj,.stl"
              label="选择3D模型文件"
              variant="outlined"
              prepend-icon="mdi-file"
              :rules="[v => !!v || '请选择模型文件']"
            ></v-file-input>
          </v-col>
          
          <v-col cols="12" md="6">
            <v-text-field
              v-model="modelPath"
              label="或输入模型路径"
              variant="outlined"
              placeholder="/path/to/model.obj"
              prepend-icon="mdi-folder"
            ></v-text-field>
          </v-col>
        </v-row>
        
        <!-- 身高校准参数 -->
        <div v-if="selectedMethod === 'height'" class="height-calibration">
          <v-row>
            <v-col cols="12" md="6">
              <v-text-field
                v-model.number="heightParams.targetHeight"
                label="目标身高 (cm)"
                type="number"
                variant="outlined"
                prepend-icon="mdi-human-male-height"
                :rules="[v => v > 0 || '请输入有效的身高']"
              ></v-text-field>
            </v-col>
            
            <v-col cols="12" md="6">
              <v-text-field
                v-model.number="heightParams.referenceHeight"
                label="参考身高 (cm)"
                type="number"
                variant="outlined"
                prepend-icon="mdi-ruler"
                :rules="[v => v > 0 || '请输入有效的参考身高']"
              ></v-text-field>
            </v-col>
          </v-row>
        </div>
        
        <!-- 参考物体校准参数 -->
        <div v-if="selectedMethod === 'reference_object'" class="reference-object-calibration">
          <v-row>
            <v-col cols="12" md="6">
              <v-file-input
                v-model="referenceParams.imageFile"
                accept="image/*"
                label="上传包含参考物体的图片"
                variant="outlined"
                prepend-icon="mdi-image"
                :rules="[v => !!v || '请上传图片']"
              ></v-file-input>
            </v-col>
            
            <v-col cols="12" md="6">
              <v-select
                v-model="referenceParams.referenceType"
                :items="referenceObjects"
                label="参考物体类型"
                variant="outlined"
                prepend-icon="mdi-credit-card"
              ></v-select>
            </v-col>
          </v-row>
          
          <v-row>
            <v-col cols="12" md="6">
              <v-text-field
                v-model.number="referenceParams.targetSize"
                label="目标尺寸 (mm)"
                type="number"
                variant="outlined"
                prepend-icon="mdi-ruler"
                :rules="[v => v > 0 || '请输入有效的目标尺寸']"
              ></v-text-field>
            </v-col>
          </v-row>
        </div>
        
        <!-- Aruco标记校准参数 -->
        <div v-if="selectedMethod === 'aruco'" class="aruco-calibration">
          <v-row>
            <v-col cols="12" md="6">
              <v-file-input
                v-model="arucoParams.imageFile"
                accept="image/*"
                label="上传包含Aruco标记的图片"
                variant="outlined"
                prepend-icon="mdi-image"
                :rules="[v => !!v || '请上传图片']"
              ></v-file-input>
            </v-col>
            
            <v-col cols="12" md="6">
              <v-text-field
                v-model.number="arucoParams.markerSize"
                label="标记尺寸 (mm)"
                type="number"
                variant="outlined"
                prepend-icon="mdi-ruler"
                :rules="[v => v > 0 || '请输入有效的标记尺寸']"
              ></v-text-field>
            </v-col>
          </v-row>
        </div>
        
        <!-- 开始校准按钮 -->
        <div class="text-center mt-6">
          <v-btn
            color="primary"
            size="large"
            @click="startCalibration"
            :loading="calibrating"
            :disabled="!canCalibrate"
          >
            <v-icon left>mdi-play</v-icon>
            开始校准
          </v-btn>
        </div>
      </div>
      
      <!-- 校准结果 -->
      <div v-if="calibrationResult" class="calibration-result mt-6">
        <v-divider class="mb-6"></v-divider>
        
        <h4 class="text-h6 mb-4">校准结果</h4>
        
        <v-card variant="outlined" class="mb-4">
          <v-card-text>
            <div class="d-flex align-center justify-space-between">
              <div>
                <h5 class="text-h6 mb-1">校准成功</h5>
                <p class="text-body-2 text-grey-600">模型已根据校准参数进行调整</p>
              </div>
              <div class="text-center">
                <v-icon size="48" color="success">mdi-check-circle</v-icon>
              </div>
            </div>
          </v-card-text>
        </v-card>
        
        <!-- 校准详情 -->
        <v-row>
          <v-col cols="12" md="6">
            <v-card variant="outlined" class="h-100">
              <v-card-title class="text-h6">校准参数</v-card-title>
              <v-card-text>
                <div class="result-item">
                  <span>校准方法:</span>
                  <span class="text-body-2">{{ getMethodName(calibrationResult.calibration_method) }}</span>
                </div>
                <div class="result-item">
                  <span>缩放比例:</span>
                  <span class="text-body-2">{{ calibrationResult.scale_factor.toFixed(3) }}</span>
                </div>
                <div class="result-item">
                  <span>原始高度:</span>
                  <span class="text-body-2">{{ calibrationResult.original_height?.toFixed(1) }} mm</span>
                </div>
                <div class="result-item">
                  <span>目标高度:</span>
                  <span class="text-body-2">{{ calibrationResult.target_height?.toFixed(1) }} mm</span>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" md="6">
            <v-card variant="outlined" class="h-100">
              <v-card-title class="text-h6">文件信息</v-card-title>
              <v-card-text>
                <div class="result-item">
                  <span>校准后文件:</span>
                  <span class="text-body-2">{{ getFileName(calibrationResult.calibrated_path) }}</span>
                </div>
                <div class="result-item">
                  <span>文件大小:</span>
                  <span class="text-body-2">{{ formatFileSize(calibrationResult.file_size || 0) }}</span>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
        
        <!-- 验证校准 -->
        <v-card variant="outlined" class="mt-4">
          <v-card-title class="text-h6">
            <v-icon left color="info">mdi-check-decagram</v-icon>
            验证校准结果
          </v-card-title>
          <v-card-text>
            <v-row>
              <v-col cols="12" md="6">
                <v-text-field
                  v-model.number="validationParams.expectedHeight"
                  label="期望高度 (mm)"
                  type="number"
                  variant="outlined"
                  prepend-icon="mdi-ruler"
                ></v-text-field>
              </v-col>
              
              <v-col cols="12" md="6" class="d-flex align-center">
                <v-btn
                  color="info"
                  @click="validateCalibration"
                  :loading="validating"
                  :disabled="!validationParams.expectedHeight"
                >
                  <v-icon left>mdi-check</v-icon>
                  验证校准
                </v-btn>
              </v-col>
            </v-row>
            
            <!-- 验证结果 -->
            <div v-if="validationResult" class="mt-4">
              <v-alert
                :type="validationResult.is_valid ? 'success' : 'warning'"
                variant="tonal"
              >
                <template v-slot:title>
                  <strong>{{ validationResult.is_valid ? '验证通过' : '验证失败' }}</strong>
                </template>
                <p>误差: {{ validationResult.error.toFixed(2) }} mm</p>
                <p>精度: {{ validationResult.accuracy.toFixed(1) }}%</p>
              </v-alert>
            </div>
          </v-card-text>
        </v-card>
        
        <!-- 下载按钮 -->
        <div class="text-center mt-4">
          <v-btn
            color="success"
            size="large"
            @click="downloadCalibratedModel"
          >
            <v-icon left>mdi-download</v-icon>
            下载校准后的模型
          </v-btn>
        </div>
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
import { ref, computed } from 'vue'
import { innovationAPI } from '@/services/api'
import { toast } from 'vue3-toastify'

const selectedMethod = ref<'height' | 'reference_object' | 'aruco' | null>(null)
const modelFile = ref<File | null>(null)
const modelPath = ref('')
const calibrating = ref(false)
const validating = ref(false)
const calibrationResult = ref<any>(null)
const validationResult = ref<any>(null)
const error = ref('')

// 校准参数
const heightParams = ref({
  targetHeight: 170,
  referenceHeight: 100
})

const referenceParams = ref({
  imageFile: null as File | null,
  referenceType: 'credit_card',
  targetSize: 85.6
})

const arucoParams = ref({
  imageFile: null as File | null,
  markerSize: 50
})

const validationParams = ref({
  expectedHeight: 170
})

// 参考物体选项
const referenceObjects = [
  { title: '信用卡', value: 'credit_card' },
  { title: 'A4纸', value: 'a4_paper' },
  { title: '硬币', value: 'coin' }
]

const canCalibrate = computed(() => {
  if (!selectedMethod.value) return false
  
  const hasModel = modelFile.value || modelPath.value.trim()
  if (!hasModel) return false
  
  switch (selectedMethod.value) {
    case 'height':
      return heightParams.value.targetHeight > 0 && heightParams.value.referenceHeight > 0
    case 'reference_object':
      return referenceParams.value.imageFile && referenceParams.value.targetSize > 0
    case 'aruco':
      return arucoParams.value.imageFile && arucoParams.value.markerSize > 0
    default:
      return false
  }
})

const startCalibration = async () => {
  const path = modelPath.value.trim() || (modelFile.value ? modelFile.value.name : '')
  if (!path) {
    toast.error('请选择模型文件或输入路径')
    return
  }

  calibrating.value = true
  error.value = ''
  
  try {
    let data: any = {
      mesh_path: path
    }
    
    switch (selectedMethod.value) {
      case 'height':
        data.type = 'height'
        data.target_height = heightParams.value.targetHeight
        data.reference_height = heightParams.value.referenceHeight
        break
        
      case 'reference_object':
        data.type = 'reference_object'
        data.image_path = referenceParams.value.imageFile?.name || ''
        data.reference_type = referenceParams.value.referenceType
        data.target_size = referenceParams.value.targetSize
        break
        
      case 'aruco':
        data.type = 'aruco'
        data.image_path = arucoParams.value.imageFile?.name || ''
        data.marker_size = arucoParams.value.markerSize
        break
    }
    
    const response = await innovationAPI.calibrateScale(data)
    calibrationResult.value = response.data.calibration_result
    toast.success('尺寸校准完成！')
  } catch (err: any) {
    error.value = err.response?.data?.error || '校准失败，请稍后重试'
    toast.error('尺寸校准失败')
  } finally {
    calibrating.value = false
  }
}

const validateCalibration = async () => {
  if (!calibrationResult.value || !validationParams.value.expectedHeight) {
    toast.error('请先完成校准并输入期望高度')
    return
  }

  validating.value = true
  error.value = ''
  
  try {
    const data = {
      original_path: modelPath.value.trim() || (modelFile.value ? modelFile.value.name : ''),
      calibrated_path: calibrationResult.value.calibrated_path,
      expected_height: validationParams.value.expectedHeight
    }
    
    const response = await innovationAPI.validateCalibration(data)
    validationResult.value = response.data.validation_result
    toast.success('验证完成！')
  } catch (err: any) {
    error.value = err.response?.data?.error || '验证失败，请稍后重试'
    toast.error('验证失败')
  } finally {
    validating.value = false
  }
}

const downloadCalibratedModel = () => {
  if (calibrationResult.value?.calibrated_path) {
    // 这里应该实现下载逻辑
    toast.info('下载功能开发中...')
  }
}

const getMethodName = (method: string): string => {
  const names: { [key: string]: string } = {
    'height_reference': '身高校准',
    'reference_object': '参考物体校准',
    'aruco_marker': 'Aruco标记校准'
  }
  return names[method] || method
}

const getFileName = (path: string): string => {
  return path.split('/').pop() || path
}

const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}
</script>

<style scoped>
.scale-calibrator {
  border-radius: 12px;
}

.calibration-methods {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.method-card {
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.method-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.selected-method {
  border-color: var(--v-primary-base);
  background-color: #f3f8ff;
}

.calibration-config {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.calibration-result {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.result-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.result-item span:first-child {
  font-weight: 500;
}
</style>
