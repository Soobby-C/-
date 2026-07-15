import { defineStore } from 'pinia'
import { ref } from 'vue'

const API_BASE = 'http://localhost:8001'

export const useUserStore = defineStore('user', () => {
  const token = ref(sessionStorage.getItem('user_token') || '')
  const userInfo = ref(JSON.parse(sessionStorage.getItem('user_userInfo') || 'null'))
  const loading = ref(false)
  const error = ref('')

  async function login(username, password) {
    loading.value = true
    error.value = ''
    try {
      const res = await fetch(`${API_BASE}/api/user/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        token.value = data.data.access_token
        userInfo.value = data.data.user
        sessionStorage.setItem('user_token', token.value)
        sessionStorage.setItem('user_userInfo', JSON.stringify(userInfo.value))
        // 返回用户角色，供页面判断跳转
        return { success: true, role: data.data.user.role, token: data.data.access_token, user: data.data.user }
      } else {
        error.value = data.detail || '登录失败'
        return { success: false }
      }
    } catch (e) {
      error.value = '网络错误，请检查后端服务是否启动'
      return { success: false }
    } finally {
      loading.value = false
    }
  }

  async function register(form) {
    loading.value = true
    error.value = ''
    try {
      const res = await fetch(`${API_BASE}/api/user/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: form.name,
          username: form.username,
          password: form.password
        })
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        token.value = data.data.access_token
        userInfo.value = data.data.user
        sessionStorage.setItem('user_token', token.value)
        sessionStorage.setItem('user_userInfo', JSON.stringify(userInfo.value))
        return { success: true, role: data.data.user.role }
      } else {
        error.value = data.detail || '注册失败'
        return { success: false }
      }
    } catch (e) {
      error.value = '网络错误，请检查后端服务是否启动'
      return { success: false }
    } finally {
      loading.value = false
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    sessionStorage.removeItem('user_token')
    sessionStorage.removeItem('user_userInfo')
  }

  return { token, userInfo, loading, error, login, register, logout }
})
