<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">用户管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">管理系统用户账号与角色分配，角色关联权限自动生效。</p>
      </div>
      <button @click="openCreateDialog" class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
        <span class="material-symbols-outlined">person_add</span>
        新增用户
      </button>
    </div>

    <!-- 搜索筛选 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md mb-lg flex flex-wrap items-center gap-md">
      <div class="relative flex-1 min-w-[200px]">
        <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-outline">
          <span class="material-symbols-outlined">search</span>
        </span>
        <input v-model="searchText" @keyup.enter="loadUsers" class="pl-10 pr-4 py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary w-full" placeholder="搜索用户名或姓名..." type="text" />
      </div>
      <select v-model="filterRole" @change="loadUsers" class="border border-outline-variant bg-surface-container-lowest rounded-lg text-body-md px-md py-sm min-w-[140px]">
        <option value="">全部角色</option>
        <optgroup label="系统角色">
          <option value="admin">管理员</option>
          <option value="user">普通用户</option>
        </optgroup>
        <optgroup label="RBAC角色" v-if="allRoles.length">
          <option v-for="r in allRoles" :key="'rbac_'+r.id" :value="'rbac:'+r.id">{{ r.name }}</option>
        </optgroup>
      </select>
      <button @click="loadUsers" class="bg-primary/10 text-primary px-md py-sm rounded-lg text-title-md hover:bg-primary/20 transition-colors">查询</button>
    </div>

    <!-- 用户表格 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead class="bg-surface-container-low">
            <tr>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">用户</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">账号</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">系统角色</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">RBAC角色</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">关联权限</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">创建时间</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-right">操作</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-outline-variant">
            <tr v-for="user in users" :key="user.id" class="hover:bg-surface-container-low transition-colors group">
              <td class="px-lg py-md">
                <div class="flex items-center gap-sm">
                  <div class="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-primary text-label-md font-bold">{{ user.name?.charAt(0) || '?' }}</div>
                  <span class="text-body-lg font-medium text-on-surface">{{ user.name }}</span>
                </div>
              </td>
              <td class="px-lg py-md text-body-md text-on-surface-variant">{{ user.username }}</td>
              <td class="px-lg py-md">
                <span class="px-sm py-xs rounded text-label-md" :class="user.role === 'admin' ? 'bg-primary/10 text-primary' : 'bg-surface-container-high text-on-surface-variant'">{{ user.role === 'admin' ? '管理员' : '普通用户' }}</span>
              </td>
              <td class="px-lg py-md">
                <div class="flex flex-wrap gap-xs">
                  <span v-for="r in user.roles" :key="r.id" class="px-sm py-xs rounded text-label-md cursor-pointer transition-colors" :class="getRoleBadgeClass(r)" @click="openRoleDetail(r)">
                    {{ r.name }}
                  </span>
                  <span v-if="!user.roles?.length" class="text-label-md text-on-surface-variant">未分配</span>
                </div>
              </td>
              <td class="px-lg py-md">
                <div class="flex flex-wrap gap-xs max-w-[240px]">
                  <span v-for="perm in getUserPermissions(user).slice(0, 3)" :key="perm.code" class="px-xs py-xs bg-surface-container-low rounded text-[11px] text-on-surface-variant">{{ perm.name }}</span>
                  <span v-if="getUserPermissions(user).length > 3" class="px-xs py-xs bg-primary/10 rounded text-[11px] text-primary cursor-pointer" @click="openPermDetail(user)">+{{ getUserPermissions(user).length - 3 }}</span>
                  <span v-if="!getUserPermissions(user).length" class="text-label-md text-on-surface-variant">-</span>
                </div>
              </td>
              <td class="px-lg py-md text-body-md text-on-surface-variant">{{ user.created_at?.substring(0, 10) }}</td>
              <td class="px-lg py-md text-right">
                <div class="flex items-center justify-end gap-sm opacity-60 group-hover:opacity-100 transition-opacity">
                  <button @click="openRoleSwitchDialog(user)" class="p-1 hover:text-primary transition-colors" title="切换角色"><span class="material-symbols-outlined">admin_panel_settings</span></button>
                  <button @click="openEditDialog(user)" class="p-1 hover:text-primary transition-colors" title="编辑"><span class="material-symbols-outlined">edit</span></button>
                  <button @click="handleDelete(user)" class="p-1 hover:text-error transition-colors" title="删除"><span class="material-symbols-outlined">delete</span></button>
                </div>
              </td>
            </tr>
            <tr v-if="!users.length">
              <td colspan="7" class="px-lg py-xl text-center text-on-surface-variant">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
      <!-- 分页 -->
      <div class="p-md border-t border-outline-variant flex items-center justify-between">
        <span class="text-label-md text-on-surface-variant">共 {{ total }} 条记录</span>
        <div class="flex items-center gap-sm">
          <button @click="changePage(page - 1)" :disabled="page <= 1" class="px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low disabled:opacity-50">上一页</button>
          <span class="px-sm py-xs text-label-md text-on-surface">{{ page }} / {{ totalPages || 1 }}</span>
          <button @click="changePage(page + 1)" :disabled="page >= totalPages" class="px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low disabled:opacity-50">下一页</button>
        </div>
      </div>
    </div>

    <!-- 新增/编辑弹窗 -->
    <div v-if="showDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showDialog = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[600px] p-xl max-h-[90vh] overflow-y-auto">
        <h3 class="text-headline-sm text-on-surface mb-lg">{{ isEdit ? '编辑用户' : '新增用户' }}</h3>
        <div class="space-y-md">
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">姓名</label>
            <input v-model="form.name" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="请输入姓名" />
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">账号</label>
            <input v-model="form.username" :disabled="isEdit" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary disabled:opacity-50" placeholder="请输入账号" />
          </div>
          <div v-if="!isEdit">
            <label class="block text-label-md text-on-surface-variant mb-xs">密码</label>
            <input v-model="form.password" type="password" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="请输入密码" />
          </div>
          <div v-if="isEdit">
            <label class="block text-label-md text-on-surface-variant mb-xs">新密码（留空不修改）</label>
            <input v-model="form.password" type="password" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="留空则不修改密码" />
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">系统角色</label>
            <select v-model="form.role" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary">
              <option value="user">普通用户</option>
              <option value="admin">管理员</option>
            </select>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">RBAC角色（关联权限自动生效）</label>
            <div class="border border-outline-variant rounded-lg bg-surface-container-low max-h-[280px] overflow-y-auto">
              <div v-for="r in allRoles" :key="r.id"
                class="flex items-start gap-sm p-sm border-b border-outline-variant/50 last:border-b-0 cursor-pointer hover:bg-surface-container-low/80 transition-colors"
                @click="toggleFormRole(r.id)">
                <input type="checkbox" :value="r.id" v-model="form.role_ids" class="rounded mt-xs" @click.stop />
                <div class="flex-1 min-w-0">
                  <div class="flex items-center gap-sm">
                    <span class="text-body-md font-medium text-on-surface">{{ r.name }}</span>
                    <span class="px-xs py-xs rounded text-[11px]" :class="getLevelBadgeClass(r.level)">L{{ r.level }}</span>
                    <span v-if="r.is_system" class="flex items-center gap-xs text-[11px] text-primary">
                      <span class="material-symbols-outlined text-[12px]">verified</span>内置
                    </span>
                  </div>
                  <p v-if="r.description" class="text-label-md text-on-surface-variant mt-xs truncate">{{ r.description }}</p>
                  <div v-if="r.permissions?.length" class="flex flex-wrap gap-xs mt-xs">
                    <span v-for="p in r.permissions.slice(0, 4)" :key="p.id" class="px-xs py-xs bg-surface-container-high rounded text-[11px] text-on-surface-variant">{{ p.name }}</span>
                    <span v-if="r.permissions.length > 4" class="px-xs py-xs bg-primary/10 rounded text-[11px] text-primary">+{{ r.permissions.length - 4 }}</span>
                  </div>
                </div>
              </div>
              <p v-if="!allRoles.length" class="p-md text-label-md text-on-surface-variant text-center">暂无角色，请先在角色管理中创建</p>
            </div>
            <!-- 已选角色汇总 -->
            <div v-if="form.role_ids.length" class="mt-sm p-sm bg-primary/5 rounded-lg">
              <p class="text-label-md text-primary font-medium mb-xs">已选角色关联的权限（共 {{ formPermissionCount }} 项）</p>
              <div class="flex flex-wrap gap-xs">
                <span v-for="p in formPermissions" :key="p.code" class="px-xs py-xs bg-surface-container-low rounded text-[11px] text-on-surface-variant">{{ p.name }}</span>
              </div>
            </div>
          </div>
        </div>
        <div class="flex justify-end gap-md mt-xl">
          <button @click="showDialog = false" class="px-lg py-sm border border-outline-variant rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low">取消</button>
          <button @click="handleSave" class="px-lg py-sm bg-primary text-on-primary rounded-lg text-title-md hover:shadow-lg active:scale-95">保存</button>
        </div>
      </div>
    </div>

    <!-- 快速切换角色弹窗 -->
    <div v-if="showRoleSwitchDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showRoleSwitchDialog = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[480px] p-xl max-h-[90vh] overflow-y-auto">
        <div class="flex items-center gap-sm mb-lg">
          <span class="material-symbols-outlined text-primary">admin_panel_settings</span>
          <div>
            <h3 class="text-headline-sm text-on-surface">切换角色</h3>
            <p class="text-label-md text-on-surface-variant">为 {{ roleSwitchUser?.name }} 分配RBAC角色</p>
          </div>
        </div>
        <div class="space-y-sm mb-lg">
          <div v-for="r in allRoles" :key="r.id"
            class="flex items-start gap-sm p-sm rounded-lg border-2 cursor-pointer transition-all"
            :class="roleSwitchIds.includes(r.id) ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'"
            @click="toggleSwitchRole(r.id)">
            <div class="w-5 h-5 mt-xs rounded border-2 flex items-center justify-center transition-colors"
              :class="roleSwitchIds.includes(r.id) ? 'bg-primary border-primary' : 'border-outline-variant'">
              <span v-if="roleSwitchIds.includes(r.id)" class="material-symbols-outlined text-white text-[14px]">check</span>
            </div>
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-sm">
                <span class="text-body-md font-medium text-on-surface">{{ r.name }}</span>
                <span class="px-xs py-xs rounded text-[11px]" :class="getLevelBadgeClass(r.level)">L{{ r.level }}</span>
              </div>
              <p v-if="r.description" class="text-label-md text-on-surface-variant mt-xs">{{ r.description }}</p>
              <div v-if="r.permissions?.length" class="flex flex-wrap gap-xs mt-xs">
                <span v-for="p in r.permissions.slice(0, 3)" :key="p.id" class="px-xs py-xs bg-surface-container-high rounded text-[11px] text-on-surface-variant">{{ p.name }}</span>
                <span v-if="r.permissions.length > 3" class="px-xs py-xs bg-primary/10 rounded text-[11px] text-primary">+{{ r.permissions.length - 3 }}</span>
              </div>
            </div>
          </div>
        </div>
        <!-- 权限预览 -->
        <div v-if="switchPermissionCount > 0" class="p-sm bg-green-50 rounded-lg mb-lg">
          <p class="text-label-md text-green-700 font-medium mb-xs">切换后生效权限（共 {{ switchPermissionCount }} 项）</p>
          <div class="flex flex-wrap gap-xs">
            <span v-for="p in switchPermissions" :key="p.code" class="px-xs py-xs bg-white rounded text-[11px] text-green-700 border border-green-200">{{ p.name }}</span>
          </div>
        </div>
        <div v-else class="p-sm bg-surface-container-low rounded-lg mb-lg">
          <p class="text-label-md text-on-surface-variant">未选择角色，将无任何RBAC权限</p>
        </div>
        <div class="flex justify-end gap-md">
          <button @click="showRoleSwitchDialog = false" class="px-lg py-sm border border-outline-variant rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low">取消</button>
          <button @click="saveRoleSwitch" class="px-lg py-sm bg-primary text-on-primary rounded-lg text-title-md hover:shadow-lg active:scale-95">确认切换</button>
        </div>
      </div>
    </div>

    <!-- 角色详情弹窗 -->
    <div v-if="showRoleDetailDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showRoleDetailDialog = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[480px] p-xl">
        <div class="flex items-center justify-between mb-lg">
          <h3 class="text-headline-sm text-on-surface">角色详情</h3>
          <button @click="showRoleDetailDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div v-if="detailRole" class="space-y-md">
          <div class="flex items-center gap-sm">
            <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="getRoleBgClass(detailRole.level)">
              <span class="material-symbols-outlined" :class="getRoleIconClass(detailRole.level)">{{ getRoleIcon(detailRole.level) }}</span>
            </div>
            <div>
              <h4 class="text-title-lg text-on-surface">{{ detailRole.name }}</h4>
              <div class="flex items-center gap-sm">
                <code class="text-label-md text-on-surface-variant bg-surface-container-low px-sm py-xs rounded">{{ detailRole.code }}</code>
                <span class="px-xs py-xs rounded text-[11px]" :class="getLevelBadgeClass(detailRole.level)">L{{ detailRole.level }}</span>
              </div>
            </div>
          </div>
          <p v-if="detailRole.description" class="text-body-md text-on-surface-variant">{{ detailRole.description }}</p>
          <div>
            <p class="text-label-md text-on-surface-variant mb-sm">关联权限（{{ detailRole.permissions?.length || 0 }} 项）</p>
            <div class="flex flex-wrap gap-xs">
              <span v-for="p in detailRole.permissions" :key="p.id" class="px-sm py-xs bg-surface-container-low rounded text-label-md text-on-surface-variant">{{ p.name }}</span>
              <span v-if="!detailRole.permissions?.length" class="text-label-md text-on-surface-variant">暂无权限</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 用户权限详情弹窗 -->
    <div v-if="showPermDetailDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showPermDetailDialog = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[560px] p-xl max-h-[80vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-lg">
          <h3 class="text-headline-sm text-on-surface">{{ permDetailUser?.name }} 的权限</h3>
          <button @click="showPermDetailDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div v-if="permDetailUser" class="space-y-md">
          <div v-for="r in permDetailUser.roles" :key="r.id" class="border border-outline-variant rounded-lg overflow-hidden">
            <div class="flex items-center gap-sm p-sm bg-surface-container-low">
              <span class="material-symbols-outlined text-primary text-[18px]">{{ getRoleIcon(r.level || 1) }}</span>
              <span class="text-body-md font-medium text-on-surface">{{ r.name }}</span>
              <span class="px-xs py-xs rounded text-[11px]" :class="getLevelBadgeClass(r.level || 1)">L{{ r.level || 1 }}</span>
              <span class="text-label-md text-on-surface-variant ml-auto">{{ getRolePermissions(r).length }} 项权限</span>
            </div>
            <div class="p-sm flex flex-wrap gap-xs">
              <span v-for="p in getRolePermissions(r)" :key="p.id" class="px-sm py-xs bg-surface-container-low rounded text-label-md text-on-surface-variant">{{ p.name }}</span>
              <span v-if="!getRolePermissions(r).length" class="text-label-md text-on-surface-variant">暂无权限</span>
            </div>
          </div>
          <div v-if="!permDetailUser.roles?.length" class="text-center py-md text-on-surface-variant">该用户未分配RBAC角色</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API = 'http://localhost:8001/api/admin/rbac'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const users = ref([])
