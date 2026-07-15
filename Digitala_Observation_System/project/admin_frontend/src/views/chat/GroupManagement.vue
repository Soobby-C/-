<template>
  <div class="space-y-4">
    <!-- 页面标题 -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-headline-md font-bold text-on-surface">群管理</h1>
        <p class="text-body-sm text-on-surface-variant mt-1">管理所有聊天群组，支持解散、管控、封禁、查看成员、发系统公告</p>
      </div>
      <button @click="loadData" class="px-4 py-2 bg-primary-container text-on-primary-container rounded-lg hover:opacity-80 transition flex items-center gap-2">
        <span class="material-symbols-outlined text-[20px]">refresh</span>
        刷新
      </button>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-2 md:grid-cols-5 gap-3">
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">总群数</p>
        <p class="text-headline-md font-bold text-on-surface mt-1">{{ stats.total || 0 }}</p>
      </div>
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">正常</p>
        <p class="text-headline-md font-bold text-green-600 mt-1">{{ stats.active || 0 }}</p>
      </div>
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">管控中</p>
        <p class="text-headline-md font-bold text-orange-600 mt-1">{{ stats.restricted || 0 }}</p>
      </div>
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">已封禁</p>
        <p class="text-headline-md font-bold text-red-600 mt-1">{{ stats.banned || 0 }}</p>
      </div>
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">已解散</p>
        <p class="text-headline-md font-bold text-gray-500 mt-1">{{ stats.dissolved || 0 }}</p>
      </div>
    </div>

    <!-- 筛选 -->
    <div class="bg-surface-container-low p-4 rounded-xl flex flex-wrap items-center gap-3">
      <input v-model="filters.keyword" placeholder="搜索群名称" class="px-3 py-2 border border-outline-variant rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary w-64" @keyup.enter="loadData" />
      <select v-model="filters.status" class="px-3 py-2 border border-outline-variant rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary">
        <option value="">全部状态</option>
        <option value="active">正常</option>
        <option value="restricted">管控中</option>
        <option value="banned">已封禁</option>
        <option value="dissolved">已解散</option>
      </select>
      <button @click="loadData" class="px-4 py-2 bg-primary text-white rounded-lg text-sm hover:opacity-90">查询</button>
      <button @click="resetFilters" class="px-4 py-2 border border-outline-variant rounded-lg text-sm hover:bg-surface-container">重置</button>
    </div>

    <!-- 群组列表 -->
    <div class="bg-surface-container-low rounded-xl overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-surface-container">
            <tr class="text-left text-label-md text-on-surface-variant">
              <th class="px-4 py-3">群名称</th>
              <th class="px-4 py-3">状态</th>
              <th class="px-4 py-3">成员数</th>
              <th class="px-4 py-3">消息数</th>
              <th class="px-4 py-3">创建者</th>
              <th class="px-4 py-3">创建时间</th>
              <th class="px-4 py-3 text-right">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="g in groups" :key="g.id" class="border-t border-outline-variant hover:bg-surface-container/50">
              <td class="px-4 py-3">
                <div class="font-medium text-on-surface">{{ g.name || '未命名' }}</div>
                <div class="text-xs text-on-surface-variant mt-1 line-clamp-1">{{ g.description || '无描述' }}</div>
              </td>
              <td class="px-4 py-3">
                <span :class="statusBadgeClass(g.status)" class="px-2 py-1 rounded text-xs font-medium">{{ statusLabel(g.status) }}</span>
                <div v-if="g.ban_reason" class="text-xs text-red-500 mt-1">{{ g.ban_reason }}</div>
              </td>
              <td class="px-4 py-3 text-on-surface">{{ g.member_count }}</td>
              <td class="px-4 py-3 text-on-surface">{{ g.message_count }}</td>
              <td class="px-4 py-3 text-on-surface-variant">{{ g.creator_name }}</td>
              <td class="px-4 py-3 text-on-surface-variant text-sm">{{ g.created_at }}</td>
              <td class="px-4 py-3 text-right space-x-1">
                <button @click="viewMembers(g)" class="px-2 py-1 text-xs bg-blue-50 text-blue-600 rounded hover:bg-blue-100">成员</button>
                <button @click="openAnnouncement(g)" class="px-2 py-1 text-xs bg-purple-50 text-purple-600 rounded hover:bg-purple-100">公告</button>
                <button v-if="g.status !== 'restricted'" @click="updateStatus(g, 'restricted')" class="px-2 py-1 text-xs bg-orange-50 text-orange-600 rounded hover:bg-orange-100">管控</button>
                <button v-if="g.status !== 'banned'" @click="updateStatus(g, 'banned')" class="px-2 py-1 text-xs bg-red-50 text-red-600 rounded hover:bg-red-100">封禁</button>
                <button v-if="g.status !== 'active'" @click="updateStatus(g, 'active')" class="px-2 py-1 text-xs bg-green-50 text-green-600 rounded hover:bg-green-100">恢复</button>
                <button v-if="g.status !== 'dissolved'" @click="dissolve(g)" class="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded hover:bg-gray-200">解散</button>
              </td>
            </tr>
            <tr v-if="!groups.length">
              <td colspan="7" class="px-4 py-12 text-center text-on-surface-variant">暂无群组数据</td>
            </tr>
          </tbody>
        </table>
      </div>
      <!-- 分页 -->
      <div class="flex items-center justify-between px-4 py-3 border-t border-outline-variant">
        <span class="text-sm text-on-surface-variant">共 {{ total }} 条</span>
        <div class="flex gap-2">
          <button :disabled="page <= 1" @click="page--; loadData()" class="px-3 py-1 border border-outline-variant rounded text-sm disabled:opacity-50">上一页</button>
          <span class="px-3 py-1 text-sm">{{ page }} / {{ Math.ceil(total / pageSize) || 1 }}</span>
          <button :disabled="page * pageSize >= total" @click="page++; loadData()" class="px-3 py-1 border border-outline-variant rounded text-sm disabled:opacity-50">下一页</button>
        </div>
      </div>
    </div>

    <!-- 成员弹窗 -->
    <div v-if="memberModal.visible" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="memberModal.visible = false">
      <div class="bg-surface rounded-xl w-[600px] max-h-[80vh] overflow-hidden flex flex-col">
        <div class="px-5 py-4 border-b border-outline-variant flex items-center justify-between">
          <h3 class="text-title-md font-bold">群成员 - {{ memberModal.groupName }}</h3>
          <button @click="memberModal.visible = false" class="text-on-surface-variant hover:text-on-surface">
            <span class="material-symbols-outlined">close</span>
          </button>
        </div>
        <div class="flex-1 overflow-y-auto p-4">
          <table class="w-full text-sm">
            <thead class="text-on-surface-variant text-left">
              <tr>
                <th class="py-2">用户</th>
                <th class="py-2">用户名</th>
                <th class="py-2">角色</th>
                <th class="py-2">类型</th>
                <th class="py-2">加入时间</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="m in memberModal.members" :key="m.id" class="border-t border-outline-variant">
                <td class="py-2">{{ m.name }}</td>
                <td class="py-2 text-on-surface-variant">{{ m.username }}</td>
                <td class="py-2">
                  <span :class="roleBadgeClass(m.role)" class="px-2 py-0.5 rounded text-xs">{{ roleLabel(m.role) }}</span>
                </td>
                <td class="py-2">
                  <span v-if="m.is_digital_employee" class="text-purple-600 text-xs">数字员工</span>
                  <span v-else class="text-blue-600 text-xs">真人</span>
                </td>
                <td class="py-2 text-on-surface-variant text-xs">{{ m.joined_at }}</td>
              </tr>
              <tr v-if="!memberModal.members.length">
                <td colspan="5" class="py-8 text-center text-on-surface-variant">暂无成员</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 公告弹窗 -->
    <div v-if="announcementModal.visible" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="announcementModal.visible = false">
      <div class="bg-surface rounded-xl w-[500px] overflow-hidden">
        <div class="px-5 py-4 border-b border-outline-variant flex items-center justify-between">
          <h3 class="text-title-md font-bold">发布系统群公告</h3>
          <button @click="announcementModal.visible = false" class="text-on-surface-variant hover:text-on-surface">
            <span class="material-symbols-outlined">close</span>
          </button>
        </div>
        <div class="p-5 space-y-3">
          <p class="text-sm text-on-surface-variant">群组：<b class="text-on-surface">{{ announcementModal.groupName }}</b></p>
          <div v-if="announcementModal.currentAnnouncement" class="p-3 bg-surface-container-low rounded-lg text-sm">
            <p class="text-on-surface-variant text-xs mb-1">当前公告：</p>
            <p class="text-on-surface">{{ announcementModal.currentAnnouncement }}</p>
          </div>
          <textarea v-model="announcementModal.content" rows="4" placeholder="请输入群公告内容..." class="w-full px-3 py-2 border border-outline-variant rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary resize-none"></textarea>
          <div class="flex justify-end gap-2">
            <button @click="announcementModal.visible = false" class="px-4 py-2 border border-outline-variant rounded-lg text-sm">取消</button>
            <button @click="publishAnnouncement" :disabled="!announcementModal.content.trim()" class="px-4 py-2 bg-primary text-white rounded-lg text-sm disabled:opacity-50">发布</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'

