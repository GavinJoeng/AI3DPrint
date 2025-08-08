<template>
  <div class="innovation-view">
    <!-- 页面标题区域 -->
    <div class="hero-section">
      <div class="hero-background">
        <div class="floating-shape shape-1"></div>
        <div class="floating-shape shape-2"></div>
        <div class="floating-shape shape-3"></div>
        <div class="floating-shape shape-4"></div>
      </div>
      
      <v-container class="py-16">
        <v-row class="text-center">
          <v-col cols="12">
            <div class="hero-content">
              <div class="hero-icon mb-6">
                <v-icon size="80" color="white">mdi-lightbulb-on</v-icon>
              </div>
              <h1 class="text-h2 font-weight-bold text-white mb-4">
                创新功能中心
              </h1>
              <p class="text-h6 text-white text-opacity-90 max-width-600 mx-auto">
                体验我们最先进的AI技术，包括图片分析、可打印性检查、尺寸校准和SLA管理等创新功能
              </p>
            </div>
          </v-col>
        </v-row>
      </v-container>
    </div>

    <v-container class="py-8">

      <!-- 功能导航 -->
      <v-row class="mb-8">
        <v-col cols="12">
          <v-card class="feature-nav" elevation="8" rounded="xl">
            <v-card-text class="pa-8">
              <v-row>
                <v-col cols="12" sm="6" md="3" v-for="feature in features" :key="feature.id">
                  <div
                    class="feature-nav-item"
                    :class="{ active: activeFeature === feature.id }"
                    @click="activeFeature = feature.id"
                  >
                    <div class="feature-icon-wrapper">
                      <v-icon size="40" :color="activeFeature === feature.id ? 'white' : feature.color">
                        {{ feature.icon }}
                      </v-icon>
                    </div>
                    <h4 class="text-h6 mt-4 font-weight-bold">{{ feature.title }}</h4>
                    <p class="text-body-2 text-grey-600 mt-2">{{ feature.description }}</p>
                  </div>
                </v-col>
              </v-row>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- 功能内容区域 -->
      <v-row>
        <v-col cols="12">
          <v-card class="feature-content-card" elevation="4" rounded="xl">
            <!-- 图片分析 -->
            <div v-if="activeFeature === 'image-analyzer'" class="feature-content">
              <div class="feature-header">
                <div class="feature-header-icon">
                  <v-icon size="48" color="blue">mdi-image-search</v-icon>
                </div>
                <div class="feature-header-text">
                  <h2 class="text-h4 font-weight-bold">图片分析</h2>
                  <p class="text-body-1 text-grey-600">智能分析图片质量与适用性，为3D打印提供最佳输入</p>
                </div>
              </div>
              <ImageAnalyzer />
            </div>

            <!-- 可打印性检查 -->
            <div v-if="activeFeature === 'printability-checker'" class="feature-content">
              <div class="feature-header">
                <div class="feature-header-icon">
                  <v-icon size="48" color="green">mdi-check-circle</v-icon>
                </div>
                <div class="feature-header-text">
                  <h2 class="text-h4 font-weight-bold">可打印性检查</h2>
                  <p class="text-body-1 text-grey-600">检查3D模型的可打印性并自动修复问题</p>
                </div>
              </div>
              <PrintabilityChecker />
            </div>

            <!-- 尺寸校准 -->
            <div v-if="activeFeature === 'scale-calibrator'" class="feature-content">
              <div class="feature-header">
                <div class="feature-header-icon">
                  <v-icon size="48" color="purple">mdi-ruler</v-icon>
                </div>
                <div class="feature-header-text">
                  <h2 class="text-h4 font-weight-bold">尺寸校准</h2>
                  <p class="text-body-1 text-grey-600">多种方法精确校准模型尺寸，确保打印精度</p>
                </div>
              </div>
              <ScaleCalibrator />
            </div>

            <!-- SLA监控 -->
            <div v-if="activeFeature === 'sla-monitor'" class="feature-content">
              <div class="feature-header">
                <div class="feature-header-icon">
                  <v-icon size="48" color="orange">mdi-chart-line</v-icon>
                </div>
                <div class="feature-header-text">
                  <h2 class="text-h4 font-weight-bold">SLA监控</h2>
                  <p class="text-body-1 text-grey-600">实时监控任务性能与SLA合规性，确保服务质量</p>
                </div>
              </div>
              <SLAMonitor />
            </div>
          </v-card>
        </v-col>
      </v-row>

      <!-- 技术特色 -->
      <v-row class="mt-12">
        <v-col cols="12">
          <h2 class="text-h3 font-weight-bold text-center mb-8">
            <span class="bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent">
              技术特色
            </span>
          </h2>
        </v-col>
        
        <v-col cols="12" md="4" v-for="highlight in highlights" :key="highlight.id">
          <v-card class="highlight-card h-100" elevation="4" rounded="xl">
            <v-card-text class="pa-8 text-center">
              <div class="highlight-icon-wrapper mb-6">
                <v-icon size="56" :color="highlight.color">{{ highlight.icon }}</v-icon>
              </div>
              <h3 class="text-h5 font-weight-bold mb-4">{{ highlight.title }}</h3>
              <p class="text-body-1 text-grey-600">{{ highlight.description }}</p>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- 使用指南 -->
      <v-row class="mt-12">
        <v-col cols="12">
          <v-card class="usage-guide" elevation="4" rounded="xl">
            <v-card-title class="text-h4 font-weight-bold pa-8">
              <v-icon left color="info" size="32">mdi-help-circle</v-icon>
              使用指南
            </v-card-title>
            <v-card-text class="pa-8">
              <v-row>
                <v-col cols="12" md="6" v-for="(step, index) in usageSteps" :key="index">
                  <div class="usage-step">
                    <div class="step-number">{{ index + 1 }}</div>
                    <div class="step-content">
                      <h4 class="text-h6 font-weight-bold mb-2">{{ step.title }}</h4>
                      <p class="text-body-2 text-grey-600">{{ step.description }}</p>
                    </div>
                  </div>
                </v-col>
              </v-row>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import ImageAnalyzer from '@/components/ImageAnalyzer.vue'