const allRoles = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const totalPages = ref(0)
const searchText = ref('')
const filterRole = ref('')

const showDialog = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const form = ref({ name: '', username: '', password: '', role: 'user', role_ids: [] })

// 快速切换角色
const showRoleSwitchDialog = ref(false)
const roleSwitchUser = ref(null)
const roleSwitchIds = ref([])

// 角色详情
const showRoleDetailDialog = ref(false)
const detailRole = ref(null)

// 用户权限详情
const showPermDetailDialog = ref(false)
const permDetailUser = ref(null)

// 计算表单中已选角色的权限
const formPermissions = computed(() => {
  const perms = []
  const seen = new Set()
  for (const rid of form.value.role_ids) {
    const role = allRoles.value.find(r => r.id === rid)
    if (role?.permissions) {
      for (const p of role.permissions) {
        if (!seen.has(p.code)) {
          seen.add(p.code)
          perms.push(p)
        }
      }
    }
  }
  return perms
})
const formPermissionCount = computed(() => formPermissions.value.length)

// 切换角色时的权限预览
const switchPermissions = computed(() => {
  const perms = []
  const seen = new Set()
  for (const rid of roleSwitchIds.value) {
    const role = allRoles.value.find(r => r.id === rid)
    if (role?.permissions) {
      for (const p of role.permissions) {
        if (!seen.has(p.code)) {
          seen.add(p.code)
          perms.push(p)
        }
      }
    }
  }
  return perms
})
const switchPermissionCount = computed(() => switchPermissions.value.length)

