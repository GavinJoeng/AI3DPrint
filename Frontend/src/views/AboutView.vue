<template>
  <div>
    <!-- 英雄區域 -->
    <v-container fluid class="pa-0">
      <v-row
        class="relative overflow-hidden"
        style="min-height: 60vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);"
        align="center"
        justify="center"
      >
        <v-col cols="12" class="text-center">
          <v-container>
            <v-row justify="center">
              <v-col cols="12" md="8" lg="6">
                <v-chip
                  color="white"
                  variant="tonal"
                  size="large"
                  class="mb-6"
                >
                  關於我們
                </v-chip>

                <h1 class="text-h2 text-h1-md text-white font-weight-black mb-6">
                  創新科技，<br>
                  <span class="bg-gradient-to-r from-[#ff6b6b] via-[#4ecdc4] via-[#45b7d1] to-[#96ceb4] bg-clip-text text-transparent animate-[gradientShift_3s_ease_infinite]">改變未來</span>
                </h1>

                <p class="text-h5 text-white mb-8 opacity-90">
                  我們是AI驅動的3D打印服務先驅，致力於讓每個人的創意都能變為現實
                </p>

                <div class="flex flex-col sm:flex-row justify-center items-center gap-8">
                  <button
                    @click="handleStartCreating"
                    class="flex items-center justify-center px-12 py-6 bg-white text-primary-600 font-bold rounded-xl shadow-lg hover:bg-gray-50 transition-all duration-300 transform hover:scale-105"
                  >
                    <svg class="w-6 h-6 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path>
                    </svg>
                    <span>開始體驗</span>
                  </button>

                  <button
                    @click="scrollToStats"
                    class="flex items-center justify-center px-12 py-6 border-3 border-white text-white font-bold rounded-xl hover:bg-white/10 transition-all duration-300 transform hover:scale-105"
                  >
                    <svg class="w-6 h-6 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path>
                    </svg>
                    <span>查看數據</span>
                  </button>
                </div>
              </v-col>
            </v-row>
          </v-container>
        </v-col>
      </v-row>
    </v-container>

    <!-- 統計數據區域 -->
    <v-container class="py-20" ref="statsSection">
      <v-row justify="center" class="mb-16">
        <v-col cols="12" md="8" class="text-center">
          <v-chip
            color="primary"
            variant="tonal"
            size="large"
            class="mb-4"
          >
            數據統計
          </v-chip>
          <h2 class="text-h2 text-h3-md font-weight-bold mb-4">
            我們的成就
          </h2>
          <p class="text-h6 text-medium-emphasis">
            用數據說話，展示我們的實力和成長
          </p>
        </v-col>
      </v-row>

      <v-row class="stats-grid">
        <v-col cols="12" sm="6" md="3" class="mb-8">
        <StatsCard
            icon="mdi-printer-3d"
            icon-color="white"
            icon-bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
            value="2,500+"
            label="成功打印作品"
            trend="上升"
            trend-color="success"
            :progress="85"
            progress-color="primary"
            :growth="12"
          />
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-8">
          <StatsCard
            icon="mdi-account-group"
            icon-color="white"
            icon-bg="linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
            value="1,200+"
            label="活躍用戶"
            trend="增長"
            trend-color="success"
            :progress="72"
            progress-color="secondary"
            :growth="18"
          />
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-8">
          <StatsCard
            icon="mdi-star"
            icon-color="white"
            icon-bg="linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
            value="98%"
            label="客戶滿意度"
            trend="優秀"
            trend-color="warning"
            :progress="98"
            progress-color="success"
            :growth="5"
          />
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-8">
          <StatsCard
            icon="mdi-clock-fast"
            icon-color="white"
            icon-bg="linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)"
            value="24H"
            label="平均交付時間"
            trend="快速"
            trend-color="info"
            :progress="95"
            progress-color="accent"
            :growth="-15"
          />
        </v-col>
      </v-row>
    </v-container>

    <!-- 公司介紹區域 -->
    <v-container class="py-20 bg-grey-lighten-5">
      <v-row align="center" class="mb-16">
        <v-col cols="12" lg="6" class="mb-8 mb-lg-0">
          <v-chip
            color="secondary"
            variant="tonal"
            size="large"
            class="mb-4"
          >
            公司介紹
          </v-chip>

          <h2 class="text-h2 text-h3-md font-weight-bold mb-6">
            AI驅動的3D打印服務
          </h2>

          <p class="text-body-1 text-medium-emphasis mb-6">
            我們是一家專注於AI技術和3D打印的創新公司，致力於為用戶提供簡單、高效、高質量的3D打印服務。
          </p>

          <p class="text-body-1 text-medium-emphasis mb-8">
            通過先進的AI算法，我們能夠從簡單的圖片中自動生成高質量的3D模型，大大降低了3D打印的門檻，
            讓每個人都能輕鬆實現自己的創意想法。
          </p>

          <div class="flex flex-wrap gap-4">
            <button
              @click="handleStartCreating"
              class="flex items-center justify-center px-10 py-4 bg-primary-600 text-white font-bold rounded-lg shadow-lg hover:bg-primary-700 transition-all duration-300 transform hover:scale-105"
            >
              <svg class="w-6 h-6 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path>
              </svg>
              <span>開始體驗</span>
            </button>

            <button
              @click="contactDialog = true"
              class="flex items-center justify-center px-10 py-4 border-2 border-primary-600 text-primary-600 font-bold rounded-lg hover:bg-primary-50 transition-all duration-300 transform hover:scale-105"
            >
              <svg class="w-6 h-6 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path>
              </svg>
              <span>聯繫我們</span>
            </button>
          </div>
        </v-col>

        <v-col cols="12" lg="6">
          <v-card class="relative overflow-hidden rounded-[16px]" elevation="0">
            <v-img
              src="https://images.unsplash.com/photo-1581094794329-c8112a89af12?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80"
              height="400"
              cover
              class="rounded-xl"
            ></v-img>
            <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-black/50 rounded-full w-20 h-20 flex items-center justify-center cursor-pointer transition-all duration-300 ease-in-out hover:bg-black/70 hover:scale-110">
              <v-icon size="48" color="white">mdi-play-circle</v-icon>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </v-container>

    <!-- 核心優勢區域 -->
    <v-container class="py-20">
      <v-row justify="center" class="mb-16">
        <v-col cols="12" md="8" class="text-center">
          <v-chip
            color="accent"
            variant="tonal"
            size="large"
            class="mb-4"
          >
            核心優勢
          </v-chip>
          <h2 class="text-h2 text-h3-md font-weight-bold mb-4">
            為什麼選擇我們
          </h2>
          <p class="text-h6 text-medium-emphasis">
            我們提供最前沿的技術和專業的服務
          </p>
        </v-col>
      </v-row>

      <v-row class="advantages-grid">
        <v-col cols="12" md="4" class="mb-8">
          <v-card class="transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-2 hover:shadow-[0_20px_40px_rgba(0,0,0,0.1)] dark:border-white/10 h-100" elevation="0">
            <v-card-text class="text-center pa-8">
              <div class="bg-gradient-to-tr from-[var(--v-theme-primary)] to-[var(--v-theme-secondary)] rounded-full w-30 h-30 flex items-center justify-center mx-auto text-white sm:w-20 sm:h-20 mb-6">
                <v-icon size="64" color="primary">mdi-brain</v-icon>
              </div>
              <h3 class="text-h5 font-weight-bold mb-4">智能AI轉換</h3>
              <p class="text-body-1 text-medium-emphasis mb-6">
                使用最先進的深度學習算法，自動將2D圖片轉換為高質量3D模型
              </p>
              <v-chip color="success" variant="tonal" size="small" class="justify-center">
                99%準確率
              </v-chip>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="4" class="mb-8">
          <v-card class="transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-2 hover:shadow-[0_20px_40px_rgba(0,0,0,0.1)] dark:border-white/10 h-100" elevation="0">
            <v-card-text class="text-center pa-8">
              <div class="bg-gradient-to-tr from-[var(--v-theme-primary)] to-[var(--v-theme-secondary)] rounded-full w-30 h-30 flex items-center justify-center mx-auto text-white sm:w-20 sm:h-20 mb-6">
                <v-icon size="64" color="secondary">mdi-shield-check</v-icon>
              </div>
              <h3 class="text-h5 font-weight-bold mb-4">安全可靠</h3>
              <p class="text-body-1 text-medium-emphasis mb-6">
                採用銀行級別的數據加密技術，確保用戶數據安全可靠
              </p>
              <v-chip color="info" variant="tonal" size="small" class="justify-center">
                數據加密
              </v-chip>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="4" class="mb-8">
          <v-card class="transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-2 hover:shadow-[0_20px_40px_rgba(0,0,0,0.1)] dark:border-white/10 h-100" elevation="0">
            <v-card-text class="text-center pa-8">
              <div class="bg-gradient-to-tr from-[var(--v-theme-primary)] to-[var(--v-theme-secondary)] rounded-full w-30 h-30 flex items-center justify-center mx-auto text-white sm:w-20 sm:h-20 mb-6">
                <v-icon size="64" color="accent">mdi-headphones</v-icon>
              </div>
              <h3 class="text-h5 font-weight-bold mb-4">專業支持</h3>
              <p class="text-body-1 text-medium-emphasis mb-6">
                24/7專業客服團隊，為您提供全方位的技術支持和服務
              </p>
              <v-chip color="warning" variant="tonal" size="small" class="justify-center">
                24/7支持
              </v-chip>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>

    <!-- 團隊介紹區域 -->
    <v-container class="py-20 bg-grey-lighten-5">
      <v-row justify="center" class="mb-16">
        <v-col cols="12" md="8" class="text-center">
          <v-chip
            color="primary"
            variant="tonal"
            size="large"
            class="mb-4"
          >
            團隊介紹
          </v-chip>
          <h2 class="text-h2 text-h3-md font-weight-bold mb-4">
            專業團隊
          </h2>
          <p class="text-h6 text-medium-emphasis">
            由AI專家和3D打印工程師組成的專業團隊
          </p>
        </v-col>
      </v-row>

      <v-row class="team-grid">
        <v-col cols="12" sm="6" md="3" class="mb-8">
          <v-card class="transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-1 hover:shadow-[0_15px_30px_rgba(0,0,0,0.1)] dark:border-white/10 text-center" elevation="0">
            <v-card-text class="pa-6">
              <v-avatar size="120" color="primary" class="mb-4">
                <v-icon size="60" color="white">mdi-account</v-icon>
              </v-avatar>
              <h4 class="text-h6 font-weight-bold mb-2">張工程師</h4>
              <p class="text-body-2 text-medium-emphasis mb-4">AI算法專家</p>
              <p class="text-caption text-medium-emphasis">
                專注於深度學習和計算機視覺，擁有10年AI開發經驗
              </p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-8">
          <v-card class="transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-1 hover:shadow-[0_15px_30px_rgba(0,0,0,0.1)] dark:border-white/10 text-center" elevation="0">
            <v-card-text class="pa-6">
              <v-avatar size="120" color="secondary" class="mb-4">
                <v-icon size="60" color="white">mdi-account</v-icon>
              </v-avatar>
              <h4 class="text-h6 font-weight-bold mb-2">李設計師</h4>
              <p class="text-body-2 text-medium-emphasis mb-4">3D建模專家</p>
              <p class="text-caption text-medium-emphasis">
                專業的3D建模和設計師，擅長複雜模型的優化
              </p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-8">
          <v-card class="transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-1 hover:shadow-[0_15px_30px_rgba(0,0,0,0.1)] dark:border-white/10 text-center" elevation="0">
            <v-card-text class="pa-6">
              <v-avatar size="120" color="accent" class="mb-4">
                <v-icon size="60" color="white">mdi-account</v-icon>
              </v-avatar>
              <h4 class="text-h6 font-weight-bold mb-2">王技術員</h4>
              <p class="text-body-2 text-medium-emphasis mb-4">3D打印工程師</p>
              <p class="text-caption text-medium-emphasis">
                資深3D打印技術專家，確保每個作品的高品質
              </p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-8">
          <v-card class="transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-1 hover:shadow-[0_15px_30px_rgba(0,0,0,0.1)] dark:border-white/10 text-center" elevation="0">
            <v-card-text class="pa-6">
              <v-avatar size="120" color="success" class="mb-4">
                <v-icon size="60" color="white">mdi-account</v-icon>
              </v-avatar>
              <h4 class="text-h6 font-weight-bold mb-2">陳客服</h4>
              <p class="text-body-2 text-medium-emphasis mb-4">客戶服務經理</p>
              <p class="text-caption text-medium-emphasis">
                專業的客戶服務，為您提供貼心的售後支持
              </p>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>

    <!-- 聯繫我們區域 -->
    <v-container class="py-20">
      <v-row justify="center" align="center">
        <v-col cols="12" md="8" class="text-center">
          <h2 class="text-h2 text-h3-md font-weight-bold text-primary mb-6">
            準備好開始您的創意之旅了嗎？
          </h2>
          <p class="text-h5 text-medium-emphasis mb-8">
            立即聯繫我們，體驗AI技術的魔力
          </p>
          <div class="flex flex-col sm:flex-row justify-center items-center gap-4">
            <button
              @click="handleStartCreating"
              class="flex items-center justify-center px-10 py-6 bg-primary-600 text-white font-bold rounded-xl shadow-lg hover:bg-primary-700 transition-all duration-300 transform hover:scale-105"
            >
              <svg class="w-6 h-6 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path>
              </svg>
              <span>立即開始</span>
            </button>
            <button
              @click="contactDialog = true"
              class="flex items-center justify-center px-10 py-6 border-2 border-primary-600 text-primary-600 font-bold rounded-xl hover:bg-primary-50 transition-all duration-300 transform hover:scale-105"
            >
              <svg class="w-6 h-6 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path>
              </svg>
              <span>聯繫我們</span>
            </button>
          </div>
        </v-col>
      </v-row>
      <!-- 聯繫我們彈窗 -->
      <v-dialog v-model="contactDialog" max-width="700" scrim-clickable class="backdrop-blur-[10px]">
        <v-card class="rounded-xl overflow-hidden">
          <!-- 彈窗頭部 -->
          <div class="bg-gradient-to-r from-primary-600 to-secondary-600 pa-6 text-white">
            <div class="flex items-center justify-between">
              <div class="flex items-center">
                <v-icon size="32" class="mr-3">mdi-headphones</v-icon>
                <div>
                  <h2 class="text-h5 font-weight-bold">快速客服通道</h2>
                  <p class="text-sm opacity-90 mt-1">我們將在24小時內回覆您</p>
                </div>
              </div>
              <v-btn
                icon
                variant="text"
                color="white"
                @click="contactDialog = false"
                class="hover:bg-white/20"
              >
                <v-icon>mdi-close</v-icon>
              </v-btn>
            </div>
          </div>

          <!-- 彈窗內容 -->
          <v-card-text class="pa-6">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <!-- 聯繫表單 -->
              <div>
                <h3 class="text-h6 font-weight-bold text-primary mb-4">發送訊息</h3>
                <v-form @submit.prevent="submitContactForm">
                  <v-text-field
                    v-model="contactForm.name"
                    label="您的姓名"
                    variant="outlined"
                    required
                    class="mb-4 transition-all duration-300 ease-in-out focus-within:-translate-y-0.5"
                    prepend-inner-icon="mdi-account"
                  ></v-text-field>

                  <v-text-field
                    v-model="contactForm.email"
                    label="電子郵件"
                    variant="outlined"
                    type="email"
                    required
                    class="mb-4 transition-all duration-300 ease-in-out focus-within:-translate-y-0.5"
                    prepend-inner-icon="mdi-email"
                  ></v-text-field>

                  <v-select
                    v-model="contactForm.subject"
                    label="諮詢主題"
                    variant="outlined"
                    :items="contactSubjects"
                    required
                    class="mb-4 transition-all duration-300 ease-in-out focus-within:-translate-y-0.5"
                    prepend-inner-icon="mdi-tag"
                  ></v-select>

                  <v-textarea
                    v-model="contactForm.message"
                    label="詳細描述您的需求"
                    variant="outlined"
                    rows="4"
                    required
                    class="mb-4 transition-all duration-300 ease-in-out focus-within:-translate-y-0.5"
                    prepend-inner-icon="mdi-message"
                  ></v-textarea>

                  <v-btn
                    type="submit"
                    color="primary"
                    size="large"
                    block
                    class="font-weight-bold"
                    :loading="submitting"
                  >
                    <v-icon start>mdi-send</v-icon>
                    發送訊息
                  </v-btn>
                </v-form>
              </div>

              <!-- 聯繫資訊 -->
              <div class="max-h-[70vh] overflow-y-auto pr-2 scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-slate-100 hover:scrollbar-thumb-slate-400 dark:scrollbar-thumb-white/30 dark:hover:scrollbar-thumb-white/50 dark:scrollbar-track-white/10">
                <div class="bg-white rounded-xl shadow-sm mb-6">
                  <!-- sticky 標題 -->
                  <div class="sticky top-0 z-10 bg-white px-6 py-4 border-b border-gray-200">
                    <h3 class="text-h6 font-weight-bold text-primary">其他聯繫方式</h3>
                  </div>
                  <div class="p-6 space-y-4">
                    <div class="flex items-center p-3 bg-white rounded-lg shadow-sm transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-0.5 hover:shadow-[0_8px_25px_rgba(0,0,0,0.1)] dark:border-white/10 dark:bg-white/5">
                      <div class="bg-primary-100 p-2 rounded-lg mr-3">
                        <v-icon color="primary" size="24">mdi-phone</v-icon>
                      </div>
                      <div>
                        <p class="font-weight-bold text-sm">客服熱線</p>
                        <p class="text-sm text-gray-600">+886 2 1234 5678</p>
                      </div>
                    </div>

                    <div class="flex items-center p-3 bg-white rounded-lg shadow-sm transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-0.5 hover:shadow-[0_8px_25px_rgba(0,0,0,0.1)] dark:border-white/10 dark:bg-white/5">
                      <div class="bg-secondary-100 p-2 rounded-lg mr-3">
                        <v-icon color="secondary" size="24">mdi-email</v-icon>
                      </div>
                      <div>
                        <p class="font-weight-bold text-sm">電子郵件</p>
                        <p class="text-sm text-gray-600">support@ai3dprint.com</p>
                      </div>
                    </div>

                    <div class="flex items-center p-3 bg-white rounded-lg shadow-sm transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-0.5 hover:shadow-[0_8px_25px_rgba(0,0,0,0.1)] dark:border-white/10 dark:bg-white/5">
                      <div class="bg-accent-100 p-2 rounded-lg mr-3">
                        <v-icon color="accent" size="24">mdi-clock</v-icon>
                      </div>
                      <div>
                        <p class="font-weight-bold text-sm">服務時間</p>
                        <p class="text-sm text-gray-600">週一至週五 9:00-18:00</p>
                      </div>
                    </div>

                    <div class="flex items-center p-3 bg-white rounded-lg shadow-sm transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-0.5 hover:shadow-[0_8px_25px_rgba(0,0,0,0.1)] dark:border-white/10 dark:bg-white/5">
                      <div class="bg-success-100 p-2 rounded-lg mr-3">
                        <v-icon color="success" size="24">mdi-map-marker</v-icon>
                      </div>
                      <div>
                        <p class="font-weight-bold text-sm">公司地址</p>
                        <p class="text-sm text-gray-600">台北市信義區信義路五段7號</p>
                      </div>
                    </div>

                    <div class="flex items-center p-3 bg-white rounded-lg shadow-sm transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-0.5 hover:shadow-[0_8px_25px_rgba(0,0,0,0.1)] dark:border-white/10 dark:bg-white/5">
                      <div class="bg-warning-100 p-2 rounded-lg mr-3">
                        <v-icon color="warning" size="24">mdi-whatsapp</v-icon>
                      </div>
                      <div>
                        <p class="font-weight-bold text-sm">WhatsApp</p>
                        <p class="text-sm text-gray-600">+886 912 345 678</p>
                      </div>
                    </div>

                    <div class="flex items-center p-3 bg-white rounded-lg shadow-sm transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-0.5 hover:shadow-[0_8px_25px_rgba(0,0,0,0.1)] dark:border-white/10 dark:bg-white/5">
                      <div class="bg-info-100 p-2 rounded-lg mr-3">
                        <v-icon color="info" size="24">mdi-telegram</v-icon>
                      </div>
                      <div>
                        <p class="font-weight-bold text-sm">Telegram</p>
                        <p class="text-sm text-gray-600">@ai3dprint_support</p>
                      </div>
                    </div>

                    <div class="flex items-center p-3 bg-white rounded-lg shadow-sm transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-0.5 hover:shadow-[0_8px_25px_rgba(0,0,0,0.1)] dark:border-white/10 dark:bg-white/5">
                      <div class="bg-purple-100 p-2 rounded-lg mr-3">
                        <v-icon color="purple" size="24">mdi-facebook</v-icon>
                      </div>
                      <div>
                        <p class="font-weight-bold text-sm">Facebook</p>
                        <p class="text-sm text-gray-600">AI3DPrint Taiwan</p>
                      </div>
                    </div>

                    <div class="flex items-center p-3 bg-white rounded-lg shadow-sm transition-all duration-300 ease-in-out border border-black/5 hover:-translate-y-0.5 hover:shadow-[0_8px_25px_rgba(0,0,0,0.1)] dark:border-white/10 dark:bg-white/5">
                      <div class="bg-blue-100 p-2 rounded-lg mr-3">
                        <v-icon color="blue" size="24">mdi-linkedin</v-icon>
                      </div>
                      <div>
                        <p class="font-weight-bold text-sm">LinkedIn</p>
                        <p class="text-sm text-gray-600">AI3DPrint Company</p>
                      </div>
                    </div>
                  </div>
                  <!-- 常見問題快速連結 -->
                  <div class="px-6 pb-6">
                    <div class="mt-6">
                      <h4 class="text-sm font-weight-bold text-gray-700 mb-3">常見問題</h4>
                      <div class="space-y-1">
                        <button
                          v-for="faq in quickFaqs"
                          :key="faq.id"
                          @click="selectFaq(faq)"
                          class="w-full text-left p-2 text-sm text-gray-600 hover:bg-white hover:text-primary-600 rounded transition-colors"
                        >
                          <v-icon size="16" class="mr-2">mdi-help-circle</v-icon>
                          {{ faq.question }}
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </v-card-text>
        </v-card>
      </v-dialog>
    </v-container>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import StatsCard from '@/components/StatsCard.vue'
