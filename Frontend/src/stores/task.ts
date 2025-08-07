import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { taskAPI } from '@/services/api'
import { toast } from 'vue3-toastify'

export interface Task {
  id: number
  user_id: number
  status: string
  photo_url: string
  result_url?: string
  created_at: string
  updated_at: string
  error_message?: string
  // 添加后端返回的其他字段
  task_uuid?: string
  photo_path?: string
  obj_path?: string
  obj_url?: string  // 添加OBJ文件URL
  stl_path?: string
  stl_url?: string  // 添加STL文件URL
  gcode_path?: string
  ai_progress?: number
  conversion_progress?: number
  print_progress?: number
  printer_id?: string
  printer_name?: string
  print_job_id?: string
  print_settings?: string
  estimated_time?: number
  material_used?: string
  retry_count?: number
  max_retries?: number
  priority?: number
  error_code?: string
  ai_started_at?: string
  ai_completed_at?: string
  conversion_started_at?: string
  conversion_completed_at?: string
  print_started_at?: string
  print_completed_at?: string
}

export const useTaskStore = defineStore('task', () => {
  const tasks = ref<Task[]>([])
  const currentTask = ref<Task | null>(null)
  const loading = ref(false)
  const uploading = ref(false)

  const completedTasks = computed(() => tasks.value.filter(task => task.status === 'completed'))
  const pendingTasks = computed(() => tasks.value.filter(task => task.status === 'pending'))
  const processingTasks = computed(() => tasks.value.filter(task => task.status === 'processing'))
  const failedTasks = computed(() => tasks.value.filter(task => task.status === 'failed'))

  // 上传文件
  const uploadFile = async (file: File) => {
    try {
      uploading.value = true
      const response = await taskAPI.upload(file)
      const { task_id, photo_url } = response.data
      
      // 创建新任务对象
      const newTask: Task = {
        id: task_id,
        user_id: 0, // 将从后端获取
        status: 'pending',
        photo_url,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }
      
      tasks.value.unshift(newTask)
      currentTask.value = newTask
      
      toast.success('文件上传成功！')
      return task_id
    } catch (error: any) {
      toast.error(error.response?.data?.error || '文件上传失败')
      throw error
    } finally {
      uploading.value = false
    }
  }

  // 获取任务状态
  const getTaskStatus = async (taskId: number) => {
    try {
      const response = await taskAPI.getStatus(taskId)
      const statusData = response.data
      
      // 更新任务状态
      const taskIndex = tasks.value.findIndex(task => task.id === taskId)
      if (taskIndex !== -1) {
        tasks.value[taskIndex] = { ...tasks.value[taskIndex], ...statusData }
      }
      
      if (currentTask.value?.id === taskId) {
        currentTask.value = { ...currentTask.value, ...statusData }
      }
      
      return statusData
    } catch (error: any) {
      console.error('获取任务状态失败:', error)
      throw error
    }
  }

  // 获取任务结果
  const getTaskResult = async (taskId: number) => {
    try {
      const response = await taskAPI.getResult(taskId)
      const resultData = response.data
      
      // 更新任务结果
      const taskIndex = tasks.value.findIndex(task => task.id === taskId)
      if (taskIndex !== -1) {
        tasks.value[taskIndex] = { ...tasks.value[taskIndex], ...resultData }
      }
      
      if (currentTask.value?.id === taskId) {
        currentTask.value = { ...currentTask.value, ...resultData }
      }
      
      return resultData
    } catch (error: any) {
      console.error('获取任务结果失败:', error)
      throw error
    }
  }

  // 获取任务列表
  const fetchTasks = async (params?: { status?: string; limit?: number }) => {
    try {
      loading.value = true
      const response = await taskAPI.listTasks(params)
      tasks.value = response.data.tasks
    } catch (error: any) {
      toast.error('获取任务列表失败')
      console.error('获取任务列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  // 处理任务
  const processTask = async (taskId: number) => {
    try {
      const response = await taskAPI.processTask(taskId)
      const taskData = response.data.task
      
      // 更新任务状态
      const taskIndex = tasks.value.findIndex(task => task.id === taskId)
      if (taskIndex !== -1) {
        tasks.value[taskIndex] = taskData
      }
      
      if (currentTask.value?.id === taskId) {
        currentTask.value = taskData
      }
      
      toast.success('任务开始处理！')
      return taskData
    } catch (error: any) {
      toast.error(error.response?.data?.error || '任务处理失败')
      throw error
    }
  }

  // 重试任务
  const retryTask = async (taskId: number) => {
    try {
      const response = await taskAPI.retryTask(taskId)
      const taskData = response.data.task
      
      // 更新任务状态
      const taskIndex = tasks.value.findIndex(task => task.id === taskId)
      if (taskIndex !== -1) {
        tasks.value[taskIndex] = taskData
      }
      
      if (currentTask.value?.id === taskId) {
        currentTask.value = taskData
      }
      
      toast.success('任务重试成功！')
      return taskData
    } catch (error: any) {
      toast.error(error.response?.data?.error || '任务重试失败')
      throw error
    }
  }

  // 取消任务
  const cancelTask = async (taskId: number) => {
    try {
      const response = await taskAPI.cancelTask(taskId)
      const taskData = response.data.task
      
      // 更新任务状态
      const taskIndex = tasks.value.findIndex(task => task.id === taskId)
      if (taskIndex !== -1) {
        tasks.value[taskIndex] = taskData
      }
      
      if (currentTask.value?.id === taskId) {
        currentTask.value = taskData
      }
      
      toast.success('任务已取消！')
      return taskData
    } catch (error: any) {
      toast.error(error.response?.data?.error || '任务取消失败')
      throw error
    }
  }

  // 获取单个任务详情
  const fetchTask = async (taskId: number) => {
    try {
      loading.value = true
      const response = await taskAPI.getTask(taskId)
      const taskData = response.data
      
      currentTask.value = taskData
      
      // 如果任务不在列表中，添加到列表
      const taskIndex = tasks.value.findIndex(task => task.id === taskId)
      if (taskIndex === -1) {
        tasks.value.unshift(taskData)
      } else {
        tasks.value[taskIndex] = taskData
      }
      
      return taskData
    } catch (error: any) {
      toast.error('获取任务详情失败')
      console.error('获取任务详情失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 设置当前任务
  const setCurrentTask = (task: Task | null) => {
    currentTask.value = task
  }

  // 清除任务列表
  const clearTasks = () => {
    tasks.value = []
    currentTask.value = null
  }

  // 下载结果
  const downloadResult = () => {
    if (!currentTask.value?.result_url) return
    
    const link = document.createElement('a')
    link.href = currentTask.value.result_url
    link.download = `3d-model-${currentTask.value.id}.stl`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  // 下载OBJ文件
  const downloadObj = async (taskId: number) => {
    try {
      const response = await taskAPI.downloadObj(taskId)
      
      // 创建下载链接
      const blob = new Blob([response.data], { type: 'application/octet-stream' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `model-${taskId}.obj`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      
      toast.success('OBJ文件下载成功！')
    } catch (error: any) {
      toast.error(error.response?.data?.error || 'OBJ文件下载失败')
      throw error
    }
  }

  // 下载STL文件
  const downloadStl = async (taskId: number) => {
    try {
      const response = await taskAPI.downloadStl(taskId)
      
      // 创建下载链接
      const blob = new Blob([response.data], { type: 'application/octet-stream' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `model-${taskId}.stl`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      
      toast.success('STL文件下载成功！')
    } catch (error: any) {
      toast.error(error.response?.data?.error || 'STL文件下载失败')
      throw error
    }
  }

  return {
    tasks,
    currentTask,
    loading,
    uploading,
    completedTasks,
    pendingTasks,
    processingTasks,
    failedTasks,
    uploadFile,
    getTaskStatus,
    getTaskResult,
    fetchTasks,
    processTask,
    retryTask,
    cancelTask,
    fetchTask,
    setCurrentTask,
    clearTasks,
    downloadResult,
    downloadObj,
    downloadStl,
  }
}) 