// 获取用户的全部权限（通过角色聚合）
function getUserPermissions(user) {
  const perms = []
  const seen = new Set()
  for (const r of (user.roles || [])) {
    const role = allRoles.value.find(ar => ar.id === r.id)
    if (role?.permissions) {
      for (const p of role.permissions) {
        if (!seen.has(p.code)) {
          seen.add(p.code)
          perms.push(p)
        }
      }
    }
  }
  return perms
}

function getRolePermissions(roleRef) {
  const role = allRoles.value.find(r => r.id === roleRef.id)
  return role?.permissions || []
}

async function loadUsers() {
  const params = new URLSearchParams({ page: page.value, page_size: pageSize.value })
  if (searchText.value) params.set('search', searchText.value)
  // 系统角色筛选走原逻辑，RBAC角色筛选在前端过滤
  if (filterRole.value && !filterRole.value.startsWith('rbac:')) {
    params.set('role', filterRole.value)
  }
  const res = await fetch(`${API}/users?${params}`, { headers: headers() })
  const data = await res.json()
  if (data.code === 200) {
    let items = data.data.items
    // RBAC角色筛选
    if (filterRole.value.startsWith('rbac:')) {
      const rbacId = parseInt(filterRole.value.split(':')[1])
      items = items.filter(u => u.roles?.some(r => r.id === rbacId))
    }
    users.value = items
    total.value = data.data.total
    totalPages.value = data.data.total_pages
  }
}