import { useRouter } from 'vue-router'
import { showAuthModal } from '@/utils/eventBus'
import { useUserStore } from '@/stores/user'

const statsSection = ref<HTMLElement>()
const contactDialog = ref(false)
const submitting = ref(false)

// 聯繫表單數據
const contactForm = ref({
  name: '',
  email: '',
  subject: '',
  message: ''
})

// 諮詢主題選項
const contactSubjects = [
  '技術諮詢',
  '價格詢問',
  '訂單問題',
  '售後服務',
  '合作提案',
  '其他'
]

// 常見問題
const quickFaqs = [
  { id: 1, question: '如何上傳圖片進行3D打印？' },
  { id: 2, question: '支持哪些圖片格式？' },
  { id: 3, question: '打印費用如何計算？' },
  { id: 4, question: '多久能收到打印成品？' },
  { id: 5, question: '如何追蹤訂單狀態？' },
  { id: 6, question: '可以打印什麼材質？' },
  { id: 7, question: '如何修改3D模型？' },
  { id: 8, question: '支持批量打印嗎？' },
  { id: 9, question: '如何申請退貨或換貨？' },
  { id: 10, question: '有企業合作方案嗎？' },
  { id: 11, question: '如何成為VIP會員？' },
  { id: 12, question: '支持國際配送嗎？' }
]

