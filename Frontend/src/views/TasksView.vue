<template>
  <div>
    <!-- 現代化頁面標題區域 -->
    <v-container fluid class="pa-0">
      <v-row
        style="background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #f5576c 75%, #4facfe 100%);"
        class="py-16"
        align="center"
      >
        <v-col cols="12">
          <v-container>
            <v-row align="center">
              <v-col cols="12" md="8">
                <h1 class="text-h2 text-h1-md font-weight-black text-white mb-4">我的任務</h1>
                <p class="text-h5 text-white mb-0 opacity-80">管理您的3D打印任務，追蹤進度</p>
              </v-col>
              <v-col cols="12" md="4" class="text-center text-md-end">
                <v-btn
                  color="white"
                  variant="elevated"
                  size="large"
                  prepend-icon="mdi-plus"
                  @click="navigateToUpload"
                  class="mb-2 mb-md-0 px-6 py-4"
                  elevation="8"
                >
                  新建任務
                </v-btn>
              </v-col>
            </v-row>
          </v-container>
        </v-col>
      </v-row>
    </v-container>

    <v-container class="py-12">
      <!-- 現代化統計卡片 -->
      <v-row class="mb-12">
        <v-col cols="6" sm="3" class="mb-6">
          <v-card
            class="stat-card h-100"
            elevation="8"
            hover
          >
            <div class="stat-icon-wrapper primary-gradient">
              <v-icon size="40" color="white">mdi-format-list-bulleted</v-icon>
            </div>
            <v-card-text class="text-center pa-6">
              <div class="text-h3 font-weight-black text-primary mb-2">{{ statistics.total }}</div>
              <div class="text-body-1 text-grey-600">總任務數</div>
            </v-card-text>
          </v-card>
        </v-col>
        
        <v-col cols="6" sm="3" class="mb-6">
          <v-card
            class="stat-card h-100"
            elevation="8"
            hover
          >
            <div class="stat-icon-wrapper success-gradient">
              <v-icon size="40" color="white">mdi-check-circle</v-icon>
            </div>
            <v-card-text class="text-center pa-6">
              <div class="text-h3 font-weight-black text-success mb-2">{{ statistics.completed }}</div>
              <div class="text-body-1 text-grey-600">已完成</div>
            </v-card-text>
          </v-card>
        </v-col>
        
        <v-col cols="6" sm="3" class="mb-6">
          <v-card
            class="stat-card h-100"
            elevation="8"
            hover
          >
            <div class="stat-icon-wrapper warning-gradient">
              <v-icon size="40" color="white">mdi-clock-outline</v-icon>
            </div>
            <v-card-text class="text-center pa-6">
              <div class="text-h3 font-weight-black text-warning mb-2">{{ statistics.pending }}</div>
              <div class="text-body-1 text-grey-600">進行中</div>
            </v-card-text>
          </v-card>
        </v-col>
        
        <v-col cols="6" sm="3" class="mb-6">
          <v-card
            class="stat-card h-100"
            elevation="8"
            hover
          >
            <div class="stat-icon-wrapper error-gradient">
              <v-icon size="40" color="white">mdi-alert-circle</v-icon>
            </div>
            <v-card-text class="text-center pa-6">
              <div class="text-h3 font-weight-black text-error mb-2">{{ statistics.failed }}</div>
              <div class="text-body-1 text-grey-600">失敗</div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- 現代化篩選和搜索 -->
      <v-card class="mb-12" elevation="8" style="border-radius: 20px;">
        <v-card-text class="pa-8">
          <v-row>
            <v-col cols="12" sm="6" lg="4" class="mb-4">
              <v-text-field
                v-model="searchQuery"
                prepend-icon="mdi-magnify"
                placeholder="搜索任務..."
                variant="outlined"
                density="comfortable"
                hide-details
                clearable
                @update:model-value="filterTasks"
                style="border-radius: 12px;"
              ></v-text-field>
            </v-col>
            
            <v-col cols="12" sm="6" lg="3" class="mb-4">
              <v-select
                v-model="statusFilter"
                :items="statusOptions"
                prepend-icon="mdi-filter"
                placeholder="狀態篩選"
                variant="outlined"
                density="comfortable"
                hide-details
                clearable
                @update:model-value="filterTasks"
                style="border-radius: 12px;"
              ></v-select>
            </v-col>
            
            <v-col cols="12" sm="6" lg="3" class="mb-4">
              <v-btn
                color="primary"
                prepend-icon="mdi-refresh"
                @click="loadTasks"
                :loading="loading"
                variant="elevated"
                class="w-100 h-100"
                style="border-radius: 12px;"
              >
                刷新
              </v-btn>
            </v-col>
            
            <v-col cols="12" sm="6" lg="2" class="mb-4">
              <v-btn
                color="secondary"
                prepend-icon="mdi-download"
                @click="exportTasks"
                variant="outlined"
                class="w-100 h-100"
                style="border-radius: 12px;"
              >
                導出
              </v-btn>
            </v-col>
          </v-row>
        </v-card-text>
      </v-card>

      <!-- 任務列表 -->
      <div v-if="loading" class="mb-12">
        <v-row>
          <v-col cols="12" sm="6" lg="4" v-for="i in 6" :key="i" class="mb-6">
            <v-card elevation="4" style="border-radius: 20px;">
              <v-skeleton-loader
                type="card"
                class="mx-auto"
              ></v-skeleton-loader>
            </v-card>
          </v-col>
        </v-row>
      </div>

      <!-- 空狀態 -->
      <v-alert
        v-else-if="filteredTasks.length === 0"
        type="info"
        variant="tonal"
        class="mb-12"
        style="border-radius: 16px;"
      >
        <template v-slot:prepend>
          <v-icon size="32">mdi-information</v-icon>
        </template>
        <div class="text-h5 mb-3">暫無任務</div>
        <div class="text-body-1 mb-6">
          {{ searchQuery || statusFilter ? '沒有找到匹配的任務' : '您還沒有創建任何任務' }}
        </div>
        <v-btn
          color="primary"
          prepend-icon="mdi-plus"
          @click="navigateToUpload"
          variant="elevated"
          size="large"
          style="border-radius: 12px;"
        >
          創建第一個任務
        </v-btn>
      </v-alert>

      <!-- 現代化任務卡片列表 -->
      <v-row v-else>
        <v-col
          cols="12"
          sm="6"
          lg="4"
          v-for="task in filteredTasks"
          :key="task.id"
          class="mb-8"
        >
          <v-card
            class="h-100 task-card"
            elevation="8"
            hover
            style="border-radius: 20px;"
          >
            <!-- 任務狀態標籤 -->
            <v-card-text class="pa-0">
              <div class="d-flex justify-space-between align-center pa-6 pb-0">
                <v-chip
                  :color="getStatusColor(task.status)"
                  size="large"
                  variant="elevated"
                  style="border-radius: 12px;"
                >
                  <v-icon start size="20">{{ getStatusIcon(task.status) }}</v-icon>
                  {{ getStatusText(task.status) }}
                </v-chip>
                <v-menu>
                  <template v-slot:activator="{ props }">
                    <v-btn
                      icon="mdi-dots-vertical"
                      variant="text"
                      size="small"
                      v-bind="props"
                      color="grey"
                    ></v-btn>
                  </template>
                  <v-list style="border-radius: 12px;">
                    <v-list-item
                      @click="viewTask(task)"
                      prepend-icon="mdi-eye"
                      title="查看詳情"
                    ></v-list-item>
                    <v-list-item
                      v-if="task.obj_url || task.stl_url"
                      @click="view3DModel(task)"
                      prepend-icon="mdi-eye"
                      title="預覽3D模型"
                    ></v-list-item>
                    <v-list-item
                      v-if="task.obj_url || task.stl_url"
                      @click="downloadTask(task)"
                      prepend-icon="mdi-download"
                      title="下載文件"
                    ></v-list-item>
                    <v-list-item
                      v-if="['uploaded', 'ai_processing', 'converting'].includes(task.status)"
                      @click="cancelTask(task)"
                      prepend-icon="mdi-close"
                      title="取消任務"
                      color="error"
                    ></v-list-item>
                  </v-list>
                </v-menu>
              </div>
            </v-card-text>

            <!-- 任務圖片 -->
            <v-img
              :src="task.photo_url || '/placeholder-image.jpg'"
              height="200"
              cover
              class="bg-grey-lighten-2"
              style="border-radius: 0 0 20px 20px;"
            >
              <template v-slot:placeholder>
                <div class="d-flex align-center justify-center fill-height">
                  <v-icon size="64" color="grey">mdi-image</v-icon>
                </div>
              </template>
            </v-img>

            <!-- 任務信息 -->
            <v-card-text class="pa-6">
              <h3 class="text-h6 font-weight-bold mb-3">任務 #{{ task.id }}</h3>
              <p class="text-body-2 text-grey-600 mb-4">3D模型生成任務</p>
              
              <!-- 任務標籤 -->
              <div class="mb-4">
                <v-chip
                  size="small"
                  variant="outlined"
                  color="primary"
                  class="mr-2 mb-1"
                  style="border-radius: 8px;"
                >
                  3D模型
                </v-chip>
                <v-chip
                  v-if="task.obj_url || task.stl_url"
                  size="small"
                  variant="outlined"
                  color="success"
                  class="mr-2 mb-1"
                  style="border-radius: 8px;"
                >
                  可下载
                </v-chip>
              </div>

              <!-- 進度條 -->
              <div v-if="task.status === 'ai_processing'" class="mb-4">
                <div class="d-flex justify-space-between align-center mb-2">
                  <span class="text-caption text-grey-600">AI處理進度</span>
                  <span class="text-caption text-grey-600">{{ task.ai_progress || 0 }}%</span>
                </div>
                <v-progress-linear
                  :model-value="task.ai_progress || 0"
                  color="primary"
                  height="12"
                  rounded
                  striped
                ></v-progress-linear>
              </div>

              <div v-if="task.status === 'converting'" class="mb-4">
                <div class="d-flex justify-space-between align-center mb-2">
                  <span class="text-caption text-grey-600">格式轉換進度</span>
                  <span class="text-caption text-grey-600">{{ task.conversion_progress || 0 }}%</span>
                </div>
                <v-progress-linear
                  :model-value="task.conversion_progress || 0"
                  color="info"
                  height="12"
                  rounded
                  striped
                ></v-progress-linear>
              </div>

              <!-- 時間信息 -->
              <div class="d-flex justify-space-between align-center text-caption text-grey-600">
                <span>
                  <v-icon size="16" class="mr-1">mdi-calendar</v-icon>
                  {{ formatDate(task.created_at) }}
                </span>
                <span>
                  <v-icon size="16" class="mr-1">mdi-update</v-icon>
                  {{ formatDate(task.updated_at) }}
                </span>
              </div>
            </v-card-text>

            <!-- 操作按鈕 -->
            <v-card-actions class="pa-6 pt-0">
              <v-btn
                color="primary"
                variant="elevated"
                @click="viewTask(task)"
                class="flex-grow-1"
                style="border-radius: 12px;"
              >
                <v-icon start>mdi-eye</v-icon>
                查看詳情
              </v-btn>
              <v-btn
                v-if="task.obj_url || task.stl_url"
                color="success"
                variant="outlined"
                @click="downloadTask(task)"
                class="ml-3"
                style="border-radius: 12px;"
              >
                <v-icon>mdi-download</v-icon>
              </v-btn>
            </v-card-actions>
          </v-card>
        </v-col>
      </v-row>

      <!-- 分頁 -->
      <v-row v-if="totalPages > 1" class="mt-12">
        <v-col cols="12" class="text-center">
          <v-pagination
            v-model="currentPage"
            :length="totalPages"
            :total-visible="7"
            @update:model-value="loadTasks"
            color="primary"
            size="large"
          ></v-pagination>
        </v-col>
      </v-row>
    </v-container>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useTaskStore } from '@/stores/task'
