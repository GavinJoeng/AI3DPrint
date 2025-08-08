<template>
  <v-card class="sla-monitor" elevation="2">
    <v-card-title class="d-flex align-center">
      <v-icon class="mr-3" color="primary">mdi-clock-check</v-icon>
      任务SLA管理与追踪
    </v-card-title>
    
    <v-card-text>
      <!-- SLA统计概览 -->
      <div class="sla-overview mb-6">
        <h4 class="text-h6 mb-4">SLA统计概览</h4>
        
        <v-row>
          <v-col cols="12" sm="6" md="3">
            <v-card variant="outlined" class="stat-card">
              <v-card-text class="text-center">
                <div class="stat-icon success-bg">
                  <v-icon size="32" color="white">mdi-check-circle</v-icon>
                </div>
                <div class="text-h4 font-weight-bold text-success mt-2">{{ slaStats.total_tasks || 0 }}</div>
                <div class="text-body-2 text-grey-600">总任务数</div>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" sm="6" md="3">
            <v-card variant="outlined" class="stat-card">
              <v-card-text class="text-center">
                <div class="stat-icon primary-bg">
                  <v-icon size="32" color="white">mdi-clock</v-icon>
                </div>
                <div class="text-h4 font-weight-bold text-primary mt-2">{{ slaStats.on_time_tasks || 0 }}</div>
                <div class="text-body-2 text-grey-600">按时完成</div>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" sm="6" md="3">
            <v-card variant="outlined" class="stat-card">
              <v-card-text class="text-center">
                <div class="stat-icon warning-bg">
                  <v-icon size="32" color="white">mdi-alert</v-icon>
                </div>
                <div class="text-h4 font-weight-bold text-warning mt-2">{{ slaStats.late_tasks || 0 }}</div>
                <div class="text-body-2 text-grey-600">超时任务</div>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" sm="6" md="3">
            <v-card variant="outlined" class="stat-card">
              <v-card-text class="text-center">
                <div class="stat-icon info-bg">
                  <v-icon size="32" color="white">mdi-percent</v-icon>
                </div>
                <div class="text-h4 font-weight-bold text-info mt-2">{{ slaStats.compliance_rate || 0 }}%</div>
                <div class="text-body-2 text-grey-600">合规率</div>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
      </div>
      
      <!-- 任务注册 -->
      <div class="task-registration mb-6">
        <v-divider class="mb-6"></v-divider>
        
        <h4 class="text-h6 mb-4">注册SLA任务</h4>
        
        <v-row>
          <v-col cols="12" md="6">
            <v-text-field
              v-model="newTask.taskId"
              label="任务ID"
              variant="outlined"
              prepend-icon="mdi-identifier"
              :rules="[v => !!v || '请输入任务ID']"
            ></v-text-field>
          </v-col>
          
          <v-col cols="12" md="6">
            <v-select
              v-model="newTask.taskType"
              :items="taskTypes"
              label="任务类型"
              variant="outlined"
              prepend-icon="mdi-format-list-bulleted"
            ></v-select>
          </v-col>
        </v-row>
        
        <div class="text-center mt-4">
          <v-btn
            color="primary"
            @click="registerTask"
            :loading="registering"
            :disabled="!newTask.taskId"
          >
            <v-icon left>mdi-plus</v-icon>
            注册任务
          </v-btn>
        </div>
      </div>
      
      <!-- 任务管理 -->
      <div class="task-management mb-6">
        <v-divider class="mb-6"></v-divider>
        
        <h4 class="text-h6 mb-4">任务管理</h4>
        
        <!-- 任务列表 -->
        <v-data-table
          :headers="taskHeaders"
          :items="taskList"
          :loading="loading"
          class="elevation-1"
        >
          <template v-slot:item.status="{ item }">
            <v-chip
              :color="getStatusColor(item.status)"
              size="small"
            >
              {{ getStatusText(item.status) }}
            </v-chip>
          </template>
          
          <template v-slot:item.progress="{ item }">
            <v-progress-linear
              :model-value="item.progress"
              color="primary"
              height="8"
              rounded
            ></v-progress-linear>
            <span class="text-caption">{{ item.progress }}%</span>
          </template>
          
          <template v-slot:item.actions="{ item }">
            <v-btn
              v-if="item.status === 'registered'"
              color="primary"
              size="small"
              variant="outlined"
              @click="startTask(item.task_id)"
              :loading="item.starting"
            >
              <v-icon left>mdi-play</v-icon>
              开始
            </v-btn>
            
            <v-btn
              v-if="item.status === 'running'"
              color="success"
              size="small"
              variant="outlined"
              @click="completeTask(item.task_id, true)"
              :loading="item.completing"
            >
              <v-icon left>mdi-check</v-icon>
              完成
            </v-btn>
            
            <v-btn
              v-if="item.status === 'running'"
              color="error"
              size="small"
              variant="outlined"
              @click="completeTask(item.task_id, false)"
              :loading="item.completing"
            >
              <v-icon left>mdi-close</v-icon>
              失败
            </v-btn>
          </template>
        </v-data-table>
      </div>
      
      <!-- 性能监控 -->
      <div class="performance-monitoring">
        <v-divider class="mb-6"></v-divider>
        
        <h4 class="text-h6 mb-4">性能监控</h4>
        
        <v-row>
          <v-col cols="12" md="6">
            <v-card variant="outlined">
              <v-card-title class="text-h6">平均处理时间</v-card-title>
              <v-card-text>
                <div class="d-flex align-center">
                  <v-icon size="48" color="primary" class="mr-4">mdi-timer</v-icon>
                  <div>
                    <div class="text-h4 font-weight-bold text-primary">
                      {{ slaStats.avg_processing_time || 0 }}
                    </div>
                    <div class="text-body-2 text-grey-600">分钟</div>
                  </div>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
          
          <v-col cols="12" md="6">
            <v-card variant="outlined">
              <v-card-title class="text-h6">超时率</v-card-title>
              <v-card-text>
                <div class="d-flex align-center">
                  <v-icon size="48" color="warning" class="mr-4">mdi-alert</v-icon>
                  <div>
                    <div class="text-h4 font-weight-bold text-warning">
                      {{ slaStats.timeout_rate || 0 }}%
                    </div>
                    <div class="text-body-2 text-grey-600">超时任务比例</div>
                  </div>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
        
        <!-- 实时监控图表 -->
        <v-card variant="outlined" class="mt-4">
          <v-card-title class="text-h6">实时任务状态</v-card-title>
          <v-card-text>
            <div class="chart-container">
              <div class="chart-placeholder">
                <v-icon size="64" color="grey-lighten-1">mdi-chart-line</v-icon>
                <p class="text-grey-600 mt-2">实时监控图表</p>
                <p class="text-caption text-grey-500">图表功能开发中...</p>
              </div>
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
import { ref, onMounted, onUnmounted } from 'vue'
import { innovationAPI } from '@/services/api'
import { toast } from 'vue3-toastify'

