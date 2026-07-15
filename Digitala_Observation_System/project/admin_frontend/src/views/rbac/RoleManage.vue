<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">角色管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">配置系统角色与权限分配，基于RBAC模型实现精细化权限控制。</p>
      </div>
      <button @click="openCreateDialog" class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
        <span class="material-symbols-outlined">add</span>
        新建角色
      </button>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-gutter mb-lg">
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center text-primary">
          <span class="material-symbols-outlined">admin_panel_settings</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">角色总数</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ roles.length }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-green-100 flex items-center justify-center text-green-700">
          <span class="material-symbols-outlined">check_circle</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">系统内置</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ roles.filter(r => r.is_system).length }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-amber-100 flex items-center justify-center text-amber-700">
          <span class="material-symbols-outlined">group</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">总用户数</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ totalUsers }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-blue-100 flex items-center justify-center text-blue-700">
          <span class="material-symbols-outlined">key</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">权限总数</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ allPermissions.length }}</p>
        </div>
      </div>
    </div>

    <!-- 角色卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-gutter mb-lg">
      <div v-for="role in roles" :key="role.id" class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md hover:shadow-md transition-shadow">
        <div class="flex items-center justify-between mb-md">
          <div class="flex items-center gap-sm">
            <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="getRoleBgClass(role.level)">
              <span class="material-symbols-outlined" :class="getRoleIconClass(role.level)">{{ getRoleIcon(role.level) }}</span>
            </div>
            <div>
              <h3 class="text-title-lg text-on-surface">{{ role.name }}</h3>
              <div class="flex items-center gap-sm">
                <span class="text-label-md text-on-surface-variant">{{ role.user_count }} 个用户</span>
                <span class="text-label-md text-on-surface-variant">·</span>
                <span class="text-label-md text-on-surface-variant">{{ role.permissions?.length || 0 }} 项权限</span>
              </div>
            </div>
          </div>
          <div class="flex items-center gap-xs">
            <button @click="openEditDialog(role)" class="p-1 hover:bg-surface-container-low rounded-lg transition-colors" title="编辑">
              <span class="material-symbols-outlined text-on-surface-variant text-[20px]">edit</span>
            </button>
            <button v-if="!role.is_system" @click="handleDelete(role)" class="p-1 hover:bg-error-container/20 rounded-lg transition-colors" title="删除">
              <span class="material-symbols-outlined text-error text-[20px]">delete</span>
            </button>
          </div>
        </div>
        <p class="text-body-md text-on-surface-variant mb-md">{{ role.description || '暂无描述' }}</p>

        <!-- 权限等级进度条 -->
        <div class="mb-md">
          <div class="flex items-center justify-between mb-xs">
            <span class="text-label-md text-on-surface-variant">权限等级</span>
            <span class="text-label-md font-bold" :class="getRoleIconClass(role.level)">L{{ role.level }}</span>
          </div>
          <div class="w-full h-2 bg-surface-container-low rounded-full overflow-hidden">
            <div class="h-full rounded-full transition-all" :class="getLevelBarClass(role.level)" :style="{ width: (role.level * 25) + '%' }"></div>
          </div>
        </div>

        <!-- 权限标签 -->
        <div class="flex flex-wrap gap-xs mb-md">
          <span v-for="perm in role.permissions.slice(0, 5)" :key="perm.id" class="px-sm py-xs bg-surface-container-low rounded-full text-label-md text-on-surface-variant">{{ perm.name }}</span>
          <span v-if="role.permissions?.length > 5" class="px-sm py-xs bg-primary/10 rounded-full text-label-md text-primary">+{{ role.permissions.length - 5 }} 项</span>
          <span v-if="!role.permissions?.length" class="text-label-md text-on-surface-variant">暂无权限</span>
        </div>

        <div class="flex items-center justify-between pt-sm border-t border-outline-variant">
          <code class="text-label-md text-on-surface-variant bg-surface-container-low px-sm py-xs rounded">{{ role.code }}</code>
          <span v-if="role.is_system" class="flex items-center gap-xs text-label-md text-primary">
            <span class="material-symbols-outlined text-[14px]">verified</span>
            系统内置
          </span>
        </div>
      </div>
    </div>

    <!-- 权限矩阵 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden mb-lg">
      <div class="p-md border-b border-outline-variant flex items-center justify-between">
        <div class="flex items-center gap-sm">
          <span class="material-symbols-outlined text-primary">grid_on</span>
          <h3 class="text-title-lg text-on-surface">权限矩阵</h3>
        </div>
        <span class="text-label-md text-on-surface-variant">展示各角色在各功能模块的权限覆盖情况</span>
      </div>
      <div class="overflow-x-auto custom-scrollbar">
        <table class="w-full text-left border-collapse">
          <thead class="bg-surface-container-low">
            <tr>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant min-w-[140px]">功能模块</th>
              <th v-for="role in roles" :key="role.id" class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-center min-w-[100px]">
                <div class="flex flex-col items-center">
                  <span class="material-symbols-outlined text-[18px] mb-xs" :class="getRoleIconClass(role.level)">{{ getRoleIcon(role.level) }}</span>
                  {{ role.name }}
                </div>
              </th>
            </tr>
          </thead>
          <tbody class="divide-y divide-outline-variant">
            <tr v-for="menu in permissionMenus" :key="menu" class="hover:bg-surface-container-low transition-colors">
              <td class="px-lg py-md text-body-md font-medium text-on-surface">
                <div class="flex items-center gap-sm">
                  <span class="material-symbols-outlined text-primary text-[18px]">{{ getMenuIcon(menu) }}</span>
                  {{ menu }}
                </div>
              </td>
              <td v-for="role in roles" :key="role.id" class="px-lg py-md text-center">
                <span class="material-symbols-outlined text-[20px]" :class="hasMenuPermission(role, menu) ? 'text-green-600' : 'text-outline-variant'">
                  {{ hasMenuPermission(role, menu) ? 'check_circle' : 'cancel' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 新增/编辑弹窗 -->
    <div v-if="showDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showDialog = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[640px] p-xl max-h-[90vh] overflow-y-auto">
        <h3 class="text-headline-sm text-on-surface mb-lg">{{ isEdit ? '编辑角色' : '新建角色' }}</h3>
        <div class="space-y-md">
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">角色名称 <span class="text-error">*</span></label>
            <input v-model="form.name" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="如：数据分析师" />
          </div>
          <div v-if="!isEdit">
            <label class="block text-label-md text-on-surface-variant mb-xs">角色编码 <span class="text-error">*</span></label>
            <input v-model="form.code" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="如：analyst（英文，用于系统标识）" />
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">描述</label>
            <textarea v-model="form.description" rows="2" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary resize-none" placeholder="描述该角色的职责和适用场景"></textarea>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">权限等级</label>
            <div class="grid grid-cols-4 gap-sm">
              <button v-for="lv in [1,2,3,4]" :key="lv" @click="form.level = lv" class="px-sm py-sm rounded-lg border text-label-md transition-all" :class="form.level === lv ? 'bg-primary text-on-primary border-primary' : 'border-outline-variant text-on-surface-variant hover:border-primary'">
                L{{ lv }}
              </button>
            </div>
            <p class="text-label-md text-on-surface-variant mt-xs">L1基础 → L2标准 → L3高级 → L4最高</p>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">分配权限</label>
            <p class="text-label-md text-on-surface-variant mb-sm">勾选该角色可使用的功能权限：</p>
            <div v-for="menu in permissionsByMenu" :key="menu.name" class="mb-md border border-outline-variant rounded-lg overflow-hidden">
              <div class="flex items-center gap-sm px-md py-sm bg-surface-container-low cursor-pointer" @click="togglePermGroup(menu.name)">
                <span class="material-symbols-outlined text-primary text-[18px]">{{ getMenuIcon(menu.name) }}</span>
                <span class="text-title-md text-on-surface flex-1">{{ menu.name }}</span>
                <span class="text-label-md text-on-surface-variant">{{ getMenuSelectedCount(menu) }}/{{ menu.items.length }}</span>
                <span class="material-symbols-outlined text-[18px] text-on-surface-variant transition-transform" :class="expandedPermGroups[menu.name] ? 'rotate-90' : ''">chevron_right</span>
              </div>
              <div v-show="expandedPermGroups[menu.name]" class="p-md space-y-sm">
                <label v-for="perm in menu.items" :key="perm.id" class="flex items-start gap-sm cursor-pointer p-sm rounded-lg hover:bg-surface-container-low transition-colors">
                  <input type="checkbox" :value="perm.id" v-model="form.permission_ids" class="rounded mt-xs" />
                  <div>
                    <span class="text-body-md text-on-surface">{{ perm.name }}</span>
                    <p v-if="perm.description" class="text-label-md text-on-surface-variant mt-xs">{{ perm.description }}</p>
                  </div>
                </label>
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
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'

const API = 'http://localhost:8001/api/admin/rbac'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const roles = ref([])
const allPermissions = ref([])
const showDialog = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const form = ref({ name: '', code: '', description: '', level: 1, permission_ids: [] })
const expandedPermGroups = reactive({})

const totalUsers = computed(() => roles.value.reduce((sum, r) => sum + (r.user_count || 0), 0))

const permissionsByMenu = computed(() => {
  const map = {}
  for (const p of allPermissions.value) {
    if (!map[p.menu]) map[p.menu] = { name: p.menu, items: [] }
    map[p.menu].items.push(p)
  }
  return Object.values(map)
})

const permissionMenus = computed(() => {
  const menus = new Set()
  for (const p of allPermissions.value) menus.add(p.menu)
  return [...menus]
})

function hasMenuPermission(role, menu) {
  return role.permissions?.some(p => p.menu === menu)
}

function getMenuSelectedCount(menu) {
  return menu.items.filter(p => form.value.permission_ids.includes(p.id)).length
}

function togglePermGroup(name) {
  expandedPermGroups[name] = !expandedPermGroups[name]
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
function getLevelBarClass(level) {
  return { 1: 'bg-on-surface-variant', 2: 'bg-green-500', 3: 'bg-amber-500', 4: 'bg-primary' }[level] || 'bg-on-surface-variant'
}
function getMenuIcon(menu) {
  return {
    '用户管理': 'person', '角色管理': 'admin_panel_settings', '权限管理': 'key',
    '数据源管理': 'database', '任务管理': 'assignment', 'AI清洗': 'auto_fix_high',
    '数据仓库': 'storage', '智能问数': 'quiz', '数字员工': 'smart_toy',
    '内容审核': 'policy', '可视化大屏': 'dashboard'
  }[menu] || 'folder'
}

async function loadRoles() {
  const res = await fetch(`${API}/roles`, { headers: headers() })
  const data = await res.json()
  if (data.code === 200) roles.value = data.data.items || data.data
}

async function loadPermissions() {
  const res = await fetch(`${API}/permissions`, { headers: headers() })
  const data = await res.json()
  if (data.code === 200) allPermissions.value = data.data.items || data.data
}

function openCreateDialog() {
  isEdit.value = false
  editingId.value = null
  form.value = { name: '', code: '', description: '', level: 1, permission_ids: [] }
  // 展开所有权限分组
  for (const m of permissionMenus.value) expandedPermGroups[m] = true
  showDialog.value = true
}

function openEditDialog(role) {
  isEdit.value = true
  editingId.value = role.id
  form.value = {
    name: role.name,
    code: role.code,
    description: role.description || '',
    level: role.level,
    permission_ids: role.permissions?.map(p => p.id) || []
  }
  for (const m of permissionMenus.value) expandedPermGroups[m] = true
  showDialog.value = true
}

async function handleSave() {
  if (!form.value.name) { alert('请填写角色名称'); return }
  if (!isEdit.value && !form.value.code) { alert('请填写角色编码'); return }
  const body = { name: form.value.name, description: form.value.description, level: form.value.level, permission_ids: form.value.permission_ids }
  if (isEdit.value) {
    await fetch(`${API}/roles/${editingId.value}`, { method: 'PUT', headers: headers(), body: JSON.stringify(body) })
  } else {
    body.code = form.value.code
    await fetch(`${API}/roles`, { method: 'POST', headers: headers(), body: JSON.stringify(body) })
  }
  showDialog.value = false
  await loadRoles()
}

async function handleDelete(role) {
  if (!confirm(`确定删除角色「${role.name}」吗？删除后已分配该角色的用户将失去对应权限。`)) return
  const res = await fetch(`${API}/roles/${role.id}`, { method: 'DELETE', headers: headers() })
  const data = await res.json()
  if (data.code !== 200) alert(data.detail || data.message || '删除失败')
  await loadRoles()
}

onMounted(() => { loadRoles(); loadPermissions() })
</script>
