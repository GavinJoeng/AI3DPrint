<template>
  <v-card class="printability-checker" elevation="2">
    <v-card-title class="d-flex align-center">
      <v-icon class="mr-3" color="primary">mdi-printer-3d</v-icon>
      可打印性检查与自动修复
    </v-card-title>
    
    <v-card-text>
      <!-- 模型选择 -->
      <div class="model-selection mb-6">
        <h4 class="text-h6 mb-4">选择3D模型文件</h4>
        
        <v-row>
          <v-col cols="12" md="6">
            <v-file-input
              v-model="selectedFile"
              accept=".obj,.stl"
              label="选择OBJ或STL文件"
              variant="outlined"
              prepend-icon="mdi-file"
              @change="handleFileSelect"
              :rules="[v => !!v || '请选择文件']"
            ></v-file-input>
          </v-col>
          
          <v-col cols="12" md="6">
            <v-text-field
              v-model="meshPath"
              label="或输入模型路径"
              variant="outlined"
              placeholder="/path/to/model.obj"
              prepend-icon="mdi-folder"
            ></v-text-field>
          </v-col>
        </v-row>
        
        <div class="text-center mt-4">
          <v-btn
            color="primary"
            @click="checkPrintability"
            :loading="checking"
            :disabled="!canCheck"
            size="large"
          >
            <v-icon left>mdi-magnify</v-icon>
            开始检查
          </v-btn>
        </div>
      </div>
      
      <!-- 检查结果 -->
      <div v-if="checkResult" class="check-result">
        <v-divider class="mb-6"></v-divider>
        
        <h4 class="text-h6 mb-4">检查结果</h4>
        
        <!-- 总体评分 -->
        <v-card variant="outlined" class="mb-4">
          <v-card-text>
            <div class="d-flex align-center justify-space-between">
              <div>
                <h5 class="text-h6 mb-1">可打印性评分</h5>
                <p class="text-body-2 text-grey-600">基于几何完整性、支撑需求等因素</p>
              </div>
              <div class="text-center">
                <div class="score-circle" :class="getScoreClass(checkResult.printability_score)">
                  {{ checkResult.printability_score }}/100
                </div>
              </div>
            </div>
          </v-card-text>
        </v-card>
        
        <!-- 详细检查项目 -->
        <v-row>
          <v-col cols="12" md="6">
            <v-card variant="outlined" class="h-100">
              <v-card-title class="text-h6">几何检查</v-card-title>
              <v-card-text>
                <div class="check-item">
                  <span>模型完整性:</span>
                  <v-chip :color="getStatusColor(checkResult.geometry.integrity)" size="small">
                    {{ checkResult.geometry.integrity }}
                  </v-chip>
                </div>
                <div class="check-item">
                  <span>面片数量:</span>
                  <span class="text-body-2">{{ checkResult.geometry.face_count }} 个面</span>
                </div>
                <div class="check-item">
                  <span>顶点数量:</span>
                  <span class="text-body-2">{{ checkResult.geometry.vertex_count }} 个顶点</span>
                </div>
                <div class="check-item">
                  <span>模型尺寸:</span>
                  <span class="text-body-2">{{ formatDimensions(checkResult.geometry.dimensions) }}</span>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" md="6">
            <v-card variant="outlined" class="h-100">
              <v-card-title class="text-h6">打印性分析</v-card-title>
              <v-card-text>
                <div class="check-item">
                  <span>支撑需求:</span>
                  <v-chip :color="getStatusColor(checkResult.printability.support_needed)" size="small">
                    {{ checkResult.printability.support_needed }}
                  </v-chip>
                </div>
                <div class="check-item">
                  <span>底座稳定性:</span>
                  <v-chip :color="getStatusColor(checkResult.printability.base_stability)" size="small">
                    {{ checkResult.printability.base_stability }}
                  </v-chip>
                </div>
                <div class="check-item">
                  <span>悬垂角度:</span>
                  <span class="text-body-2">{{ checkResult.printability.overhang_angle }}°</span>
                </div>
                <div class="check-item">
                  <span>预估时间:</span>
                  <span class="text-body-2">{{ formatTime(checkResult.printability.estimated_time) }}</span>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
        
        <!-- 问题列表 -->
        <v-card variant="outlined" class="mt-4">
          <v-card-title class="text-h6">
            <v-icon left color="warning">mdi-alert</v-icon>
            发现的问题
          </v-card-title>
          <v-card-text>
            <v-list v-if="checkResult.issues.length > 0">
              <v-list-item v-for="(issue, index) in checkResult.issues" :key="index">
                <template v-slot:prepend>
                  <v-icon :color="getIssueColor(issue.severity)">{{ getIssueIcon(issue.severity) }}</v-icon>
                </template>
                <v-list-item-title>{{ issue.description }}</v-list-item-title>
                <v-list-item-subtitle>{{ issue.suggestion }}</v-list-item-subtitle>
              </v-list-item>
            </v-list>
            <v-alert v-else type="success" variant="tonal">
              没有发现严重问题，模型可以直接打印！
            </v-alert>
          </v-card-text>
        </v-card>
        
        <!-- 自动修复 -->
        <v-card variant="outlined" class="mt-4">
          <v-card-title class="text-h6">
            <v-icon left color="info">mdi-wrench</v-icon>
            自动修复
          </v-card-title>
          <v-card-text>
            <p class="text-body-2 text-grey-600 mb-4">
              系统可以自动修复一些常见的几何问题，如非流形边、重复顶点等。
            </p>
            
            <div class="d-flex gap-3">
              <v-btn
                color="info"
                @click="autoFixMesh"
                :loading="fixing"
                :disabled="fixing || !checkResult.issues.length"
              >
                <v-icon left>mdi-auto-fix</v-icon>
                自动修复
              </v-btn>
              
              <v-btn
                v-if="fixResult"
                color="success"
                variant="outlined"
                @click="downloadFixedModel"
              >
                <v-icon left>mdi-download</v-icon>
                下载修复后的模型
              </v-btn>
            </div>
            
            <!-- 修复结果 -->
            <div v-if="fixResult" class="mt-4">
              <v-alert type="success" variant="tonal">
                <template v-slot:title>
                  <strong>修复完成！</strong>
                </template>
                <p>已修复 {{ fixResult.fixed_issues.length }} 个问题</p>
                <ul class="mt-2">
                  <li v-for="(issue, index) in fixResult.fixed_issues" :key="index">
                    {{ issue }}
                  </li>
                </ul>
              </v-alert>
            </div>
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
import { ref, computed } from 'vue'
import { innovationAPI } from '@/services/api'
import { toast } from 'vue3-toastify'