import { toast } from 'vue3-toastify'

const router = useRouter()
const taskStore = useTaskStore()

// 響應式數據
const loading = ref(false)
const searchQuery = ref('')
const statusFilter = ref('')
const currentPage = ref(1)
const totalPages = ref(1)

// 統計數據
const statistics = ref({
  total: 0,
  completed: 0,
  pending: 0,
  failed: 0
})

// 狀態選項
const statusOptions = [
  { title: '全部', value: '' },
  { title: '已上传', value: 'uploaded' },
  { title: 'AI处理中', value: 'ai_processing' },
  { title: 'AI完成', value: 'ai_completed' },
  { title: '转换中', value: 'converting' },
  { title: '准备打印', value: 'ready_to_print' },
  { title: '已完成', value: 'completed' },
  { title: '失败', value: 'failed' }
]

// 計算屬性
const filteredTasks = computed(() => {
  let filtered = taskStore.tasks

  if (searchQuery.value) {
    filtered = filtered.filter(task => 
      task.id.toString().includes(searchQuery.value) ||
      task.status.toLowerCase().includes(searchQuery.value.toLowerCase())
    )
  }

  if (statusFilter.value) {
    filtered = filtered.filter(task => task.status === statusFilter.value)
  }

  return filtered
})

// 方法
const loadTasks = async () => {
  loading.value = true
  try {
    await taskStore.fetchTasks()
    updateStatistics()
    toast.success('任務列表已更新')
  } catch (error) {
    console.error('加載任務失敗:', error)
    toast.error('加載任務失敗')
  } finally {
    loading.value = false
  }
}

