import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import { aliases, mdi } from 'vuetify/iconsets/mdi'

export default createVuetify({
  components,
  directives,
  icons: {
    defaultSet: 'mdi',
    aliases,
    sets: {
      mdi,
    },
  },
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        dark: false,
        colors: {
          // 主要配色方案 - Friend palette
          primary: '#845ec2',      // 主紫色
          secondary: '#c197ff',    // 淺紫色
          accent: '#00c9a7',       // 青綠色
          error: '#EF4444',
          warning: '#F59E0B',
          info: '#3B82F6',
          success: '#00c9a7',      // 使用青綠色作為成功色
          surface: '#FFFFFF',
          background: '#F8FAFC',
          
          // 豐富的漸變色彩 - 基於新的配色方案
          'gradient-primary': '#845ec2',
          'gradient-secondary': '#c197ff',
          'gradient-success': '#00c9a7',
          'gradient-warning': '#F59E0B',
          'gradient-error': '#EF4444',
          'gradient-info': '#3B82F6',
          'gradient-purple': '#845ec2',
          'gradient-pink': '#c197ff',
          'gradient-orange': '#F97316',
          'gradient-teal': '#00c9a7',
          'gradient-indigo': '#845ec2',
          'gradient-cyan': '#00c9a7',
          'gradient-lime': '#84CC16',
          'gradient-amber': '#F59E0B',
          'gradient-deep-orange': '#EA580C',
          'gradient-blue-grey': '#64748B',
          
          // 新增色彩 - 基於Friend palette
          'gradient-violet': '#845ec2',
          'gradient-emerald': '#00c9a7',
          'gradient-rose': '#c197ff',
          'gradient-sky': '#00c9a7',
          'gradient-yellow': '#EAB308',
          'gradient-slate': '#475569',
          'gradient-dark-green': '#005b44',  // 深綠色
        },
      },
      dark: {
        dark: true,
        colors: {
          // 深色主題配色方案 - 基於Friend palette的深色版本
          primary: '#a178df',      // 更亮的紫色
          secondary: '#d5cabd',    // 淺色調
          accent: '#4ffbdf',       // 更亮的青綠色
          error: '#F87171',
          warning: '#FBBF24',
          info: '#60A5FA',
          success: '#4ffbdf',      // 使用亮青綠色作為成功色
          surface: '#1E293B',
          background: '#0F172A',
          
          // 深色主題漸變色彩
          'gradient-primary': '#a178df',
          'gradient-secondary': '#d5cabd',
          'gradient-success': '#4ffbdf',
          'gradient-warning': '#FBBF24',
          'gradient-error': '#F87171',
          'gradient-info': '#60A5FA',
          'gradient-purple': '#a178df',
          'gradient-pink': '#d5cabd',
          'gradient-orange': '#FB923C',
          'gradient-teal': '#4ffbdf',
          'gradient-indigo': '#a178df',
          'gradient-cyan': '#4ffbdf',
          'gradient-lime': '#A3E635',
          'gradient-amber': '#FBBF24',
          'gradient-deep-orange': '#FB7185',
          'gradient-blue-grey': '#94A3B8',
          
          // 新增深色色彩
          'gradient-violet': '#a178df',
          'gradient-emerald': '#4ffbdf',
          'gradient-rose': '#d5cabd',
          'gradient-sky': '#4ffbdf',
          'gradient-yellow': '#FBBF24',
          'gradient-slate': '#64748B',
          'gradient-dark-green': '#008f7a',  // 深綠色
        },
      },
    },
  },
  defaults: {
    VApp: {
      // 優化應用整體佈局
    },
    VAppBar: {
      // 現代化導航欄設計
      height: 64,
      density: 'comfortable',
      elevation: 0,
      color: 'surface',
    },
    VContainer: {
      // 優化容器邊距
      maxWidth: 1400,
      class: 'px-4 px-sm-6 px-md-8',
    },
    VMain: {
      // 主內容區域
      class: 'pa-0',
    },
    VCard: {
      rounded: 'xl',
      elevation: 0,
      class: 'pa-6',
      style: 'border: 1px solid rgba(0,0,0,0.05);',
    },
    VBtn: {
      rounded: 'xl',
      elevation: 0,
      size: 'default',
      density: 'comfortable',
      style: 'text-transform: none; font-weight: 600;',
    },
    VTextField: {
      rounded: 'xl',
      variant: 'outlined',
      density: 'comfortable',
      hideDetails: 'auto',
    },
    VSelect: {
      rounded: 'xl',
      variant: 'outlined',
      density: 'comfortable',
      hideDetails: 'auto',
    },
    VTextarea: {
      rounded: 'xl',
      variant: 'outlined',
      density: 'comfortable',
      hideDetails: 'auto',
    },
    VRow: {
      noGutters: false,
      class: 'ma-0',
    },
    VCol: {
      class: 'pa-3',
    },
    VFooter: {
      height: 64,
      density: 'comfortable',
      elevation: 0,
    },
    VSheet: {
      rounded: 'xl',
    },
    VDivider: {
      color: 'rgba(0,0,0,0.08)',
    },
  },
}) 