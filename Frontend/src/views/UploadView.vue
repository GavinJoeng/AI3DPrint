<template>
  <div class="min-h-screen">
    <!-- 英雄區域 -->
    <section class="relative overflow-hidden text-white bg-gradient-to-br from-[#667eea] to-[#764ba2]">
      <v-container class="py-16">
        <v-row align="center" justify="center">
          <v-col cols="12" md="8" class="text-center">
            <v-chip
              color="primary"
              variant="tonal"
              class="mb-6"
              size="large"
            >
              <IconSparkles class="inline-block w-6 h-6 mr-2" />
              開始您的創意之旅
            </v-chip>

            <h1 class="text-h2 text-h1-md font-weight-bold mb-6 bg-gradient-to-r from-white to-[#e3f2fd] bg-clip-text text-transparent">
              將您的創意轉化為現實
            </h1>

            <p class="text-h5 text-medium-emphasis mb-8">
              上傳您的圖片，我們的AI技術將自動生成精美的3D模型，讓您的創意完美呈現
            </p>

            <div class="flex justify-center gap-12 flex-wrap mb-8">
              <div class="text-center">
                <div class="text-4xl font-bold text-white drop-shadow">10,000+</div>
                <div class="text-white/80">成功案例</div>
              </div>
              <div class="text-center">
                <div class="text-4xl font-bold text-white drop-shadow">99.8%</div>
                <div class="text-white/80">客戶滿意度</div>
              </div>
              <div class="text-center">
                <div class="text-4xl font-bold text-white drop-shadow">24h</div>
                <div class="text-white/80">快速交付</div>
              </div>
            </div>
          </v-col>
        </v-row>
      </v-container>
    </section>

    <!-- 上傳區域 -->
    <section class="bg-[#f8fafc]">
      <v-container class="py-12">
        <v-row justify="center">
          <v-col cols="12" lg="8">
            <v-card class="border border-black/5 rounded-3xl bg-white" elevation="0">
              <v-card-text class="pa-8">
                <!-- 上傳步驟指示器 -->
                <div class="flex justify-center mb-8">
                  <div class="flex items-center gap-4">
                    <div class="flex flex-col items-center gap-2 active">
                      <div class="w-14 h-14 rounded-full bg-indigo-100 flex items-center justify-center transition-all bg-[var(--v-primary-base)]">
                        <IconUpload class="w-8 h-8" />
                      </div>
                      <span class="text-sm font-medium text-gray-500 text-[var(--v-primary-base)] font-semibold">上傳圖片</span>
                    </div>
                    <div class="w-16 h-0.5 bg-gray-200 rounded"></div>
                    <div class="flex flex-col items-center gap-2">
                      <div class="w-14 h-14 rounded-full bg-indigo-100 flex items-center justify-center transition-all">
                        <IconBrain class="w-8 h-8" />
                      </div>
                      <span class="text-sm font-medium text-gray-500">AI處理</span>
                    </div>
                    <div class="w-16 h-0.5 bg-gray-200 rounded"></div>
                    <div class="flex flex-col items-center gap-2">
                      <div class="w-14 h-14 rounded-full bg-indigo-100 flex items-center justify-center transition-all">
                        <IconPrinter3d class="w-8 h-8" />
                      </div>
                      <span class="text-sm font-medium text-gray-500">3D打印</span>
                    </div>
                  </div>
                </div>

                <!-- 上傳圖片說明 -->
                <div class="flex justify-center mb-6">
                  <span class="text-body-1 text-medium-emphasis">請上傳您的圖片</span>
                </div>

                <!-- 拖拽上傳區域 -->
                <div
                  class="border-2 border-dashed border-gray-300 rounded-2xl p-12 text-center cursor-pointer transition-all bg-gray-50 min-h-[300px] flex items-center justify-center hover:border-[var(--v-primary-base)] hover:bg-blue-50"
                  :class="{
                    'border-[var(--v-primary-base)] bg-blue-50 scale-[1.02]': isDragOver,
                    'border border-solid border-[var(--v-primary-base)] bg-white': selectedFile
                  }"
                  @drop="handleDrop"
                  @dragover.prevent="isDragOver = true"
                  @dragleave.prevent="isDragOver = false"
                  @click="triggerFileInput"
                >
                  <input
                    ref="fileInput"
                    type="file"
                    accept="image/*"
                    @change="handleFileSelect"
                    style="display: none"
                  />

                  <div v-if="!selectedFile" class="w-full text-center">
                    <div class="animate-bounce mb-4">
                      <IconCloudUpload class="w-20 h-20 mx-auto" />
                    </div>
                    <h3 class="text-h4 font-weight-bold mb-3">拖拽圖片到這裡</h3>
                    <p class="text-body-1 text-medium-emphasis mb-6">
                      或者點擊選擇文件
                    </p>
                    <v-btn
                      color="primary"
                      size="x-large"
                      variant="elevated"
                      rounded="xl"
                      prepend-icon="mdi-folder-open"
                    >
                      選擇圖片文件
                    </v-btn>
                    <div class="upload-info mt-6">
                      <p class="text-caption text-medium-emphasis">
                        支持 JPG、PNG、GIF 格式 • 最大 10MB
                      </p>
                    </div>
                  </div>

                  <!-- 文件預覽 -->
                  <div v-else class="w-full">
                    <div class="relative inline-block">
                      <img
                        :src="previewUrl"
                        alt="預覽圖片"
                        class="max-w-full max-h-[300px] object-contain rounded-lg"
                      />
                      <div class="absolute top-2 right-2">
                        <v-btn
                          icon
                          color="white"
                          size="large"
                          @click.stop="removeFile"
                          class="bg-black/50 backdrop-blur p-2 rounded-full"
                        >
                          <IconClose class="w-5 h-5" />
                        </v-btn>
                      </div>
                    </div>
                    <div class="text-center mt-4">
                      <h4 class="text-h6 font-weight-bold mb-2">{{ selectedFile.name }}</h4>
                      <div class="flex justify-center gap-4">
                        <span class="text-body-2 text-medium-emphasis">
                          {{ formatFileSize(selectedFile.size) }}
                        </span>
                        <span class="text-body-2 text-medium-emphasis">
                          {{ selectedFile.type }}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- 上傳按鈕 -->
                <div v-if="selectedFile" class="text-center mt-8">
                  <v-btn
                    color="success"
                    size="x-large"
                    variant="elevated"
                    rounded="xl"
                    :loading="uploading"
                    prepend-icon="mdi-rocket-launch"
                    @click="uploadFile"
                    class="min-w-[200px] h-14 text-lg font-semibold"
                  >
                    {{ uploading ? '正在處理...' : '開始創作' }}
                  </v-btn>

                  <p class="text-caption text-medium-emphasis mt-4">
                    點擊開始創作，AI將自動分析您的圖片並生成3D模型
                  </p>
                </div>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
      </v-container>
    </section>

    <!-- 功能特色 -->
    <section class="bg-white">
      <v-container class="py-12">
        <v-row>
          <v-col cols="12" class="text-center mb-8">
            <h2 class="text-h3 font-weight-bold mb-4">為什麼選擇我們？</h2>
            <p class="text-h6 text-medium-emphasis">
              領先的AI技術，專業的3D打印服務
            </p>
          </v-col>
        </v-row>

        <v-row>
          <v-col cols="12" md="4" class="mb-6">
            <v-card class="border border-black/5 rounded-2xl transition-all h-full hover:-translate-y-1 hover:shadow-lg" elevation="0">
              <v-card-text class="pa-6 text-center">
                <div class="w-20 h-20 rounded-full bg-blue-50 flex items-center justify-center mx-auto mb-4">
                  <IconBrain class="w-10 h-10" />
                </div>
                <h3 class="text-h5 font-weight-bold mb-3">智能AI轉換</h3>
                <p class="text-body-1 text-medium-emphasis">
                  先進的AI算法自動分析圖片，智能生成高質量3D模型
                </p>
              </v-card-text>
            </v-card>
          </v-col>

          <v-col cols="12" md="4" class="mb-6">
            <v-card class="border border-black/5 rounded-2xl transition-all h-full hover:-translate-y-1 hover:shadow-lg" elevation="0">
              <v-card-text class="pa-6 text-center">
                <div class="w-20 h-20 rounded-full bg-blue-50 flex items-center justify-center mx-auto mb-4">
                  <IconPrinter3d class="w-10 h-10" />
                </div>
                <h3 class="text-h5 font-weight-bold mb-3">專業打印</h3>
                <p class="text-body-1 text-medium-emphasis">
                  使用最新3D打印技術，確保每個細節都完美呈現
                </p>
              </v-card-text>
            </v-card>
          </v-col>

          <v-col cols="12" md="4" class="mb-6">
            <v-card class="border border-black/5 rounded-2xl transition-all h-full hover:-translate-y-1 hover:shadow-lg" elevation="0">
              <v-card-text class="pa-6 text-center">
                <div class="w-20 h-20 rounded-full bg-blue-50 flex items-center justify-center mx-auto mb-4">
                  <IconTruckFast class="w-10 h-10" />
                </div>
                <h3 class="text-h5 font-weight-bold mb-3">快速交付</h3>
                <p class="text-body-1 text-medium-emphasis">
                  24小時內完成處理，快速安全配送至您手中
                </p>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
      </v-container>
    </section>

    <!-- 成功案例 -->
    <section class="bg-[#f8fafc]">
      <v-container class="py-12">
        <v-row>
          <v-col cols="12" class="text-center mb-8">
            <h2 class="text-h3 font-weight-bold mb-4">成功案例</h2>
            <p class="text-h6 text-medium-emphasis">
              看看其他創作者的精彩作品
            </p>
          </v-col>
        </v-row>

        <v-row>
          <v-col cols="12" md="4" class="mb-6">
            <v-card class="border border-black/5 rounded-2xl overflow-hidden transition-all hover:-translate-y-1 hover:shadow-lg" elevation="0">
              <v-img
                src="https://picsum.photos/400/300?random=1"
                height="200"
                cover
                class="transition-all group-hover:scale-105"
              ></v-img>
              <v-card-text class="pa-4">
                <h4 class="text-h6 font-weight-bold mb-2">藝術雕塑</h4>
                <p class="text-body-2 text-medium-emphasis">
                  精美的藝術雕塑，完美展現了創作者的想像力
                </p>
              </v-card-text>
            </v-card>
          </v-col>

          <v-col cols="12" md="4" class="mb-6">
            <v-card class="border border-black/5 rounded-2xl overflow-hidden transition-all hover:-translate-y-1 hover:shadow-lg" elevation="0">
              <v-img
                src="https://picsum.photos/400/300?random=2"
                height="200"
                cover
                class="transition-all group-hover:scale-105"
              ></v-img>
              <v-card-text class="pa-4">
                <h4 class="text-h6 font-weight-bold mb-2">建築模型</h4>
                <p class="text-body-2 text-medium-emphasis">
                  精確的建築模型，每個細節都經過精心設計
                </p>
              </v-card-text>
            </v-card>
          </v-col>

          <v-col cols="12" md="4" class="mb-6">
            <v-card class="border border-black/5 rounded-2xl overflow-hidden transition-all hover:-translate-y-1 hover:shadow-lg" elevation="0">
              <v-img
                src="https://picsum.photos/400/300?random=3"
                height="200"
                cover
                class="transition-all group-hover:scale-105"
              ></v-img>
              <v-card-text class="pa-4">
                <h4 class="text-h6 font-weight-bold mb-2">創意玩具</h4>
                <p class="text-body-2 text-medium-emphasis">
                  獨特的創意玩具，為孩子們帶來無限樂趣
                </p>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
      </v-container>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useTaskStore } from '@/stores/task'
