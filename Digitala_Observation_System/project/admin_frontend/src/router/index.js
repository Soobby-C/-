import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('../components/AdminLayout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue')
      },
      {
        path: 'users',
        name: 'UserManage',
        component: () => import('../views/rbac/UserManage.vue')
      },
      {
        path: 'roles',
        name: 'RoleManage',
        component: () => import('../views/rbac/RoleManage.vue')
      },
      {
        path: 'permissions',
        name: 'PermissionManage',
        component: () => import('../views/rbac/PermissionManage.vue')
      },
      {
        path: 'data-collection',
        name: 'DataCollection',
        component: () => import('../views/DataCollection.vue')
      },
      {
        path: 'crawl-sources',
        name: 'CrawlSources',
        component: () => import('../views/CrawlSources.vue')
      },
      {
        path: 'models',
        name: 'ModelManage',
        component: () => import('../views/ModelManage.vue')
      },
      {
        path: 'tasks',
        name: 'Tasks',
        component: () => import('../views/Tasks.vue')
      },
      {
        path: 'warehouse',
        name: 'Warehouse',
        component: () => import('../views/Warehouse.vue')
      },
      {
        path: 'intelligent-qa',
        name: 'IntelligentQA',
        component: () => import('../views/IntelligentQA.vue')
      },
      {
        path: 'agents',
        name: 'Agents',
        component: () => import('../views/Agents.vue')
      },
      {
        path: 'digital-employee/skills',
        name: 'SkillManagement',
        component: () => import('../views/digital-employee/SkillManagement.vue')
      },
      {
        path: 'digital-employee/agents',
        name: 'DigitalEmployee',
        component: () => import('../views/digital-employee/DigitalEmployee.vue')
      },
      {
        path: 'moderation',
        name: 'Moderation',
        component: () => import('../views/Moderation.vue')
      },
      {
        path: 'smart-screen',
        name: 'SmartScreen',
        component: () => import('../views/SmartScreen.vue')
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('../views/Settings.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

let tokenVerified = false

router.beforeEach(async (to, from, next) => {
  // 处理从用户端跳转过来的token参数（管理员免二次登录）
  const urlParams = new URLSearchParams(window.location.search)
  const urlToken = urlParams.get('token')
  const urlUserInfo = urlParams.get('userInfo')

  if (urlToken) {
    sessionStorage.setItem('admin_token', urlToken)
    if (urlUserInfo) {
      sessionStorage.setItem('admin_userInfo', urlUserInfo)
    }
    // 清除URL参数，避免token暴露在地址栏
    window.history.replaceState({}, document.title, '/')
    // 直接进入首页
    next('/')
    return
  }

  if (to.path === '/login') {
    const token = sessionStorage.getItem('admin_token')
    const userInfo = sessionStorage.getItem('admin_userInfo')
    if (token && userInfo) {
      try {
        const user = JSON.parse(userInfo)
        if (user.role === 'admin') {
          next('/')
          return
        }
      } catch (e) {}
    }
    next()
    return
  }

  if (to.meta.requiresAuth) {
    const token = sessionStorage.getItem('admin_token')
    const userInfo = sessionStorage.getItem('admin_userInfo')

    if (!token) { next('/login'); return }
    if (!userInfo) { sessionStorage.removeItem('admin_token'); next('/login'); return }

    let user
    try { user = JSON.parse(userInfo) } catch (e) {
      sessionStorage.removeItem('admin_token'); sessionStorage.removeItem('admin_userInfo')
      next('/login'); return
    }

    if (user.role !== 'admin') { next('/login'); return }

    if (!tokenVerified) {
      try {
        const res = await fetch('http://localhost:8001/api/admin/check', {
          headers: { 'Authorization': `Bearer ${token}` }
        })
        if (res.ok) {
          const data = await res.json()
          if (data.code === 200 && data.data.user.role === 'admin') {
            sessionStorage.setItem('admin_userInfo', JSON.stringify(data.data.user))
            tokenVerified = true
            next(); return
          }
        }
        sessionStorage.removeItem('admin_token'); sessionStorage.removeItem('admin_userInfo')
        document.cookie = 'admin_logged_in=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; SameSite=Strict'
        document.cookie = 'admin_role=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; SameSite=Strict'
        tokenVerified = false
        next('/login'); return
      } catch (e) { tokenVerified = true; next(); return }
    }

    next(); return
  }

  next()
})

export default router
