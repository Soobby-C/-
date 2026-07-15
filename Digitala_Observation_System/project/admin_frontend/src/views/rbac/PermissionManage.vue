<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">权限管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">管理系统权限项，按菜单模块分组展示，每个权限标注功能说明与关联角色。</p>
      </div>
      <button @click="openCreateDialog" class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
        <span class="material-symbols-outlined">add</span>
        新增权限
      </button>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-gutter mb-lg">
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center text-primary">
          <span class="material-symbols-outlined">key</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">权限总数</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ allPermissions.length }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-green-100 flex items-center justify-center text-green-700">
          <span class="material-symbols-outlined">folder</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">功能模块</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ permissionsByMenu.length }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-amber-100 flex items-center justify-center text-amber-700">
          <span class="material-symbols-outlined">visibility</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">查看类</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ allPermissions.filter(p => p.code.includes(':list') || p.code.includes(':view')).length }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-blue-100 flex items-center justify-center text-blue-700">
          <span class="material-symbols-outlined">edit</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">操作类</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ allPermissions.filter(p => !p.code.includes(':list') && !p.code.includes(':view')).length }}</p>
        </div>
      </div>
    </div>

    <!-- 按菜单分组展示 -->
    <div v-for="menu in permissionsByMenu" :key="menu.name" class="mb-lg">
      <!-- 菜单标题栏 -->
      <div class="flex items-center gap-sm mb-md">
        <div class="w-8 h-8 rounded-lg flex items-center justify-center" :class="getMenuBgClass(menu.name)">
          <span class="material-symbols-outlined text-[18px]" :class="getMenuTextClass(menu.name)">{{ getMenuIcon(menu.name) }}</span>
        </div>
        <h3 class="text-title-lg text-on-surface font-bold">{{ menu.name }}</h3>
        <span class="px-sm py-xs bg-surface-container-low rounded-full text-label-md text-on-surface-variant">{{ menu.items.length }} 个权限</span>
        <span class="text-label-md text-on-surface-variant ml-auto">{{ getMenuDescription(menu.name) }}</span>
      </div>

      <!-- 权限表格 -->
      <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
        <table class="w-full text-left border-collapse table-fixed">
          <colgroup>
            <col class="w-[22%]" />
            <col class="w-[18%]" />
            <col class="w-[10%]" />
            <col class="w-[28%]" />
            <col class="w-[12%]" />
            <col class="w-[10%]" />
          </colgroup>
          <thead class="bg-surface-container-low">
            <tr>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">权限名称</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">编码</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-center">类型</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">功能说明</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-center">关联角色</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-center">操作</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-outline-variant">
            <tr v-for="perm in menu.items" :key="perm.id" class="hover:bg-surface-container-low transition-colors group">
              <td class="px-lg py-md align-middle">
                <div class="flex items-center gap-sm">
                  <span class="material-symbols-outlined text-[18px] flex-shrink-0" :class="getPermTypeColor(perm.code)">{{ getPermIcon(perm.code) }}</span>
                  <span class="text-body-lg font-medium text-on-surface truncate">{{ perm.name }}</span>
                </div>
              </td>
              <td class="px-lg py-md align-middle">
                <code class="px-sm py-xs bg-surface-container-low rounded text-label-md text-on-surface-variant font-mono break-all">{{ perm.code }}</code>
              </td>
              <td class="px-lg py-md align-middle text-center">
                <span class="inline-block px-sm py-xs rounded-full text-label-md whitespace-nowrap" :class="getPermTypeBadge(perm.code)">{{ getPermTypeLabel(perm.code) }}</span>
              </td>
              <td class="px-lg py-md align-middle text-body-md text-on-surface-variant">
                <div class="truncate" :title="perm.description || '-'">{{ perm.description || '-' }}</div>
              </td>
              <td class="px-lg py-md align-middle text-center">
                <span class="inline-flex items-center gap-xs px-sm py-xs bg-surface-container-low rounded-full text-label-md text-on-surface-variant whitespace-nowrap">
                  <span class="material-symbols-outlined text-[14px]">admin_panel_settings</span>
                  {{ perm.role_count || 0 }}
                </span>
              </td>
              <td class="px-lg py-md align-middle text-center">
                <div class="flex items-center justify-center gap-sm opacity-60 group-hover:opacity-100 transition-opacity">
                  <button @click="openEditDialog(perm)" class="p-1 hover:text-primary transition-colors" title="编辑"><span class="material-symbols-outlined">edit</span></button>
                  <button @click="handleDelete(perm)" class="p-1 hover:text-error transition-colors" title="删除"><span class="material-symbols-outlined">delete</span></button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="!permissionsByMenu.length" class="text-center py-xl text-on-surface-variant">暂无权限数据</div>

    <!-- 新增/编辑弹窗 -->
    <div v-if="showDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showDialog = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[520px] p-xl">
        <h3 class="text-headline-sm text-on-surface mb-lg">{{ isEdit ? '编辑权限' : '新增权限' }}</h3>
        <div class="space-y-md">
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">权限名称 <span class="text-error">*</span></label>
            <input v-model="form.name" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="如：查看用户列表" />
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">权限编码 <span class="text-error">*</span></label>
            <input v-model="form.code" :disabled="isEdit" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary disabled:opacity-50" placeholder="如：user:list（模块:操作）" />
            <p class="text-label-md text-on-surface-variant mt-xs">编码格式：模块:操作，如 user:list、role:create</p>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">所属菜单</label>
            <select v-model="form.menu" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary">
              <option v-for="m in menuOptions" :key="m" :value="m">{{ m }}</option>
            </select>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">权限说明</label>
            <textarea v-model="form.description" rows="3" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary resize-none" placeholder="描述该权限可以做什么，用户拥有该权限后能执行什么操作"></textarea>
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
import { ref, computed, onMounted } from 'vue'