async function loadRoles() {
  const res = await fetch(`${API}/roles`, { headers: headers() })
  const data = await res.json()
  if (data.code === 200) allRoles.value = data.data.items || data.data
}

function changePage(p) {
  if (p < 1 || p > totalPages.value) return
  page.value = p
  loadUsers()
}

function openCreateDialog() {
  isEdit.value = false
  editingId.value = null
  form.value = { name: '', username: '', password: '', role: 'user', role_ids: [] }
  showDialog.value = true
}

function openEditDialog(user) {
  isEdit.value = true
  editingId.value = user.id
  form.value = {
    name: user.name,
    username: user.username,
    password: '',
    role: user.role,
    role_ids: user.roles?.map(r => r.id) || []
  }
  showDialog.value = true
}

function toggleFormRole(roleId) {
  const idx = form.value.role_ids.indexOf(roleId)
  if (idx === -1) form.value.role_ids.push(roleId)
  else form.value.role_ids.splice(idx, 1)
}

// 快速切换角色
function openRoleSwitchDialog(user) {
  roleSwitchUser.value = user
  roleSwitchIds.value = user.roles?.map(r => r.id) || []
  showRoleSwitchDialog.value = true
}

function toggleSwitchRole(roleId) {
  const idx = roleSwitchIds.value.indexOf(roleId)
  if (idx === -1) roleSwitchIds.value.push(roleId)
  else roleSwitchIds.value.splice(idx, 1)
}

