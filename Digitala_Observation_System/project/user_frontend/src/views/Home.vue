<template>
  <div>
    <!-- Hero Section -->
    <section class="mb-xl">
      <div class="bg-gradient-to-r from-primary-container to-primary rounded-2xl p-xl text-white relative overflow-hidden">
        <div class="absolute top-0 right-0 w-[300px] h-[300px] bg-white/5 rounded-full -translate-y-1/2 translate-x-1/4"></div>
        <div class="absolute bottom-0 left-1/2 w-[200px] h-[200px] bg-white/5 rounded-full translate-y-1/2"></div>
        <div class="relative z-10">
          <h1 class="text-h1 font-heading mb-sm">欢迎回来，{{ userStore.userInfo.name }}</h1>
          <p class="text-body-lg opacity-90 mb-lg">探索数据智能，让数据洞察触手可及</p>
          <div class="flex gap-sm">
            <button class="px-lg py-sm bg-white text-primary rounded-lg text-label-md font-bold hover:shadow-lg transition-all active:scale-95" @click="$router.push('/chat')">
              <span class="material-symbols-outlined text-[16px] align-middle mr-xs">chat_bubble</span>开始沟通
            </button>
            <button class="px-lg py-sm bg-white/20 text-white rounded-lg text-label-md font-bold hover:bg-white/30 transition-all" @click="$router.push('/model-center')">
              <span class="material-symbols-outlined text-[16px] align-middle mr-xs">neurology</span>模型中心
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Quick Stats -->
    <section class="grid grid-cols-1 md:grid-cols-4 gap-gutter mb-xl">
      <div v-for="stat in quickStats" :key="stat.label" class="bg-white p-md rounded-xl border border-outline-variant/50 shadow-sm flex items-center gap-md hover:shadow-md transition-shadow">
        <div class="w-12 h-12 rounded-lg flex items-center justify-center" :class="stat.bgClass">
          <span class="material-symbols-outlined" :class="stat.iconClass">{{ stat.icon }}</span>
        </div>
        <div>
          <p class="text-label-sm text-on-surface-variant">{{ stat.label }}</p>
          <p class="text-h3 font-heading font-bold text-on-surface">{{ stat.value }}</p>
        </div>
      </div>
    </section>

    <!-- Feature Cards -->
    <section class="grid grid-cols-1 md:grid-cols-2 gap-gutter mb-xl">
      <div v-for="feature in features" :key="feature.title" class="bg-white rounded-xl border border-outline-variant/50 shadow-sm p-lg hover:shadow-md transition-shadow cursor-pointer group" @click="$router.push(feature.link)">
        <div class="w-12 h-12 rounded-lg flex items-center justify-center mb-md" :class="feature.bgClass">
          <span class="material-symbols-outlined text-2xl" :class="feature.iconClass">{{ feature.icon }}</span>
        </div>
        <h3 class="text-h3 font-heading text-on-surface mb-sm">{{ feature.title }}</h3>
        <p class="text-body-sm text-on-surface-variant mb-md">{{ feature.desc }}</p>
        <span class="text-label-md text-primary font-semibold flex items-center gap-xs group-hover:gap-sm transition-all">
          立即使用 <span class="material-symbols-outlined text-[16px]">arrow_forward</span>
        </span>
      </div>
    </section>

    <!-- Recent Queries -->
    <section class="bg-white rounded-xl border border-outline-variant/50 shadow-sm">
      <div class="p-md border-b border-outline-variant/50 flex items-center justify-between">
        <h2 class="text-h3 font-heading text-on-surface">最近查询</h2>
        <button class="text-label-md text-primary hover:underline" @click="$router.push('/chat')">查看全部</button>
      </div>
      <div class="divide-y divide-outline-variant/30">
        <div v-for="query in recentQueries" :key="query.id" class="px-lg py-md flex items-center gap-md hover:bg-surface-container-low transition-colors cursor-pointer">
          <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="query.bgClass">
            <span class="material-symbols-outlined text-[20px]" :class="query.iconClass">{{ query.icon }}</span>
          </div>
          <div class="flex-1">
            <p class="text-body-md font-medium text-on-surface">{{ query.question }}</p>
            <p class="text-label-sm text-on-surface-variant">{{ query.result }}</p>
          </div>
          <span class="text-label-sm text-on-surface-variant">{{ query.time }}</span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()

const quickStats = ref([
  { label: '数据源', value: '36', icon: 'database', bgClass: 'bg-primary/10', iconClass: 'text-primary' },
  { label: '今日查询', value: '128', icon: 'quiz', bgClass: 'bg-green-100', iconClass: 'text-green-700' },
  { label: '数据集', value: '54', icon: 'dataset', bgClass: 'bg-amber-100', iconClass: 'text-amber-700' },
  { label: '收藏', value: '12', icon: 'bookmark', bgClass: 'bg-purple-100', iconClass: 'text-purple-700' },
])

const features = ref([
  { title: '模型中心', desc: '浏览和选择可用的AI模型，体验智能对话', icon: 'neurology', bgClass: 'bg-primary/10', iconClass: 'text-primary', link: '/model-center' },
  { title: '社交沟通', desc: '与数字员工进行智能对话与协作', icon: 'chat_bubble', bgClass: 'bg-green-100', iconClass: 'text-green-700', link: '/chat' },
])

const recentQueries = ref([
  { id: 1, question: '查询近期政务数据采集趋势', result: '返回 32,450 条记录，日均增长 12.5%', time: '10分钟前', icon: 'quiz', bgClass: 'bg-primary/10', iconClass: 'text-primary' },
  { id: 2, question: '统计各行业数据采集量排名', result: '已生成排行榜图表', time: '1小时前', icon: 'bar_chart', bgClass: 'bg-green-100', iconClass: 'text-green-700' },
  { id: 3, question: '社交媒体舆情热点分析', result: '跨库查询完成，6个数据源', time: '3小时前', icon: 'analytics', bgClass: 'bg-amber-100', iconClass: 'text-amber-700' },
])
</script>
