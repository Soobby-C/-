<template>
  <div class="flex flex-col min-h-screen relative overflow-hidden">
    <!-- Background -->
    <div class="absolute inset-0 z-0" style="background-image: radial-gradient(#c2c6d2 0.5px, transparent 0.5px); background-size: 24px 24px; opacity: 0.3;"></div>
    <div class="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary/5 rounded-full blur-[120px] z-0"></div>
    <div class="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-tertiary-container/5 rounded-full blur-[120px] z-0"></div>

    <main class="flex-grow flex items-center justify-center p-md relative z-10">
      <div class="w-full max-w-[440px]">
        <div class="bg-white border border-outline-variant rounded-xl p-xl flex flex-col items-center" style="box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.05);">
          <!-- Logo -->
          <div class="mb-xl flex flex-col items-center text-center">
            <div class="w-20 h-20 mb-md flex items-center justify-center">
              <div class="w-16 h-16 rounded-xl bg-primary-container flex items-center justify-center">
                <span class="material-symbols-outlined text-white text-4xl">auto_awesome</span>
              </div>
            </div>
            <h1 class="text-h1 font-heading text-primary">数智瞭望</h1>
            <p class="text-body-md text-on-surface-variant mt-sm">数智瞭望 · 数据智能平台</p>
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
                  placeholder="请输入账号"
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
              <label class="flex items-center gap-xs text-label-sm text-on-surface-variant cursor-pointer">
                <input type="checkbox" class="rounded border-outline-variant" />
                记住登录
              </label>
              <a class="text-label-sm text-primary hover:underline cursor-pointer">忘记密码?</a>
            </div>
            <p v-if="userStore.error" class="text-label-sm text-red-500 text-center">{{ userStore.error }}</p>
            <button
              type="submit"
              :disabled="userStore.loading"
              class="w-full bg-primary-container text-white py-sm rounded-lg text-label-md font-bold hover:shadow-lg transition-all active:scale-95 disabled:opacity-50"
            >
              {{ userStore.loading ? '登录中...' : '登录系统' }}
            </button>
          </form>

          <p class="text-label-sm text-on-surface-variant mt-lg text-center">
            管理员账号登录后将自动进入管理后台
          </p>

          <p class="text-label-sm text-on-surface-variant mt-lg text-center">
            还没有账号？<router-link to="/register" class="text-primary hover:underline font-semibold">立即注册</router-link>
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
      // 管理员直接跳转管理端，通过URL传递token实现免二次登录
      window.location.href = 'http://localhost:5174/?token=' + encodeURIComponent(result.token) + '&userInfo=' + encodeURIComponent(JSON.stringify(result.user))
    } else {
      // 普通用户留在用户端
      router.push('/')
    }
  }
}
</script>