import PrintabilityChecker from '@/components/PrintabilityChecker.vue'
import ScaleCalibrator from '@/components/ScaleCalibrator.vue'
import SLAMonitor from '@/components/SLAMonitor.vue'

const activeFeature = ref('image-analyzer')

// 功能列表
const features = [
  {
    id: 'image-analyzer',
    title: '图片分析',
    description: '智能分析图片质量与适用性',
    icon: 'mdi-image-search',
    color: 'blue'
  },
  {
    id: 'printability-checker',
    title: '可打印性检查',
    description: '检查3D模型的可打印性并自动修复',
    icon: 'mdi-check-circle',
    color: 'green'
  },
  {
    id: 'scale-calibrator',
    title: '尺寸校准',
    description: '多种方法精确校准模型尺寸',
    icon: 'mdi-ruler',
    color: 'purple'
  },
  {
    id: 'sla-monitor',
    title: 'SLA监控',
    description: '实时监控任务性能与SLA合规性',
    icon: 'mdi-chart-line',
    color: 'orange'
  }
]

// 技术特色
const highlights = [
  {
    id: 'ai-powered',
    title: 'AI驱动',
    description: '基于深度学习的智能分析算法，提供准确的评估和建议',
    icon: 'mdi-brain',
    color: 'blue'
  },
  {
    id: 'real-time',
    title: '实时处理',
    description: '支持实时数据分析和处理，快速响应用户需求',
    icon: 'mdi-lightning-bolt',
    color: 'green'
  },
  {
    id: 'automated',
    title: '自动化修复',
    description: '智能检测并自动修复3D模型中的常见问题',
    icon: 'mdi-auto-fix',
    color: 'purple'
  }
]

