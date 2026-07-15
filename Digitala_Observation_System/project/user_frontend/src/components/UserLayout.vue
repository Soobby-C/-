<template>
  <div class="flex h-screen overflow-hidden">
    <!-- Sidebar -->
    <aside class="fixed left-0 top-0 h-full w-[260px] bg-white flex flex-col border-r border-outline-variant/50 z-50">
      <!-- Logo -->
      <div class="px-lg py-lg flex flex-col gap-xs">
        <div class="flex items-center gap-sm">
          <div class="w-10 h-10 rounded-xl bg-primary-container flex items-center justify-center">
            <span class="material-symbols-outlined text-white">auto_awesome</span>
          </div>
          <div>
            <h1 class="text-h3 font-heading font-bold text-primary">数智瞭望</h1>
            <p class="text-label-sm text-on-surface-variant">数智瞭望平台</p>
          </div>
        </div>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 px-sm overflow-y-auto custom-scrollbar space-y-xs">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center gap-md px-md py-sm transition-colors rounded-lg"
          :class="isActive(item.path)
            ? 'text-primary font-bold bg-primary-fixed border-l-4 border-primary'
            : 'text-on-surface-variant hover:bg-surface-container-low border-l-4 border-transparent'"
        >
          <span class="material-symbols-outlined" :class="isActive(item.path) ? '' : 'opacity-70'">{{ item.icon }}</span>
          <span class="text-body-md">{{ item.label }}</span>
        </router-link>
      </nav>

      <!-- Bottom Section -->
      <div class="p-md border-t border-outline-variant/50">
        <!-- User Info Card -->
        <div class="flex items-center gap-sm p-sm rounded-lg bg-surface-container-low mb-sm">
          <div class="w-9 h-9 rounded-full bg-primary-container flex items-center justify-center text-white text-label-md font-bold">
            {{ userStore.userInfo.name.charAt(0) }}
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-label-md font-semibold text-on-surface truncate">{{ userStore.userInfo.name }}</p>
            <p class="text-label-sm text-on-surface-variant truncate">{{ userStore.userInfo.role === 'admin' ? '管理员' : '普通用户' }}</p>
          </div>
        </div>
        <div class="flex flex-col gap-xs">
          <router-link to="/profile" class="flex items-center gap-md px-md py-sm text-on-surface-variant hover:bg-surface-container-low transition-colors rounded-lg cursor-pointer">
            <span class="material-symbols-outlined">settings</span>
            <span class="text-body-md">个人设置</span>
          </router-link>
          <a class="flex items-center gap-md px-md py-sm text-error hover:bg-error-container/20 transition-colors rounded-lg cursor-pointer" @click="handleLogout">
            <span class="material-symbols-outlined">logout</span>
            <span class="text-body-md">退出登录</span>
          </a>
        </div>
      </div>
    </aside>

    <!-- Main Area -->
    <div class="ml-[260px] flex-1 flex flex-col h-screen overflow-hidden">
      <!-- Top Header -->
      <header class="h-16 w-full flex items-center justify-between px-lg bg-white/80 backdrop-blur-xl border-b border-outline-variant/50 z-40">
        <div class="flex items-center gap-xl">
          <h2 class="text-body-lg font-heading font-semibold text-primary-container">数智瞭望系统</h2>
        </div>
        <div class="flex items-center gap-md">
          <!-- Search -->
          <div class="relative">
            <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-outline">
              <span class="material-symbols-outlined text-[20px]">search</span>
            </span>
            <input class="pl-10 pr-4 py-xs border border-outline-variant rounded-full bg-surface-container-low text-body-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all w-52" placeholder="搜索数据、功能..." type="text" />
          </div>
          <!-- Notifications -->
          <button class="p-2 rounded-full hover:bg-surface-container-low text-on-surface-variant transition-colors relative">
            <span class="material-symbols-outlined">notifications</span>
            <span class="absolute top-1 right-1 w-2 h-2 bg-error rounded-full"></span>
          </button>
          <!-- Help -->
          <button class="p-2 rounded-full hover:bg-surface-container-low text-on-surface-variant transition-colors">
            <span class="material-symbols-outlined">help_outline</span>
          </button>
        </div>
      </header>

      <!-- Content -->
      <main class="flex-1 overflow-y-auto bg-background p-lg">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const menuItems = [
  { path: '/', icon: 'home', label: '首页' },
  { path: '/model-center', icon: 'neurology', label: '模型中心' },
  { path: '/digital-employee', icon: 'smart_toy', label: '数字员工' },
  { path: '/chat', icon: 'chat_bubble', label: '社交沟通' },
]

function isActive(path) {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>
