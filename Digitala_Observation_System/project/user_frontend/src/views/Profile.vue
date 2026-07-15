<template>
  <div class="max-w-3xl mx-auto">
    <div class="mb-xl">
      <h2 class="text-headline-lg text-on-surface">个人设置</h2>
      <p class="text-body-lg text-on-surface-variant mt-sm">管理个人信息与账号安全</p>
    </div>

    <!-- 个人信息卡片 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-lg mb-lg">
      <div class="flex items-center gap-lg mb-lg">
        <div class="w-16 h-16 rounded-full bg-primary-container flex items-center justify-center text-on-primary">
          <span class="text-headline-md font-bold">{{ (userStore.userInfo?.name || 'U').charAt(0) }}</span>
        </div>
        <div>
          <h3 class="text-title-lg text-on-surface font-bold">{{ userStore.userInfo?.name || '-' }}</h3>
          <p class="text-body-md text-on-surface-variant">{{ userStore.userInfo?.username || '-' }}</p>
          <span class="inline-block mt-xs px-sm py-xs rounded-full text-label-md bg-primary-container text-on-primary-container">
            {{ userStore.userInfo?.role === 'admin' ? '管理员' : '普通用户' }}
          </span>
        </div>
      </div>

      <div class="border-t border-outline-variant pt-md">
        <h4 class="text-title-md text-on-surface mb-md">基本信息</h4>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-md mb-md">
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">姓名</label>
            <input v-model="profileForm.name" type="text" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="请输入姓名" />
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">账号</label>
            <input :value="userStore.userInfo?.username" type="text" disabled class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md text-on-surface-variant cursor-not-allowed" />
          </div>
        </div>
        <div class="flex justify-end">
          <button @click="saveProfile" :disabled="savingProfile" class="px-md py-sm bg-primary text-on-primary rounded-lg text-body-md font-medium hover:shadow-lg transition-all active:scale-95 disabled:opacity-50">
            <span v-if="savingProfile" class="material-symbols-outlined text-[16px] align-middle animate-spin">progress_activity</span>
            <span v-else class="material-symbols-outlined text-[16px] align-middle mr-xs">save</span>
            {{ savingProfile ? '保存中...' : '保存修改' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 修改密码卡片 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-lg mb-lg">
      <h4 class="text-title-md text-on-surface mb-md">修改密码</h4>
      <div class="space-y-md max-w-md">
        <div>
          <label class="block text-label-md text-on-surface-variant mb-xs">原密码</label>
          <input v-model="passwordForm.old_password" type="password" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="请输入原密码" />
        </div>
        <div>
          <label class="block text-label-md text-on-surface-variant mb-xs">新密码</label>
          <input v-model="passwordForm.new_password" type="password" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="至少6位字符" />
        </div>
        <div>
          <label class="block text-label-md text-on-surface-variant mb-xs">确认新密码</label>
          <input v-model="passwordForm.confirm_password" type="password" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="再次输入新密码" />
        </div>
        <div class="flex justify-end">
          <button @click="changePassword" :disabled="savingPassword" class="px-md py-sm bg-primary text-on-primary rounded-lg text-body-md font-medium hover:shadow-lg transition-all active:scale-95 disabled:opacity-50">
            <span v-if="savingPassword" class="material-symbols-outlined text-[16px] align-middle animate-spin">progress_activity</span>
            <span v-else class="material-symbols-outlined text-[16px] align-middle mr-xs">lock</span>
            {{ savingPassword ? '修改中...' : '修改密码' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 账号信息 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-lg">
      <h4 class="text-title-md text-on-surface mb-md">账号信息</h4>
      <div class="space-y-sm">
        <div class="flex items-center justify-between py-sm border-b border-outline-variant">
          <span class="text-body-md text-on-surface-variant">账号ID</span>
          <span class="text-body-md text-on-surface font-medium">{{ userStore.userInfo?.id || '-' }}</span>
        </div>
        <div class="flex items-center justify-between py-sm border-b border-outline-variant">
          <span class="text-body-md text-on-surface-variant">角色</span>
          <span class="text-body-md text-on-surface font-medium">{{ userStore.userInfo?.role === 'admin' ? '管理员' : '普通用户' }}</span>
        </div>
        <div class="flex items-center justify-between py-sm border-b border-outline-variant">
          <span class="text-body-md text-on-surface-variant">注册时间</span>
          <span class="text-body-md text-on-surface font-medium">{{ formatDateTime(userStore.userInfo?.created_at) }}</span>
        </div>
        <div class="flex items-center justify-between py-sm">
          <span class="text-body-md text-on-surface-variant">账号操作</span>
          <button class="px-md py-xs border border-error text-error rounded-lg text-label-md hover:bg-error-container/20 transition-colors" @click="handleLogout">退出登录</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const API_BASE = 'http://localhost:8001/api/user'
const router = useRouter()
const userStore = useUserStore()
const token = () => sessionStorage.getItem('user_token') || ''
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const profileForm = ref({
  name: userStore.userInfo?.name || ''
})

const passwordForm = ref({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const savingProfile = ref(false)
const savingPassword = ref(false)

function formatDateTime(t) {
  if (!t) return '-'
  try {
    const d = new Date(t)
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
  } catch { return '-' }
}

async function saveProfile() {
  if (!profileForm.value.name.trim()) {
    alert('姓名不能为空')
    return
  }
  savingProfile.value = true
  try {
    const res = await fetch(`${API_BASE}/profile`, {
      method: 'PUT',
      headers: headers(),
      body: JSON.stringify({ name: profileForm.value.name.trim() })
    })
    const data = await res.json()
    if (data.code === 200) {
      const updated = { ...userStore.userInfo, name: profileForm.value.name.trim() }
      userStore.userInfo = updated
      sessionStorage.setItem('user_userInfo', JSON.stringify(updated))
      alert('保存成功')
    } else {
      alert(data.detail || '保存失败')
    }
  } catch (e) {
    alert('网络错误')
  } finally {
    savingProfile.value = false
  }
}

async function changePassword() {
  const { old_password, new_password, confirm_password } = passwordForm.value
  if (!old_password || !new_password || !confirm_password) {
    alert('请填写所有密码字段')
    return
  }
  if (new_password.length < 6) {
    alert('新密码长度不能少于6位')
    return
  }
  if (new_password !== confirm_password) {
    alert('两次输入的新密码不一致')
    return
  }
  if (old_password === new_password) {
    alert('新密码不能与原密码相同')
    return
  }
  savingPassword.value = true
  try {
    const res = await fetch(`${API_BASE}/password`, {
      method: 'PUT',
      headers: headers(),
      body: JSON.stringify({ old_password, new_password })
    })
    const data = await res.json()
    if (data.code === 200) {
      alert('密码修改成功')
      passwordForm.value = { old_password: '', new_password: '', confirm_password: '' }
    } else {
      alert(data.detail || '修改失败')
    }
  } catch (e) {
    alert('网络错误')
  } finally {
    savingPassword.value = false
  }
}

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>