const updateStatistics = () => {
  const tasks = taskStore.tasks
  statistics.value = {
    total: tasks.length,
    completed: tasks.filter(t => t.status === 'completed').length,
    pending: tasks.filter(t => ['uploaded', 'ai_processing', 'converting', 'ready_to_print'].includes(t.status)).length,
    failed: tasks.filter(t => t.status === 'failed').length
  }
}

const filterTasks = () => {
  // 篩選邏輯已在computed中處理
}

const getStatusColor = (status: string) => {
  const colors: Record<string, string> = {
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
  return colors[status] || 'grey'
}

const getStatusIcon = (status: string) => {
  const icons: Record<string, string> = {
    uploaded: 'mdi-upload',
    ai_processing: 'mdi-brain',
    ai_completed: 'mdi-check-circle',
    converting: 'mdi-cog-sync',
    ready_to_print: 'mdi-printer-3d',
    queued: 'mdi-clock-outline',
    printing: 'mdi-printer',
    paused: 'mdi-pause-circle',
    completed: 'mdi-check-circle',
    failed: 'mdi-alert-circle',
    cancelled: 'mdi-close-circle'
  }
  return icons[status] || 'mdi-help-circle'
}

const getStatusText = (status: string) => {
  const texts: Record<string, string> = {
    uploaded: '已上传',
    ai_processing: 'AI处理中',
    ai_completed: 'AI完成',
    converting: '转换中',
    ready_to_print: '准备打印',
    queued: '排队中',
    printing: '打印中',
    paused: '已暂停',
    completed: '已完成',
    failed: '失败',
    cancelled: '已取消'
  }
  return texts[status] || status
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString('zh-CN')
}

const navigateToUpload = () => {
  router.push('/upload')
}

const viewTask = (task: any) => {
  router.push(`/task/${task.id}`)
}

const cancelTask = async (task: any) => {
  try {
    await taskStore.cancelTask(task.id)
    toast.success('任務已取消')
  } catch (error) {
    toast.error('取消任務失敗')
  }
}

const downloadTask = (task: any) => {
  if (task.obj_url) {
    const link = document.createElement('a')
    link.href = task.obj_url
    link.download = `model-${task.id}.obj`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    toast.success('OBJ文件下载成功')
  } else if (task.stl_url) {
    const link = document.createElement('a')
    link.href = task.stl_url
    link.download = `model-${task.id}.stl`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    toast.success('STL文件下载成功')
  } else {
    toast.error('没有可下载的文件')
  }
}

const view3DModel = (task: any) => {
  if (task.obj_url) {
    window.open(task.obj_url, '_blank')
  } else if (task.stl_url) {
    window.open(task.stl_url, '_blank')
  } else {
    toast.error('没有可预览的3D模型文件')
  }
}

const exportTasks = () => {
  toast.success('任務數據導出中...')
}

// 生命週期
onMounted(() => {
  loadTasks()
})
</script>

<style scoped>
.stat-card {
  border-radius: 20px;
  overflow: hidden;
  transition: all 0.3s ease;
  position: relative;
}

.stat-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 16px 32px rgba(0, 0, 0, 0.1) !important;
}

.stat-icon-wrapper {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  position: relative;
}

.primary-gradient {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.success-gradient {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.warning-gradient {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.error-gradient {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
}

.task-card {
  border-radius: 20px;
  overflow: hidden;
  transition: all 0.3s ease;
  position: relative;
}

.task-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1) !important;
}

.opacity-80 {
  opacity: 0.8;
}

/* 響應式設計 */
@media (max-width: 600px) {
  .text-h1-md {
    font-size: 2.5rem !important;
  }
  
  .stat-icon-wrapper {
    width: 60px;
    height: 60px;
  }
  
  .stat-card .v-card-text {
    padding: 16px !important;
  }
}
</style> 