const loading = ref(false)
const registering = ref(false)
const error = ref('')

// SLA统计数据
const slaStats = ref<any>({})

// 任务列表
const taskList = ref<any[]>([])

// 新任务注册
const newTask = ref({
  taskId: '',
  taskType: 'ai_processing'
})

// 任务类型选项
const taskTypes = [
  { title: 'AI处理', value: 'ai_processing' },
  { title: '文件转换', value: 'file_conversion' },
  { title: '3D打印', value: '3d_printing' },
  { title: '质量检查', value: 'quality_check' }
]

// 表格头部
const taskHeaders = [
  { title: '任务ID', key: 'task_id', sortable: true },
  { title: '任务类型', key: 'task_type', sortable: true },
  { title: '状态', key: 'status', sortable: true },
  { title: '进度', key: 'progress', sortable: true },
  { title: '开始时间', key: 'started_at', sortable: true },
  { title: '预计完成', key: 'expected_completion', sortable: true },
  { title: '操作', key: 'actions', sortable: false }
]

// 定时器
let statsInterval: number | null = null

// 获取SLA统计
const fetchSLAStats = async () => {
  try {
    const response = await innovationAPI.getSLAStats()
    slaStats.value = response.data.sla_stats
  } catch (err: any) {
    console.error('获取SLA统计失败:', err)
  }
}