const API_BASE = 'http://localhost:8001'

const groups = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const stats = ref({})
const filters = reactive({ keyword: '', status: '' })

const memberModal = reactive({ visible: false, groupId: null, groupName: '', members: [] })
const announcementModal = reactive({ visible: false, groupId: null, groupName: '', content: '', currentAnnouncement: '' })

function getToken() {
  return sessionStorage.getItem('admin_token')
}

async function loadData() {
  const token = getToken()
  const params = new URLSearchParams({ page: page.value, page_size: pageSize.value })
  if (filters.keyword) params.set('keyword', filters.keyword)
  if (filters.status) params.set('status', filters.status)

  const res = await fetch(`${API_BASE}/api/admin/chat/groups?${params}`, {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    groups.value = data.data.items
    total.value = data.data.total
  }
  loadStats()
}

async function loadStats() {
  const token = getToken()
  const res = await fetch(`${API_BASE}/api/admin/chat/groups/stats/overview`, {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await res.json()
  if (data.code === 200) stats.value = data.data
}

function resetFilters() {
  filters.keyword = ''
  filters.status = ''
  page.value = 1
  loadData()
}

async function viewMembers(g) {
  const token = getToken()
  const res = await fetch(`${API_BASE}/api/admin/chat/groups/${g.id}/members`, {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    memberModal.members = data.data.items
    memberModal.groupId = g.id
    memberModal.groupName = g.name
    memberModal.visible = true
  }
}

function openAnnouncement(g) {
  announcementModal.groupId = g.id
  announcementModal.groupName = g.name
  announcementModal.content = ''
  announcementModal.currentAnnouncement = g.announcement || ''
  announcementModal.visible = true
}

async function publishAnnouncement() {
  const token = getToken()
  const res = await fetch(`${API_BASE}/api/admin/chat/groups/${announcementModal.groupId}/announcement`, {
    method: 'POST',
    headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ content: announcementModal.content.trim() })
  })
  const data = await res.json()
  if (data.code === 200) {
    alert('公告已发布')
    announcementModal.visible = false
    loadData()
  } else {
    alert(data.message || '发布失败')
  }
}

async function updateStatus(g, newStatus) {
  if (!confirm(`确认将群「${g.name}」状态改为「${statusLabel(newStatus)}」？`)) return
  const token = getToken()
  const body = { status: newStatus }
  if (newStatus === 'banned' || newStatus === 'restricted') {
    const reason = prompt('请输入原因（可选）：')
    if (reason) body.ban_reason = reason
  }
  const res = await fetch(`${API_BASE}/api/admin/chat/groups/${g.id}/status`, {
    method: 'PUT',
    headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  })
  const data = await res.json()
  if (data.code === 200) {
    loadData()
  } else {
    alert(data.message || '操作失败')
  }
}

async function dissolve(g) {
  if (!confirm(`确认解散群「${g.name}」？解散后群组将不可访问！`)) return
  const token = getToken()
  const res = await fetch(`${API_BASE}/api/admin/chat/groups/${g.id}`, {
    method: 'DELETE',
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    loadData()
  } else {
    alert(data.message || '操作失败')
  }
}

function statusLabel(s) {
  return { active: '正常', restricted: '管控中', banned: '已封禁', dissolved: '已解散' }[s] || s
}
function statusBadgeClass(s) {
  return {
    active: 'bg-green-100 text-green-700',
    restricted: 'bg-orange-100 text-orange-700',
    banned: 'bg-red-100 text-red-700',
    dissolved: 'bg-gray-200 text-gray-600',
  }[s] || 'bg-gray-100 text-gray-600'
}
function roleLabel(r) {
  return { owner: '群主', admin: '管理员', member: '成员' }[r] || r
}
function roleBadgeClass(r) {
  return {
    owner: 'bg-yellow-100 text-yellow-700',
    admin: 'bg-blue-100 text-blue-700',
    member: 'bg-gray-100 text-gray-600',
  }[r] || 'bg-gray-100 text-gray-600'
}

onMounted(loadData)
</script>
