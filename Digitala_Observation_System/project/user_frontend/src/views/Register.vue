<template>
  <div class="flex flex-col min-h-screen relative overflow-hidden">
    <!-- Background -->
    <div class="absolute inset-0 z-0" style="background-image: radial-gradient(#c2c6d2 0.5px, transparent 0.5px); background-size: 24px 24px; opacity: 0.3;"></div>
    <div class="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary/5 rounded-full blur-[120px] z-0"></div>
    <div class="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-tertiary-container/5 rounded-full blur-[120px] z-0"></div>

    <main class="flex-grow flex items-center justify-center p-md relative z-10">
      <div class="w-full max-w-[480px]">
        <div class="bg-white border border-outline-variant rounded-xl p-xl flex flex-col items-center" style="box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.05);">
          <!-- Logo -->
          <div class="mb-xl flex flex-col items-center text-center">
            <div class="w-20 h-20 mb-md flex items-center justify-center">
              <div class="w-16 h-16 rounded-xl bg-primary-container flex items-center justify-center">
                <span class="material-symbols-outlined text-white text-4xl">auto_awesome</span>
              </div>
            </div>
            <h1 class="text-h1 font-heading text-primary">注册账号</h1>
            <p class="text-body-md text-on-surface-variant mt-sm">数智瞭望 · 数据智能平台</p>
          </div>

          <!-- Register Form -->
          <form class="w-full space-y-md" @submit.prevent="handleRegister">
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">姓名</label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-outline">
                  <span class="material-symbols-outlined">badge</span>
                </span>
                <input
                  v-model="form.name"
                  type="text"
                  placeholder="请输入真实姓名"
                  class="w-full pl-10 pr-4 py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all"
                />
              </div>
            </div>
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
                  :type="showPassword ? 'text' : 'password'"
                  placeholder="请设置密码（至少6位）"
                  class="w-full pl-10 pr-10 py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all"
                />
                <span class="absolute inset-y-0 right-0 pr-3 flex items-center text-outline cursor-pointer" @click="showPassword = !showPassword">
                  <span class="material-symbols-outlined text-[20px]">{{ showPassword ? 'visibility_off' : 'visibility' }}</span>
                </span>
              </div>
            </div>
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">确认密码</label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-outline">
                  <span class="material-symbols-outlined">lock</span>
                </span>
                <input
                  v-model="form.confirmPassword"
                  :type="showConfirm ? 'text' : 'password'"
                  placeholder="请再次输入密码"
                  class="w-full pl-10 pr-10 py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all"
                />
                <span class="absolute inset-y-0 right-0 pr-3 flex items-center text-outline cursor-pointer" @click="showConfirm = !showConfirm">
                  <span class="material-symbols-outlined text-[20px]">{{ showConfirm ? 'visibility_off' : 'visibility' }}</span>
                </span>
              </div>
            </div>

            <!-- Error Message -->
            <p v-if="errorMsg || userStore.error" class="text-label-sm text-red-500">{{ errorMsg || userStore.error }}</p>

            <!-- Agreement -->
            <label class="flex items-start gap-xs text-label-sm text-on-surface-variant cursor-pointer">
              <input type="checkbox" v-model="form.agreed" class="rounded border-outline-variant mt-xs" />
              <span>我已阅读并同意 <a class="text-primary hover:underline cursor-pointer">《用户服务协议》</a> 和 <a class="text-primary hover:underline cursor-pointer">《隐私政策》</a></span>
            </label>

            <button
              type="submit"
              :disabled="userStore.loading"
              class="w-full bg-primary-container text-white py-sm rounded-lg text-label-md font-bold hover:shadow-lg transition-all active:scale-95 disabled:opacity-50"
            >
              {{ userStore.loading ? '注册中...' : '注册账号' }}
            </button>
          </form>

          <p class="text-label-sm text-on-surface-variant mt-lg text-center">
            已有账号？<router-link to="/login" class="text-primary hover:underline font-semibold">立即登录</router-link>
          </p>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const showPassword = ref(false)
const showConfirm = ref(false)
const errorMsg = ref('')

const form = reactive({
  name: '',
  username: '',
  password: '',
  confirmPassword: '',
  agreed: false
})

async function handleRegister() {
  errorMsg.value = ''
  userStore.error = ''

  if (!form.name.trim()) {
    errorMsg.value = '请输入姓名'
    return
  }
  if (!form.username.trim()) {
    errorMsg.value = '请输入账号'
    return
  }
  if (form.password.length < 6) {
    errorMsg.value = '密码长度至少6位'
    return
  }
  if (form.password !== form.confirmPassword) {
    errorMsg.value = '两次输入的密码不一致'
    return
  }
  if (!form.agreed) {
    errorMsg.value = '请先同意用户服务协议和隐私政策'
    return
  }

  const result = await userStore.register(form)
  if (result && result.success) {
    if (result.role === 'admin') {
      window.location.href = 'http://localhost:5174/'
    } else {
      router.push('/')
    }
  }
}
</script>