const router = useRouter()
const userStore = useUserStore()

const handleStartCreating = () => {
  if (userStore.isAuthenticated) {
    // 已登錄，直接跳轉到上傳頁面
    router.push('/upload')
  } else {
    // 未登錄，顯示登錄彈窗
    showAuthModal()
  }
}

const scrollToStats = () => {
  statsSection.value?.scrollIntoView({ behavior: 'smooth' })
}

// 提交聯繫表單
const submitContactForm = async () => {
  if (!contactForm.value.name || !contactForm.value.email || !contactForm.value.subject || !contactForm.value.message) {
    // 這裡可以添加表單驗證提示
    return
  }

  submitting.value = true

  try {
    // 模擬API調用
    await new Promise(resolve => setTimeout(resolve, 2000))

    // 成功提示
    console.log('聯繫表單已提交:', contactForm.value)

    // 重置表單
    contactForm.value = {
      name: '',
      email: '',
      subject: '',
      message: ''
    }

    // 關閉彈窗
    contactDialog.value = false

    // 這裡可以添加成功提示
    alert('感謝您的訊息！我們將在24小時內回覆您。')

  } catch (error) {
    console.error('提交失敗:', error)
    // 這裡可以添加錯誤提示
  } finally {
    submitting.value = false
  }
}

// 選擇常見問題
const selectFaq = (faq: any) => {
  contactForm.value.subject = '常見問題諮詢'
  contactForm.value.message = `我想了解：${faq.question}`
}
</script>

<style scoped>
/* 自定義滾動條樣式 */
.scrollbar-thin::-webkit-scrollbar {
  width: 6px;
}

.scrollbar-thin::-webkit-scrollbar-track {
  background: #f1f5f9;
  border-radius: 3px;
}

.scrollbar-thin::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
  transition: background 0.3s ease;
}

.scrollbar-thin::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* 深色主題滾動條 */
.v-theme--dark .scrollbar-thin::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
}

.v-theme--dark .scrollbar-thin::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
}

.v-theme--dark .scrollbar-thin::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}

/* 深色主題適配 bg-grey-lighten-5 */
.v-theme--dark .bg-grey-lighten-5 {
  background-color: rgba(255, 255, 255, 0.02) !important;
}
</style>
<style>
@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
</style>