const API = 'http://localhost:8001/api/admin/rbac'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const allPermissions = ref([])
const showDialog = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const form = ref({ name: '', code: '', menu: '用户管理', description: '' })

const menuOptions = [
  '用户管理', '角色管理', '权限管理', '数据源管理', '任务管理',
  'AI清洗', '数据仓库', '智能问数', '数字员工', '内容审核', '可视化大屏'
]

const permissionsByMenu = computed(() => {
  const map = {}
  for (const p of allPermissions.value) {
    if (!map[p.menu]) map[p.menu] = { name: p.menu, items: [] }
    map[p.menu].items.push(p)
  }
  return Object.values(map)
})

// 菜单功能说明
function getMenuDescription(menu) {
  const desc = {
    '用户管理': '管理系统用户账号、角色分配与身份认证',
    '角色管理': '配置系统角色、权限等级与权限分配',
    '权限管理': '管理系统权限项与权限编码',
    '数据源管理': '接入、配置和管理外部数据源连接',
    '任务管理': '创建、分配和跟踪数据处理任务',
    'AI清洗': '使用AI智能清洗和转换数据',
    '数据仓库': '管理数据仓库的表结构与数据存储',
    '智能问数': '通过自然语言查询数据',
    '数字员工': '配置和管理AI数字员工',
    '内容审核': '审核用户提交的内容合规性',
    '可视化大屏': '创建和管理数据可视化大屏',
  }
  return desc[menu] || ''
}

function getMenuIcon(menu) {
  return {
    '用户管理': 'person', '角色管理': 'admin_panel_settings', '权限管理': 'key',
    '数据源管理': 'database', '任务管理': 'assignment', 'AI清洗': 'auto_fix_high',
    '数据仓库': 'storage', '智能问数': 'quiz', '数字员工': 'smart_toy',
    '内容审核': 'policy', '可视化大屏': 'dashboard'
  }[menu] || 'folder'
}

function getMenuBgClass(menu) {
  return {
    '用户管理': 'bg-blue-100', '角色管理': 'bg-purple-100', '权限管理': 'bg-amber-100',
    '数据源管理': 'bg-green-100', '任务管理': 'bg-indigo-100', 'AI清洗': 'bg-pink-100',
    '数据仓库': 'bg-teal-100', '智能问数': 'bg-cyan-100', '数字员工': 'bg-orange-100',
    '内容审核': 'bg-red-100', '可视化大屏': 'bg-violet-100'
  }[menu] || 'bg-gray-100'
}

