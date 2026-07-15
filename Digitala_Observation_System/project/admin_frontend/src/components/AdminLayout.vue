<template>
  <div class="flex h-screen overflow-hidden">
    <!-- Sidebar -->
    <aside class="fixed left-0 top-0 h-full w-[260px] bg-surface-container-highest flex flex-col border-r border-outline-variant z-50">
      <div class="px-lg py-lg flex flex-col gap-xs">
        <div class="flex items-center gap-sm">
          <div class="w-10 h-10 rounded-lg bg-primary flex items-center justify-center">
            <span class="material-symbols-outlined text-white">auto_awesome</span>
          </div>
          <div>
            <h1 class="text-headline-sm font-bold text-on-surface">管理控制台</h1>
            <p class="text-label-md text-on-surface-variant opacity-70">企业级管理后台</p>
          </div>
        </div>
      </div>
      <nav class="flex-1 px-sm overflow-y-auto custom-scrollbar space-y-xs">
        <template v-for="item in menuItems" :key="item.label">
          <!-- 有子菜单 -->
          <template v-if="item.children">
            <div
              class="flex items-center gap-md px-md py-sm transition-colors rounded-lg cursor-pointer"
              :class="isGroupActive(item) ? 'text-primary font-bold bg-surface-container-low' : 'text-on-surface-variant hover:bg-surface-container-low'"
              @click="toggleGroup(item.label)"
            >
              <span class="material-symbols-outlined">{{ item.icon }}</span>
              <span class="text-body-md flex-1">{{ item.label }}</span>
              <span class="material-symbols-outlined text-[18px] transition-transform" :class="expandedGroups[item.label] ? 'rotate-90' : ''">chevron_right</span>
            </div>
            <div v-show="expandedGroups[item.label]" class="ml-lg space-y-xs">
              <router-link
                v-for="child in item.children"
                :key="child.path"
                :to="child.path"
                class="flex items-center gap-md px-md py-xs transition-colors rounded-lg"
                :class="isActive(child.path)
                  ? 'text-primary font-bold border-l-4 border-primary bg-surface-container-low'
                  : 'text-on-surface-variant hover:bg-surface-container-low'"
              >
                <span class="material-symbols-outlined text-[20px]">{{ child.icon }}</span>
                <span class="text-body-md">{{ child.label }}</span>
              </router-link>
            </div>
          </template>
          <!-- 无子菜单 -->
          <router-link
            v-else
            :to="item.path"
            class="flex items-center gap-md px-md py-sm transition-colors rounded-lg"
            :class="isActive(item.path)
              ? 'text-primary font-bold border-l-4 border-primary bg-surface-container-low'
              : 'text-on-surface-variant hover:bg-surface-container-low'"
          >
            <span class="material-symbols-outlined">{{ item.icon }}</span>
            <span class="text-body-md">{{ item.label }}</span>
          </router-link>
        </template>
      </nav>
      <div class="p-md border-t border-outline-variant">
        <div class="flex flex-col gap-xs">
          <a class="flex items-center gap-md px-md py-sm text-on-surface-variant hover:bg-surface-container-low transition-colors rounded-lg cursor-pointer" @click="router.push('/settings')">
            <span class="material-symbols-outlined">settings</span>
            <span class="text-body-md">设置</span>
          </a>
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
      <header class="h-header-height w-full flex items-center justify-between px-lg bg-surface border-b border-outline-variant z-40">
        <div class="flex items-center gap-xl">
          <h2 class="text-headline-md font-bold text-primary-container">数智瞭望系统</h2>
        </div>
        <div class="flex items-center gap-md">
          <div class="flex items-center bg-surface-container-low px-md py-xs rounded-full gap-sm border border-outline-variant">
            <span class="material-symbols-outlined text-[20px] text-primary">verified_user</span>
            <span class="text-label-md text-on-surface-variant">权限等级: <b>高级管理员 (L4)</b></span>
          </div>
          <div class="flex items-center gap-sm">
            <span class="material-symbols-outlined cursor-pointer hover:text-primary transition-colors">notifications</span>
            <span class="material-symbols-outlined cursor-pointer hover:text-primary transition-colors">help_outline</span>
            <span class="material-symbols-outlined cursor-pointer hover:text-primary transition-colors">dark_mode</span>
          </div>
          <div class="flex items-center gap-sm pl-sm border-l border-outline-variant ml-sm">
            <div class="w-8 h-8 rounded-full bg-primary-container flex items-center justify-center text-on-primary">
              <span class="material-symbols-outlined text-[18px]">person</span>
            </div>
            <div class="hidden lg:block text-left">
              <p class="text-label-md font-bold text-on-surface">{{ userStore.userInfo.name }}</p>
              <p class="text-[10px] text-on-surface-variant uppercase tracking-wider">{{ userStore.userInfo.role }}</p>
            </div>
          </div>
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
import { reactive, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const menuItems = [
  { path: '/', icon: 'dashboard', label: '管理概览' },
  {
    label: '用户管理', icon: 'group',
    children: [
      { path: '/users', icon: 'person', label: '用户管理' },
      { path: '/roles', icon: 'admin_panel_settings', label: '角色管理' },
      { path: '/permissions', icon: 'key', label: '权限管理' },
    ]
  },
  {
    label: '数据采集', icon: 'travel_explore',
    children: [
      { path: '/data-collection', icon: 'search', label: '数据采集' },
      { path: '/crawl-sources', icon: 'source', label: '数据源管理' },
      { path: '/tasks', icon: 'assignment', label: '任务大厅' },
    ]
  },
  { path: '/models', icon: 'neurology', label: '模型管理' },
  { path: '/warehouse', icon: 'storage', label: '数据仓库' },
  { path: '/intelligent-qa', icon: 'quiz', label: '智能问数' },
  {
    label: '数字员工管理', icon: 'smart_toy',
    children: [
      { path: '/digital-employee/skills', icon: 'extension', label: '技能管理' },
      { path: '/digital-employee/agents', icon: 'smart_toy', label: '数字员工管理' },
    ]
  },
  { path: '/moderation', icon: 'policy', label: '内容审核' },
  { path: '/smart-screen', icon: 'dashboard', label: '可视化大屏' },
]

// 子菜单展开状态
const expandedGroups = reactive({ '用户管理': true, '数字员工管理': true, '数据采集': true })

function toggleGroup(label) {
  expandedGroups[label] = !expandedGroups[label]
}

function isGroupActive(item) {
  return item.children?.some(child => route.path === child.path)
}

function isActive(path) {
  return route.path === path
}

// 路由变化时自动展开对应分组
watch(() => route.path, (path) => {
  for (const item of menuItems) {
    if (item.children?.some(child => path === child.path)) {
      expandedGroups[item.label] = true
    }
  }
}, { immediate: true })

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>
