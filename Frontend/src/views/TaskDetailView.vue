<template>
  <div>
    <v-container class="py-8">
      <!-- 返回按钮 -->
      <v-row class="mb-6">
        <v-col cols="12">
          <v-btn
            variant="text"
            @click="$router.go(-1)"
            class="mb-4"
          >
            <v-icon left>mdi-arrow-left</v-icon>
            返回
          </v-btn>
        </v-col>
      </v-row>

      <!-- 加载状态 -->
      <v-row v-if="taskStore.loading">
        <v-col cols="12" class="text-center py-16">
          <v-progress-circular indeterminate size="64" color="primary"></v-progress-circular>
          <p class="text-h6 text-grey-darken-1 mt-4">加载中...</p>
        </v-col>
      </v-row>

      <!-- 任务详情 -->
      <v-row v-else-if="taskStore.currentTask">
        <v-col cols="12" lg="8">
          <!-- 任务状态卡片 -->
          <v-card class="mb-6" elevation="2">
            <v-card-title class="d-flex justify-space-between align-center">
              <span>任务状态</span>
              <v-chip
                :color="getStatusColor(taskStore.currentTask.status)"
                size="large"
              >
                {{ getStatusText(taskStore.currentTask.status) }}
              </v-chip>
            </v-card-title>
            <v-card-text>
              <v-row>
                <v-col cols="12" sm="6">
                  <div class="text-caption text-grey-darken-1">任务ID</div>
                  <div class="text-h6">#{{ taskStore.currentTask.id }}</div>
                </v-col>
                <v-col cols="12" sm="6">
                  <div class="text-caption text-grey-darken-1">创建时间</div>
                  <div class="text-h6">{{ formatDate(taskStore.currentTask.created_at) }}</div>
                </v-col>
                <v-col cols="12" sm="6">
                  <div class="text-caption text-grey-darken-1">更新时间</div>
                  <div class="text-h6">{{ formatDate(taskStore.currentTask.updated_at) }}</div>
                </v-col>
                <v-col cols="12" sm="6">
                  <div class="text-caption text-grey-darken-1">用户ID</div>
                  <div class="text-h6">{{ taskStore.currentTask.user_id }}</div>
                </v-col>
              </v-row>
            </v-card-text>
          </v-card>

          <!-- 原始图片 -->
          <v-card class="mb-6" elevation="2">
            <v-card-title>原始图片</v-card-title>
            <v-card-text>
              <div v-if="taskStore.currentTask.photo_url" class="text-caption text-grey-darken-1 mb-2">
                图片URL: {{ taskStore.currentTask.photo_url }}
              </div>
              <v-img
                v-if="taskStore.currentTask.photo_url"
                :src="taskStore.currentTask.photo_url"
                max-height="400"
                contain
                class="mx-auto"
                @error="handleImageError"
              ></v-img>
              <div v-else class="text-center py-8">
                <v-icon size="64" color="grey-lighten-1" class="mb-4">mdi-image-off</v-icon>
                <p class="text-grey-darken-1">图片URL不存在</p>
              </div>
            </v-card-text>
          </v-card>

          <!-- 处理结果 -->
          <v-card v-if="taskStore.currentTask.result_url" elevation="2">
            <v-card-title>3D模型结果</v-card-title>
            <v-card-text>
              <v-img
                :src="taskStore.currentTask.result_url"
                max-height="400"
                contain
                class="mx-auto"
              ></v-img>
              <div class="text-center mt-4">
                <v-btn
                  color="primary"
                  @click="downloadResult"
                >
                  <v-icon left>mdi-download</v-icon>
                  下载3D模型
                </v-btn>
              </div>
            </v-card-text>
          </v-card>

          <!-- 3D模型文件 -->
          <v-card v-if="taskStore.currentTask.obj_url || taskStore.currentTask.stl_url" elevation="2" class="mt-6">
            <v-card-title>3D模型文件</v-card-title>
            <v-card-text>
              <v-row>
                <!-- OBJ文件 -->
                <v-col cols="12" md="6" v-if="taskStore.currentTask.obj_url">
                  <v-card variant="outlined" class="pa-4">
                    <div class="d-flex align-center mb-3">
                      <v-icon color="primary" class="mr-3">mdi-cube-outline</v-icon>
                      <div>
                        <h4 class="text-h6 mb-1">OBJ文件</h4>
                        <p class="text-caption text-grey-600">3D模型原始格式</p>
                      </div>
                    </div>
                    <div class="d-flex gap-2">
                      <v-btn
                        color="primary"
                        variant="outlined"
                        size="small"
                        @click="previewObjModel"
                      >
                        <v-icon left>mdi-eye</v-icon>
                        预览
                      </v-btn>
                      <v-btn
                        color="success"
                        variant="outlined"
                        size="small"
                        @click="downloadObjFile"
                      >
                        <v-icon left>mdi-download</v-icon>
                        下载
                      </v-btn>
                    </div>
                  </v-card>
                </v-col>

                <!-- STL文件 -->
                <v-col cols="12" md="6" v-if="taskStore.currentTask.stl_url">
                  <v-card variant="outlined" class="pa-4">
                    <div class="d-flex align-center mb-3">
                      <v-icon color="success" class="mr-3">mdi-printer-3d</v-icon>
                      <div>
                        <h4 class="text-h6 mb-1">STL文件</h4>
                        <p class="text-caption text-grey-600">3D打印格式</p>
                      </div>
                    </div>
                    <div class="d-flex gap-2">
                      <v-btn
                        color="primary"
                        variant="outlined"
                        size="small"
                        @click="previewStlModel"
                      >
                        <v-icon left>mdi-eye</v-icon>
                        预览
                      </v-btn>
                      <v-btn
                        color="success"
                        variant="outlined"
                        size="small"
                        @click="downloadStlFile"
                      >
                        <v-icon left>mdi-download</v-icon>
                        下载
                      </v-btn>
                    </div>
                  </v-card>
                </v-col>
              </v-row>
            </v-card-text>
          </v-card>

          <!-- 错误信息 -->
          <v-card v-if="taskStore.currentTask.error_message" class="mt-6" elevation="2">
            <v-card-title class="text-error">
              <v-icon left>mdi-alert-circle</v-icon>
              错误信息
            </v-card-title>
            <v-card-text>
              <v-alert
                type="error"
                variant="tonal"
                class="mb-0"
              >
                {{ taskStore.currentTask.error_message }}
              </v-alert>
            </v-card-text>
          </v-card>
        </v-col>

        <!-- 侧边栏 -->
        <v-col cols="12" lg="4">
          <!-- 操作面板 -->
          <v-card class="mb-6" elevation="2">
            <v-card-title>操作</v-card-title>
            <v-card-text>
              <v-btn
                v-if="taskStore.currentTask.status === 'uploaded'"
                color="primary"
                block
                class="mb-3"
                @click="processTask"
                :loading="processing"
              >
                <v-icon left>mdi-play</v-icon>
                开始处理
              </v-btn>

              <v-btn
                v-if="taskStore.currentTask.status === 'failed'"
                color="warning"
                block
                class="mb-3"
                @click="retryTask"
                :loading="processing"
              >
                <v-icon left>mdi-refresh</v-icon>
                重试任务
              </v-btn>

              <v-btn
                v-if="['uploaded', 'ai_processing', 'converting'].includes(taskStore.currentTask.status)"
                color="error"
                block
                class="mb-3"
                @click="cancelTask"
                :loading="processing"
              >
                <v-icon left>mdi-cancel</v-icon>
                取消任务
              </v-btn>

              <v-btn
                v-if="taskStore.currentTask.status === 'completed'"
                color="success"
                block
                class="mb-3"
                @click="createOrder"
              >
                <v-icon left>mdi-shopping</v-icon>
                创建订单
              </v-btn>

              <v-divider class="my-4"></v-divider>

              <v-btn
                variant="outlined"
                block
                @click="refreshTask"
                :loading="refreshing"
              >
                <v-icon left>mdi-refresh</v-icon>
                刷新状态
              </v-btn>
            </v-card-text>
          </v-card>

          <!-- 处理进度 -->
          <v-card v-if="['ai_processing', 'converting'].includes(taskStore.currentTask.status)" elevation="2">
            <v-card-title>处理进度</v-card-title>
            <v-card-text>
              <v-progress-linear
                :model-value="taskStore.currentTask.status === 'ai_processing' ? taskStore.currentTask.ai_progress : taskStore.currentTask.conversion_progress"
                color="primary"
                class="mb-4"
              ></v-progress-linear>
              <p class="text-caption text-grey-darken-1">
                {{ taskStore.currentTask.status === 'ai_processing' ? 'AI正在处理您的图片' : '正在转换文件格式' }}，请稍候...
              </p>
            </v-card-text>
          </v-card>

          <!-- 任务信息 -->
          <v-card elevation="2">
            <v-card-title>任务信息</v-card-title>
            <v-card-text>
              <v-list>
                <v-list-item>
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-calendar</v-icon>
                  </template>
                  <v-list-item-title>创建时间</v-list-item-title>
                  <v-list-item-subtitle>
                    {{ formatDate(taskStore.currentTask.created_at) }}
                  </v-list-item-subtitle>
                </v-list-item>

                <v-list-item>
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-clock</v-icon>
                  </template>
                  <v-list-item-title>更新时间</v-list-item-title>
                  <v-list-item-subtitle>
                    {{ formatDate(taskStore.currentTask.updated_at) }}
                  </v-list-item-subtitle>
                </v-list-item>

                <v-list-item>
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-account</v-icon>
                  </template>
                  <v-list-item-title>用户ID</v-list-item-title>
                  <v-list-item-subtitle>
                    {{ taskStore.currentTask.user_id }}
                  </v-list-item-subtitle>
                </v-list-item>
              </v-list>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- 任务不存在 -->
      <v-row v-else>
        <v-col cols="12" class="text-center py-16">
          <v-icon size="96" color="grey-lighten-1" class="mb-4">mdi-alert-circle</v-icon>
          <h3 class="text-h5 text-grey-darken-1 mb-2">任务不存在</h3>
          <p class="text-body-1 text-grey-darken-1 mb-6">
            您访问的任务不存在或已被删除
          </p>
          <v-btn
            color="primary"
            size="large"
            @click="$router.push('/tasks')"
          >
            <v-icon left>mdi-format-list-bulleted</v-icon>
            返回任务列表
          </v-btn>
        </v-col>
      </v-row>
    </v-container>

    <!-- 3D模型预览对话框 -->
    <ModelPreviewDialog
      v-model:model="showModelPreview"
      :model-url="previewModelUrl"
      :file-type="previewFileType"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useTaskStore } from '@/stores/task'