function getMenuTextClass(menu) {
  return {
    '用户管理': 'text-blue-700', '角色管理': 'text-purple-700', '权限管理': 'text-amber-700',
    '数据源管理': 'text-green-700', '任务管理': 'text-indigo-700', 'AI清洗': 'text-pink-700',
    '数据仓库': 'text-teal-700', '智能问数': 'text-cyan-700', '数字员工': 'text-orange-700',
    '内容审核': 'text-red-700', '可视化大屏': 'text-violet-700'
  }[menu] || 'text-gray-700'
}

function getPermIcon(code) {
  if (code.includes(':list') || code.includes(':view')) return 'visibility'
  if (code.includes(':create')) return 'add_circle'
  if (code.includes(':edit') || code.includes(':manage')) return 'edit'
  if (code.includes(':delete')) return 'delete'
  if (code.includes(':review') || code.includes(':use') || code.includes(':execute') || code.includes(':access')) return 'check_circle'
  return 'circle'
}

function getPermTypeLabel(code) {
  if (code.includes(':list') || code.includes(':view')) return '查看'
  if (code.includes(':create')) return '新增'
  if (code.includes(':edit') || code.includes(':manage')) return '编辑'
  if (code.includes(':delete')) return '删除'
  if (code.includes(':review')) return '审核'
  if (code.includes(':use') || code.includes(':execute') || code.includes(':access')) return '使用'
  return '其他'
}

function getPermTypeBadge(code) {
  if (code.includes(':list') || code.includes(':view')) return 'bg-blue-100 text-blue-700'
  if (code.includes(':create')) return 'bg-green-100 text-green-700'
  if (code.includes(':edit') || code.includes(':manage')) return 'bg-amber-100 text-amber-700'
  if (code.includes(':delete')) return 'bg-red-100 text-red-700'
  if (code.includes(':review')) return 'bg-purple-100 text-purple-700'
  if (code.includes(':use') || code.includes(':execute') || code.includes(':access')) return 'bg-teal-100 text-teal-700'
  return 'bg-gray-100 text-gray-700'
}

function getPermTypeColor(code) {
  if (code.includes(':list') || code.includes(':view')) return 'text-blue-600'
  if (code.includes(':create')) return 'text-green-600'
  if (code.includes(':edit') || code.includes(':manage')) return 'text-amber-600'
  if (code.includes(':delete')) return 'text-red-600'
  if (code.includes(':review')) return 'text-purple-600'
  return 'text-on-surface-variant'
}

async function loadPermissions() {
  const res = await fetch(`${API}/permissions`, { headers: headers() })
  const data = await res.json()
  if (data.code === 200) allPermissions.value = data.data.items || data.data
}

function openCreateDialog() {
  isEdit.value = false
  editingId.value = null
  form.value = { name: '', code: '', menu: '用户管理', description: '' }
  showDialog.value = true
}

function openEditDialog(perm) {
  isEdit.value = true
  editingId.value = perm.id
  form.value = { name: perm.name, code: perm.code, menu: perm.menu, description: perm.description || '' }
  showDialog.value = true
}

async function handleSave() {
  if (!form.value.name || !form.value.code) { alert('请填写权限名称和编码'); return }
  const body = { name: form.value.name, code: form.value.code, menu: form.value.menu, description: form.value.description }
  if (isEdit.value) {
    await fetch(`${API}/permissions/${editingId.value}`, { method: 'PUT', headers: headers(), body: JSON.stringify(body) })
  } else {
    await fetch(`${API}/permissions`, { method: 'POST', headers: headers(), body: JSON.stringify(body) })
  }
  showDialog.value = false
  await loadPermissions()
}

async function handleDelete(perm) {
  if (!confirm(`确定删除权限「${perm.name}」吗？删除后关联的 ${perm.role_count || 0} 个角色将失去该权限。`)) return
  await fetch(`${API}/permissions/${perm.id}`, { method: 'DELETE', headers: headers() })
  await loadPermissions()
}

onMounted(() => loadPermissions())
</script>
