import { ref } from 'vue'

// 創建一個簡單的事件總線
class EventBus {
  private events: Map<string, Function[]> = new Map()

  on(event: string, callback: Function) {
    if (!this.events.has(event)) {
      this.events.set(event, [])
    }
    this.events.get(event)!.push(callback)
  }

  off(event: string, callback: Function) {
    if (!this.events.has(event)) return
    const callbacks = this.events.get(event)!
    const index = callbacks.indexOf(callback)
    if (index > -1) {
      callbacks.splice(index, 1)
    }
  }

  emit(event: string, ...args: any[]) {
    if (!this.events.has(event)) return
    this.events.get(event)!.forEach(callback => callback(...args))
  }
}

export const eventBus = new EventBus()

// 全局狀態管理
export const globalState = ref({
  user: null,
  showAuthModal: false,
  authMode: 'login' as 'login' | 'register'
})

// 顯示登錄彈窗，接受模式參數
export const showAuthModal = (mode: 'login' | 'register' = 'login') => {
  globalState.value.authMode = mode
  globalState.value.showAuthModal = true
}

// 隱藏登錄彈窗
export const hideAuthModal = () => {
  globalState.value.showAuthModal = false
}
