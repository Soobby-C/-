import { defineStore } from 'pinia'
import { ref } from 'vue'

const API_BASE = 'http://localhost:8001'

// Cookie工具函数
function setCookie(name, value, hours = 24) {
  const expires = new Date(Date.now() + hours * 3600000).toUTCString()
  document.cookie = `${name}=${encodeURIComponent(value)}; expires=${expires}; path=/; SameSite=Strict`
}

function getCookie(name) {
  const match = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'))
  return match ? decodeURIComponent(match[2]) : ''
}

function removeCookie(name) {
  document.cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; SameSite=Strict`
}

export const useUserStore = defineStore('user', () => {
  // 使用sessionStorage存储token（标签页关闭即失效）
  const token = ref(sessionStorage.getItem('admin_token') || '')
  // 使用cookie存储登录标识（用于路由守卫快速判断）
  const isLoggedIn = ref(!!getCookie('admin_logged_in'))
  const userInfo = ref(JSON.parse(sessionStorage.getItem('admin_userInfo') || 'null'))
  const loading = ref(false)
  const error = ref('')

  async function login(username, password) {
    loading.value = true
    error.value = ''
    try {
      const res = await fetch(`${API_BASE}/api/admin/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        token.value = data.data.access_token
        userInfo.value = data.data.user
        // sessionStorage：标签页关闭即清除，保障隐私
        sessionStorage.setItem('admin_token', token.value)
        sessionStorage.setItem('admin_userInfo', JSON.stringify(userInfo.value))
        // cookie：用于路由守卫快速判断是否登录（仅存标识，不存敏感信息）
        setCookie('admin_logged_in', '1', 24)
        setCookie('admin_role', userInfo.value.role, 24)
        isLoggedIn.value = true
        return { success: true, role: data.data.user.role }
      } else {
        error.value = data.detail || '登录失败'
        return { success: false, notAdmin: data.detail && data.detail.includes('不是管理员') }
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
    isLoggedIn.value = false
    sessionStorage.removeItem('admin_token')
    sessionStorage.removeItem('admin_userInfo')
    removeCookie('admin_logged_in')
    removeCookie('admin_role')
  }

  // 验证token是否有效（调用后端接口）
  async function verifyToken() {
    if (!token.value) return false
    try {
      const res = await fetch(`${API_BASE}/api/admin/check`, {
        headers: { 'Authorization': `Bearer ${token.value}` }
      })
      if (res.ok) {
        const data = await res.json()
        if (data.code === 200) {
          // 更新用户信息
          userInfo.value = data.data.user
          sessionStorage.setItem('admin_userInfo', JSON.stringify(userInfo.value))
          return true
        }
      }
      // token无效，清除登录状态
      logout()
      return false
    } catch (e) {
      // 网络错误，不清除状态（可能是临时网络问题）
      return true
    }
  }

  return { token, userInfo, loading, error, isLoggedIn, login, logout, verifyToken }
})