// 注册任务
const registerTask = async () => {
  if (!newTask.value.taskId) {
    toast.error('请输入任务ID')
    return
  }

  registering.value = true
  error.value = ''
  
  try {
    const response = await innovationAPI.registerTask(newTask.value.taskId, newTask.value.taskType)
    toast.success('任务注册成功！')
    
    // 重置表单
    newTask.value.taskId = ''
    newTask.value.taskType = 'ai_processing'
    
    // 刷新数据
    await fetchSLAStats()
  } catch (err: any) {
    error.value = err.response?.data?.error || '任务注册失败，请稍后重试'
    toast.error('任务注册失败')
  } finally {
    registering.value = false
  }
}

// 开始任务
const startTask = async (taskId: string) => {
  const task = taskList.value.find(t => t.task_id === taskId)
  if (task) {
    task.starting = true
  }
  
  try {
    await innovationAPI.startTask(taskId)
    toast.success('任务已开始！')
    await fetchSLAStats()
  } catch (err: any) {
    toast.error('启动任务失败')
  } finally {
    if (task) {
      task.starting = false
    }
  }
}

// 完成任务
const completeTask = async (taskId: string, success: boolean) => {
  const task = taskList.value.find(t => t.task_id === taskId)
  if (task) {
    task.completing = true
  }
  
  try {
    await innovationAPI.completeTask(taskId, success)
    toast.success(success ? '任务完成！' : '任务标记为失败')
    await fetchSLAStats()
  } catch (err: any) {
    toast.error('操作失败')
  } finally {
    if (task) {
      task.completing = false
    }
  }
}

// 获取状态颜色
const getStatusColor = (status: string): string => {
  const colors: { [key: string]: string } = {
    'registered': 'grey',
    'running': 'primary',
    'completed': 'success',
    'failed': 'error',
    'timeout': 'warning'
  }
  return colors[status] || 'grey'
}

// 获取状态文本
const getStatusText = (status: string): string => {
  const texts: { [key: string]: string } = {
    'registered': '已注册',
    'running': '运行中',
    'completed': '已完成',
    'failed': '失败',
    'timeout': '超时'
  }
  return texts[status] || status
}

// 启动定时刷新
const startStatsPolling = () => {
  statsInterval = setInterval(async () => {
    await fetchSLAStats()
  }, 30000) // 每30秒刷新一次
}

// 停止定时刷新
const stopStatsPolling = () => {
  if (statsInterval) {
    clearInterval(statsInterval)
    statsInterval = null
  }
}

// 组件挂载
onMounted(async () => {
  await fetchSLAStats()
  startStatsPolling()
})

// 组件卸载
onUnmounted(() => {
  stopStatsPolling()
})
</script>

<style scoped>
.sla-monitor {
  border-radius: 12px;
}

.sla-overview {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.stat-card {
  border-radius: 12px;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-icon {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
}

.success-bg {
  background: linear-gradient(135deg, #4caf50, #66bb6a);
}

.primary-bg {
  background: linear-gradient(135deg, #2196f3, #42a5f5);
}

.warning-bg {
  background: linear-gradient(135deg, #ff9800, #ffb74d);
}

.info-bg {
  background: linear-gradient(135deg, #00bcd4, #26c6da);
}

.task-registration {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.task-management {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.performance-monitoring {
  background-color: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.chart-container {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.chart-placeholder {
  text-align: center;
}
</style>