async function saveRoleSwitch() {
  await fetch(`${API}/users/${roleSwitchUser.value.id}`, {
    method: 'PUT',
    headers: headers(),
    body: JSON.stringify({ role_ids: roleSwitchIds.value })
  })
  showRoleSwitchDialog.value = false
  await loadUsers()
}

// 角色详情
function openRoleDetail(roleRef) {
  const role = allRoles.value.find(r => r.id === roleRef.id)
  detailRole.value = role || roleRef
  showRoleDetailDialog.value = true
}

// 用户权限详情
function openPermDetail(user) {
  permDetailUser.value = user
  showPermDetailDialog.value = true
}

async function handleSave() {
  if (!form.value.name || !form.value.username) { alert('请填写姓名和账号'); return }
  if (!isEdit.value && !form.value.password) { alert('请填写密码'); return }

  const body = { name: form.value.name, role: form.value.role, role_ids: form.value.role_ids }
  if (isEdit.value) {
    if (form.value.password) body.password = form.value.password
    await fetch(`${API}/users/${editingId.value}`, { method: 'PUT', headers: headers(), body: JSON.stringify(body) })
  } else {
    body.username = form.value.username
    body.password = form.value.password
    await fetch(`${API}/users`, { method: 'POST', headers: headers(), body: JSON.stringify(body) })
  }
  showDialog.value = false
  await loadUsers()
}