import ModelPreviewDialog from '@/components/ModelPreviewDialog.vue'

const route = useRoute()
const router = useRouter()
const taskStore = useTaskStore()

const processing = ref(false)
const refreshing = ref(false)
let statusInterval: number | null = null

// 3D模型预览相关
const showModelPreview = ref(false)
const previewModelUrl = ref('')
const previewFileType = ref<'obj' | 'stl'>('obj')

// 获取任务详情
const fetchTask = async () => {
  const taskId = parseInt(route.params.id as string)
  if (taskId) {
    try {
      await taskStore.fetchTask(taskId)
    } catch (error) {
      console.error('获取任务详情失败:', error)
      // 如果获取失败，跳转到任务列表
      router.push('/tasks')
    }
  } else {
    // 如果没有有效的任务ID，跳转到任务列表
    router.push('/tasks')
  }
}

// 处理任务
const processTask = async () => {
  if (!taskStore.currentTask) return
  
  try {
    processing.value = true
    await taskStore.processTask(taskStore.currentTask.id)
  } catch (error) {
    console.error('处理任务失败:', error)
  } finally {
    processing.value = false
  }
}

// 重试任务
const retryTask = async () => {
  if (!taskStore.currentTask) return
  
  try {
    processing.value = true
    await taskStore.retryTask(taskStore.currentTask.id)
  } catch (error) {
    console.error('重试任务失败:', error)
  } finally {
    processing.value = false
  }
}

