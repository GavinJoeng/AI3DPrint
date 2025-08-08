<template>
  <v-dialog
    v-model="dialog"
    max-width="800px"
    persistent
  >
    <v-card>
      <v-card-title class="d-flex justify-space-between align-center">
        <span>3D模型预览</span>
        <v-btn
          icon="mdi-close"
          variant="text"
          @click="closeDialog"
        ></v-btn>
      </v-card-title>
      
      <v-card-text class="pa-0">
        <div v-if="loading" class="d-flex justify-center align-center py-16">
          <v-progress-circular indeterminate size="64" color="primary"></v-progress-circular>
          <p class="text-h6 text-grey-darken-1 ml-4">加载3D模型中...</p>
        </div>
        
        <div v-else-if="error" class="d-flex justify-center align-center py-16">
          <v-icon size="64" color="error" class="mb-4">mdi-alert-circle</v-icon>
          <p class="text-h6 text-grey-darken-1">{{ error }}</p>
        </div>
        
        <ModelViewer
          v-else
          :model-url="modelUrl || ''"
          :file-type="fileType || 'obj'"
        />
      </v-card-text>
      
      <v-card-actions class="pa-6">
        <v-spacer></v-spacer>
        <v-btn
          color="primary"
          variant="outlined"
          @click="downloadModel"
        >
          <v-icon left>mdi-download</v-icon>
          下载模型
        </v-btn>
        <v-btn
          color="primary"
          @click="closeDialog"
        >
          关闭
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import ModelViewer from './ModelViewer.vue'

interface Props {
  model: boolean
  modelUrl?: string
  fileType?: 'obj' | 'stl'
}

const props = defineProps<Props>()
const emit = defineEmits(['update:model'])

const dialog = ref(false)
const loading = ref(false)
const error = ref('')

// 监听model属性变化
watch(() => props.model, (newVal) => {
  dialog.value = newVal
  if (newVal) {
    loadModel()
  }
})

// 监听对话框状态变化
watch(dialog, (newVal) => {
  emit('update:model', newVal)
})

// 加载模型
const loadModel = async () => {
  if (!props.modelUrl) {
    error.value = '模型URL不存在'
    return
  }
  
  loading.value = true
  error.value = ''
  
  try {
    // 检查文件是否可访问
    const response = await fetch(props.modelUrl, { method: 'HEAD' })
    if (!response.ok) {
      throw new Error('模型文件无法访问')
    }
    
    // 模拟加载时间
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    loading.value = false
  } catch (err) {
    loading.value = false
    error.value = err instanceof Error ? err.message : '加载模型失败'
  }
}

// 关闭对话框
const closeDialog = () => {
  dialog.value = false
}

// 下载模型
const downloadModel = () => {
  if (!props.modelUrl) return
  
  const link = document.createElement('a')
  link.href = props.modelUrl
  link.download = `model.${props.fileType}`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}
</script> 