// 使用步骤
const usageSteps = [
  {
    title: '选择功能',
    description: '根据您的需求选择相应的创新功能模块'
  },
  {
    title: '上传文件',
    description: '上传需要处理的图片或3D模型文件'
  },
  {
    title: '配置参数',
    description: '根据功能要求配置相应的处理参数'
  },
  {
    title: '获取结果',
    description: '系统将自动处理并返回详细的分析结果'
  }
]
</script>

<style scoped>
.innovation-view {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.hero-section {
  position: relative;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  overflow: hidden;
  min-height: 400px;
  display: flex;
  align-items: center;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow: hidden;
}

.floating-shape {
  position: absolute;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 50%;
  animation: float 6s ease-in-out infinite;
}

.shape-1 {
  width: 80px;
  height: 80px;
  top: 20%;
  left: 10%;
  animation-delay: 0s;
}

.shape-2 {
  width: 120px;
  height: 120px;
  top: 60%;
  right: 15%;
  animation-delay: 2s;
}

.shape-3 {
  width: 60px;
  height: 60px;
  bottom: 20%;
  left: 20%;
  animation-delay: 4s;
}

.shape-4 {
  width: 100px;
  height: 100px;
  top: 30%;
  right: 30%;
  animation-delay: 1s;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  50% {
    transform: translateY(-20px) rotate(180deg);
  }
}

.hero-content {
  position: relative;
  z-index: 10;
}

.hero-icon {
  display: inline-block;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  padding: 20px;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.max-width-600 {
  max-width: 600px;
}

.feature-nav {
  background: white;
  border-radius: 16px;
}

.feature-nav-item {
  text-align: center;
  padding: 24px 16px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.feature-nav-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
}

.feature-nav-item.active {
  background: linear-gradient(135deg, var(--v-primary-base) 0%, var(--v-secondary-base) 100%);
  color: white;
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
}

.feature-icon-wrapper {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, rgba(255, 255, 255, 0.1) 100%);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  transition: all 0.3s ease;
}

.feature-nav-item.active .feature-icon-wrapper {
  background: rgba(255, 255, 255, 0.2);
  transform: scale(1.1);
}

.feature-content-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
}

.feature-content {
  padding: 32px;
}

.feature-header {
  display: flex;
  align-items: center;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 2px solid #f0f0f0;
}

.feature-header-icon {
  width: 80px;
  height: 80px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 24px;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.05) 0%, rgba(0, 0, 0, 0.02) 100%);
}

.feature-header-text h2 {
  margin-bottom: 8px;
}

.highlight-card {
  background: white;
  border-radius: 16px;
  transition: all 0.3s ease;
}

.highlight-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.highlight-icon-wrapper {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.05) 0%, rgba(0, 0, 0, 0.02) 100%);
}

.usage-guide {
  background: white;
  border-radius: 16px;
}

.usage-step {
  display: flex;
  align-items: flex-start;
  margin-bottom: 32px;
}

.step-number {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--v-primary-base) 0%, var(--v-secondary-base) 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 18px;
  margin-right: 16px;
  flex-shrink: 0;
}

.step-content {
  flex: 1;
}

.step-content h4 {
  margin-bottom: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .hero-section {
    min-height: 300px;
  }
  
  .feature-header {
    flex-direction: column;
    text-align: center;
  }
  
  .feature-header-icon {
    margin-right: 0;
    margin-bottom: 16px;
  }
  
  .usage-step {
    flex-direction: column;
    text-align: center;
  }
  
  .step-number {
    margin-right: 0;
    margin-bottom: 16px;
    align-self: center;
  }
}

.highlight-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(var(--v-primary-base), 0.1), rgba(var(--v-primary-base), 0.05));
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
}

.usage-guide {
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
}

.usage-step {
  display: flex;
  align-items: flex-start;
  margin-bottom: 24px;
}

.step-number {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--v-primary-base), var(--v-secondary-base));
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  margin-right: 16px;
  flex-shrink: 0;
}

.step-content {
  flex: 1;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .feature-nav-item {
    padding: 16px;
  }
  
  .highlight-card {
    margin-bottom: 16px;
  }
  
  .usage-step {
    margin-bottom: 16px;
  }
}
</style>