// 取消任务
const cancelTask = async () => {
  if (!taskStore.currentTask) return
  
  try {
    processing.value = true
    await taskStore.cancelTask(taskStore.currentTask.id)
  } catch (error) {
    console.error('取消任务失败:', error)
  } finally {
    processing.value = false
  }
}

// 刷新任务状态
const refreshTask = async () => {
  if (!taskStore.currentTask) return
  
  try {
    refreshing.value = true
    await taskStore.getTaskStatus(taskStore.currentTask.id)
  } catch (error) {
    console.error('刷新任务状态失败:', error)
  } finally {
    refreshing.value = false
  }
}

// 创建订单
const createOrder = () => {
  if (!taskStore.currentTask) return
  router.push(`/orders/create?taskId=${taskStore.currentTask.id}`)
}

// 下载结果
const downloadResult = () => {
  if (!taskStore.currentTask?.result_url) return
  
  const link = document.createElement('a')
  link.href = taskStore.currentTask.result_url
  link.download = `3d-model-${taskStore.currentTask.id}.stl`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 预览OBJ模型
const previewObjModel = () => {
  if (!taskStore.currentTask?.obj_url) return
  previewModelUrl.value = taskStore.currentTask.obj_url
  previewFileType.value = 'obj'
  showModelPreview.value = true
}

// 下载OBJ文件
const downloadObjFile = () => {
  if (!taskStore.currentTask?.obj_url) return
  const link = document.createElement('a')
  link.href = taskStore.currentTask.obj_url
  link.download = `3d-model-${taskStore.currentTask.id}.obj`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 预览STL模型
const previewStlModel = () => {
  if (!taskStore.currentTask?.stl_url) return
  previewModelUrl.value = taskStore.currentTask.stl_url
  previewFileType.value = 'stl'
  showModelPreview.value = true
}

// 下载STL文件
const downloadStlFile = () => {
  if (!taskStore.currentTask?.stl_url) return
  const link = document.createElement('a')
  link.href = taskStore.currentTask.stl_url
  link.download = `3d-model-${taskStore.currentTask.id}.stl`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 处理图片加载错误
const handleImageError = (event: any) => {
  console.error('图片加载失败:', event)
  // 可以在这里添加一些用户友好的提示或处理逻辑
}

// 获取状态颜色
const getStatusColor = (status: string) => {
  const colors = {
    uploaded: 'warning',
    ai_processing: 'info',
    ai_completed: 'success',
    converting: 'info',
    ready_to_print: 'success',
    queued: 'warning',
    printing: 'info',
    paused: 'warning',
    completed: 'success',
    failed: 'error',
    cancelled: 'grey'
  }
  return colors[status as keyof typeof colors] || 'grey'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const texts = {
    uploaded: '已上传',
    ai_processing: 'AI处理中',
    ai_completed: 'AI处理完成',
    converting: '格式转换中',
    ready_to_print: '准备打印',
    queued: '排队中',
    printing: '打印中',
    paused: '已暂停',
    completed: '已完成',
    failed: '失败',
    cancelled: '已取消'
  }
  return texts[status as keyof typeof texts] || status
}

// 格式化日期
const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleString('zh-CN')
}

// 自动刷新状态
const startStatusPolling = () => {
  if (['ai_processing', 'converting', 'printing'].includes(taskStore.currentTask?.status || '')) {
    statusInterval = setInterval(async () => {
      if (taskStore.currentTask) {
        await taskStore.getTaskStatus(taskStore.currentTask.id)
        // 如果任务完成或失败，停止轮询
        if (['completed', 'failed', 'cancelled'].includes(taskStore.currentTask.status)) {
          stopStatusPolling()
        }
      }
    }, 5000) // 每5秒刷新一次
  }
}

const stopStatusPolling = () => {
  if (statusInterval) {
    clearInterval(statusInterval)
    statusInterval = null
  }
}

// 初始化
onMounted(async () => {
  await fetchTask()
  startStatusPolling()
})

// 清理
onUnmounted(() => {
  stopStatusPolling()
})
</script> 