import { toast } from 'vue3-toastify'
import IconSparkles from '@/components/icons/IconSparkles.vue'
import IconUpload from '@/components/icons/IconUpload.vue'
import IconBrain from '@/components/icons/IconBrain.vue'
import IconPrinter3d from '@/components/icons/IconPrinter3d.vue'
import IconCloudUpload from '@/components/icons/IconCloudUpload.vue'
import IconClose from '@/components/icons/IconClose.vue'
import IconTruckFast from '@/components/icons/IconTruckFast.vue'

const router = useRouter()
const taskStore = useTaskStore()

const fileInput = ref<HTMLInputElement>()
const selectedFile = ref<File | null>(null)
const previewUrl = ref<string>('')
const isDragOver = ref(false)
const uploading = ref(false)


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
      toast.error('請選擇圖片文件')
    }
  }
}

const processFile = (file: File) => {
  if (file.size > 10 * 1024 * 1024) {
    toast.error('文件大小不能超過10MB')
    return
  }

  selectedFile.value = file
  previewUrl.value = URL.createObjectURL(file)
}

const removeFile = () => {
  selectedFile.value = null
  previewUrl.value = ''
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const uploadFile = async () => {
  if (!selectedFile.value) return

  uploading.value = true
  try {
    const taskId = await taskStore.uploadFile(selectedFile.value)
    toast.success('文件上傳成功！正在處理中...')
    router.push(`/task/${taskId}`)
  } catch (error) {
    toast.error('上傳失敗，請稍後再試')
  } finally {
    uploading.value = false
  }
}
</script>

