<template>
  <div class="flex flex-col min-h-screen relative overflow-hidden">
    <!-- Background Decoration -->
    <div class="absolute inset-0 z-0" style="background-image: radial-gradient(#cbd5e1 0.5px, transparent 0.5px); background-size: 24px 24px; opacity: 0.4;"></div>
    <div class="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary/5 rounded-full blur-[120px] z-0"></div>
    <div class="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-tertiary-container/5 rounded-full blur-[120px] z-0"></div>

    <main class="flex-grow flex items-center justify-center p-md relative z-10">
      <div class="w-full max-w-[440px]">
        <div class="bg-surface-container-lowest border border-outline-variant rounded-xl p-xl flex flex-col items-center" style="box-shadow: 0 1px 3px 0 rgba(0,0,0,0.05), 0 10px 15px -3px rgba(0,0,0,0.1);">
          <!-- Logo & Brand -->
          <div class="mb-xl flex flex-col items-center text-center">
            <div class="w-20 h-20 mb-md flex items-center justify-center">
              <div class="w-16 h-16 rounded-lg bg-primary flex items-center justify-center">
                <span class="material-symbols-outlined text-white text-4xl">auto_awesome</span>
              </div>
            </div>
            <h1 class="text-headline-lg text-headline-lg font-bold text-on-surface">数智瞭望系统</h1>
            <p class="text-body-md text-on-surface-variant mt-sm">管理控制台 · 企业级管理后台</p>
          </div>

          <!-- Login Form -->
          <form class="w-full space-y-lg" @submit.prevent="handleLogin">
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">账号</label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-outline">
                  <span class="material-symbols-outlined">person</span>
                </span>
                <input
                  v-model="form.username"
                  type="text"
                  placeholder="请输入管理员账号"
                  class="w-full pl-10 pr-4 py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all"
                />
              </div>
            </div>
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">密码</label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-outline">
                  <span class="material-symbols-outlined">lock</span>
                </span>
                <input
                  v-model="form.password"
                  type="password"
                  placeholder="请输入密码"
                  class="w-full pl-10 pr-4 py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all"
                />
              </div>
            </div>
            <div class="flex items-center justify-between">
              <label class="flex items-center gap-xs text-label-md text-on-surface-variant cursor-pointer">
                <input type="checkbox" class="rounded border-outline-variant" />
                记住登录
              </label>
              <a class="text-label-md text-primary hover:underline cursor-pointer">忘记密码?</a>
            </div>
            <p v-if="userStore.error" class="text-label-md text-red-500 text-center">{{ userStore.error }}</p>
            <button
              type="submit"
              :disabled="userStore.loading"
              class="w-full bg-primary text-on-primary py-sm rounded-lg text-title-lg font-bold hover:shadow-lg transition-all active:scale-95 disabled:opacity-50"
            >
              {{ userStore.loading ? '登录中...' : '登录系统' }}
            </button>
          </form>

          <p class="text-label-md text-on-surface-variant mt-lg text-center">
            仅限授权管理员访问 · RBAC权限控制
          </p>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const form = reactive({
  username: '',
  password: ''
})

async function handleLogin() {
  const result = await userStore.login(form.username, form.password)
  if (result && result.success) {
    if (result.role === 'admin') {
      // 管理员进入管理端
      router.push('/')
    } else {
      // 普通用户跳转到用户端
      window.location.href = 'http://localhost:5177/'
    }
  }
}
</script>