async function handleDelete(user) {
  if (!confirm(`确定删除用户 ${user.name} 吗？`)) return
  await fetch(`${API}/users/${user.id}`, { method: 'DELETE', headers: headers() })
  await loadUsers()
}

// 样式工具
function getRoleBadgeClass(role) {
  const level = role.level || 1
  return {
    1: 'bg-surface-container-high text-on-surface-variant',
    2: 'bg-green-100 text-green-700',
    3: 'bg-amber-100 text-amber-700',
    4: 'bg-primary/10 text-primary',
  }[level] || 'bg-surface-container-high text-on-surface-variant'
}

function getLevelBadgeClass(level) {
  return {
    1: 'bg-surface-container-high text-on-surface-variant',
    2: 'bg-green-100 text-green-700',
    3: 'bg-amber-100 text-amber-700',
    4: 'bg-primary/10 text-primary',
  }[level] || 'bg-surface-container-high text-on-surface-variant'
}

function getRoleBgClass(level) {
  return { 1: 'bg-surface-container-high', 2: 'bg-green-100', 3: 'bg-amber-100', 4: 'bg-primary/10' }[level] || 'bg-surface-container-high'
}
function getRoleIconClass(level) {
  return { 1: 'text-on-surface-variant', 2: 'text-green-700', 3: 'text-amber-700', 4: 'text-primary' }[level] || 'text-on-surface-variant'
}
function getRoleIcon(level) {
  return { 1: 'person', 2: 'analytics', 3: 'verified_user', 4: 'admin_panel_settings' }[level] || 'person'
}

onMounted(() => { loadUsers(); loadRoles() })
</script>