const selectedFile = ref<File | null>(null)
const meshPath = ref('')
const checking = ref(false)
const fixing = ref(false)
const checkResult = ref<any>(null)
const fixResult = ref<any>(null)
const error = ref('')

const canCheck = computed(() => {
  return selectedFile.value || meshPath.value.trim()
})

const handleFileSelect = (file: File | null) => {
  if (file) {
    // 这里可以添加文件验证逻辑
    console.log('Selected file:', file.name)
  }
}

const checkPrintability = async () => {
  const path = meshPath.value.trim() || (selectedFile.value ? selectedFile.value.name : '')
  if (!path) {
    toast.error('请选择模型文件或输入路径')
    return
  }

  checking.value = true
  error.value = ''
  
  try {
    const response = await innovationAPI.checkPrintability(path)
    checkResult.value = response.data.printability
    toast.success('可打印性检查完成！')
  } catch (err: any) {
    error.value = err.response?.data?.error || '检查失败，请稍后重试'
    toast.error('可打印性检查失败')
  } finally {
    checking.value = false
  }
}

const autoFixMesh = async () => {
  const path = meshPath.value.trim() || (selectedFile.value ? selectedFile.value.name : '')
  if (!path) {
    toast.error('请选择模型文件或输入路径')
    return
  }

  fixing.value = true
  error.value = ''
  
  try {
    const response = await innovationAPI.autoFixMesh(path)
    fixResult.value = response.data.fix_result
    toast.success('自动修复完成！')
  } catch (err: any) {
    error.value = err.response?.data?.error || '修复失败，请稍后重试'
    toast.error('自动修复失败')
  } finally {
    fixing.value = false
  }
}

const downloadFixedModel = () => {
  if (fixResult.value?.fixed_path) {
    // 这里应该实现下载逻辑
    toast.info('下载功能开发中...')
  }
}

const getScoreClass = (score: number): string => {
  if (score >= 80) return 'score-excellent'
  if (score >= 60) return 'score-good'
  if (score >= 40) return 'score-fair'
  return 'score-poor'
}

const getStatusColor = (status: string): string => {
  const colors: { [key: string]: string } = {
    'good': 'success',
    'warning': 'warning',
    'error': 'error',
    'excellent': 'success',
    'fair': 'warning',
    'poor': 'error'
  }
  return colors[status] || 'grey'
}

const getIssueColor = (severity: string): string => {
  const colors: { [key: string]: string } = {
    'low': 'info',
    'medium': 'warning',
    'high': 'error',
    'critical': 'error'
  }
  return colors[severity] || 'grey'
}

const getIssueIcon = (severity: string): string => {
  const icons: { [key: string]: string } = {
    'low': 'mdi-information',
    'medium': 'mdi-alert',
    'high': 'mdi-alert-circle',
    'critical': 'mdi-alert-octagon'
  }
  return icons[severity] || 'mdi-information'
}

const formatDimensions = (dimensions: any): string => {
  if (!dimensions) return '未知'
  return `${dimensions.x.toFixed(1)} × ${dimensions.y.toFixed(1)} × ${dimensions.z.toFixed(1)} mm`
}

const formatTime = (minutes: number): string => {
  if (!minutes) return '未知'
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (hours > 0) {
    return `${hours}小时${mins}分钟`
  }
  return `${mins}分钟`
}
</script>

<style scoped>
.printability-checker {
  border-radius: 12px;
}

.model-selection {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.check-result {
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

.check-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.check-item span:first-child {
  font-weight: 500;
}
</style>
