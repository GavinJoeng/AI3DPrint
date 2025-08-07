import { useRouter } from 'vue-router'

// 路由导航工具函数
export const useAppRouter = () => {
  const router = useRouter()

  const navigateTo = (path: string) => {
    router.push(path)
  }

  const navigateToHome = () => navigateTo('/')
  const navigateToUpload = () => navigateTo('/upload')
  const navigateToAbout = () => navigateTo('/about')
  const navigateToDemo = () => navigateTo('/demo')
  const navigateToLogin = () => navigateTo('/login')
  const navigateToRegister = () => navigateTo('/register')
  const navigateToProfile = () => navigateTo('/profile')
  const navigateToTasks = () => navigateTo('/tasks')
  const navigateToOrders = () => navigateTo('/orders')
  const navigateToAdmin = () => navigateTo('/admin')
  const navigateToTask = (taskId: number | string) => navigateTo(`/task/${taskId}`)

  return {
    router,
    navigateTo,
    navigateToHome,
    navigateToUpload,
    navigateToAbout,
    navigateToDemo,
    navigateToLogin,
    navigateToRegister,
    navigateToProfile,
    navigateToTasks,
    navigateToOrders,
    navigateToAdmin,
    navigateToTask
  }
} 