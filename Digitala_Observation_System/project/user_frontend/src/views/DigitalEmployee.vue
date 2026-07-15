<template>
  <div class="flex h-[calc(100vh-140px)] bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
    <!-- Left Sidebar: Employee List -->
    <div class="w-80 border-r border-gray-200 flex flex-col bg-gray-50">
      <div class="p-4 border-b border-gray-200 bg-white">
        <h2 class="text-lg font-bold text-gray-900 flex items-center gap-2">
          <span class="material-symbols-outlined text-blue-600">smart_toy</span>
          数字员工
        </h2>
        <p class="text-xs text-gray-500 mt-1">选择一位数字员工开始对话</p>
      </div>
      <div class="p-3 border-b border-gray-200 bg-white">
        <div class="relative">
          <span class="absolute inset-y-0 left-3 flex items-center text-gray-400">
            <span class="material-symbols-outlined text-[18px]">search</span>
          </span>
          <input v-model="searchKeyword" class="w-full pl-9 pr-4 py-2 border border-gray-200 rounded-lg bg-gray-50 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="搜索数字员工..." />
        </div>
      </div>
      <div class="flex-1 overflow-y-auto custom-scrollbar">
        <div v-for="emp in filteredEmployees" :key="emp.id" @click="selectEmployee(emp)"
          class="flex items-center gap-3 px-4 py-3 cursor-pointer transition-colors border-l-4"
          :class="currentEmployee && currentEmployee.id === emp.id ? 'bg-blue-50 border-blue-600' : 'border-transparent hover:bg-gray-100'">
          <div class="w-11 h-11 rounded-full flex items-center justify-center text-white flex-shrink-0"
            :class="getAvatarClass(emp.id)">
            <span class="material-symbols-outlined">{{ emp.icon || 'smart_toy' }}</span>
          </div>
          <div class="flex-1 min-w-0">
            <div class="flex items-center justify-between">
              <p class="text-sm font-semibold text-gray-900 truncate">{{ emp.name }}</p>
              <span class="w-2 h-2 rounded-full flex-shrink-0" :class="emp.active ? 'bg-green-500' : 'bg-gray-300'"></span>
            </div>
            <p class="text-xs text-gray-500 truncate mt-0.5">
              <span v-if="emp.model_name">{{ emp.model_name }}</span>
              <span v-else class="text-gray-400">未配置模型</span>
            </p>
            <div v-if="emp.skills && emp.skills.length > 0" class="flex flex-wrap gap-1 mt-1">
              <span v-for="skill in emp.skills.slice(0, 1)" :key="skill" class="px-1.5 py-0.5 bg-purple-100 text-purple-700 text-[10px] rounded">{{ skill }}</span>
              <span v-if="emp.skills.length > 1" class="px-1.5 py-0.5 bg-gray-100 text-gray-500 text-[10px] rounded">+{{ emp.skills.length - 1 }}</span>
            </div>
          </div>
        </div>
        <div v-if="employees.length === 0" class="flex flex-col items-center justify-center h-full text-gray-400 py-12">
          <span class="material-symbols-outlined text-[64px] opacity-30">smart_toy</span>
          <p class="text-sm mt-2">暂无数字员工</p>
          <p class="text-xs opacity-70 mt-1">请联系管理员配置</p>
        </div>
      </div>
    </div>

    <!-- Right: Chat Area -->
    <div class="flex-1 flex flex-col">
      <!-- No employee selected -->
      <div v-if="!currentEmployee" class="flex-1 flex flex-col items-center justify-center text-gray-400">
        <span class="material-symbols-outlined text-[96px] opacity-20">forum</span>
        <p class="text-lg font-medium mt-4">请选择一位数字员工</p>
        <p class="text-sm opacity-70 mt-1">从左侧列表选择数字员工开始对话</p>
      </div>

      <!-- Chat with selected employee -->
      <template v-else>
        <!-- Header -->
        <div class="px-6 py-4 border-b border-gray-200 bg-white flex items-center justify-between">
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-full flex items-center justify-center text-white"
              :class="getAvatarClass(currentEmployee.id)">
              <span class="material-symbols-outlined">{{ currentEmployee.icon || 'smart_toy' }}</span>
            </div>
            <div>
              <h3 class="text-base font-bold text-gray-900">{{ currentEmployee.name }}</h3>
              <div class="flex items-center gap-2 text-xs text-gray-500">
                <span class="flex items-center gap-1">
                  <span class="w-1.5 h-1.5 rounded-full" :class="currentEmployee.active ? 'bg-green-500' : 'bg-gray-300'"></span>
                  {{ currentEmployee.active ? '在线' : '离线' }}
                </span>
                <span v-if="currentEmployee.model_name" class="text-gray-400">|</span>
                <span v-if="currentEmployee.model_name">{{ currentEmployee.model_name }}</span>
              </div>
            </div>
          </div>
          <div class="flex items-center gap-2">
            <button v-if="currentEmployee.systemPrompt" @click="showInfo = !showInfo" class="p-2 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors" title="员工信息">
              <span class="material-symbols-outlined text-[20px]">info</span>
            </button>
            <button @click="clearChat" class="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors" title="清空对话">
              <span class="material-symbols-outlined text-[20px]">cleaning_services</span>
            </button>
          </div>
        </div>

        <!-- Info Panel -->
        <div v-if="showInfo" class="px-6 py-3 bg-blue-50 border-b border-blue-200 text-sm text-gray-700">
          <div class="flex items-start gap-2">
            <span class="material-symbols-outlined text-blue-600 text-[18px] mt-0.5">badge</span>
            <div class="flex-1">
              <p class="font-medium text-blue-900 mb-1">{{ currentEmployee.name }} 的设定</p>
              <p class="text-gray-600 whitespace-pre-wrap">{{ currentEmployee.systemPrompt }}</p>
              <div v-if="currentEmployee.skills && currentEmployee.skills.length > 0" class="mt-2 flex flex-wrap gap-1">
                <span class="text-xs text-gray-500">具备技能：</span>
                <span v-for="skill in currentEmployee.skills" :key="skill" class="px-2 py-0.5 bg-purple-100 text-purple-700 text-xs rounded">{{ skill }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Messages -->
        <div ref="messagesContainer" class="flex-1 overflow-y-auto custom-scrollbar p-6 space-y-4 bg-gray-50">
          <!-- Welcome message -->
          <div v-if="messages.length === 0" class="flex flex-col items-center justify-center h-full text-gray-400">
            <div class="w-16 h-16 rounded-full flex items-center justify-center text-white mb-3"
              :class="getAvatarClass(currentEmployee.id)">
              <span class="material-symbols-outlined text-3xl">{{ currentEmployee.icon || 'smart_toy' }}</span>
            </div>
            <p class="text-base font-medium text-gray-600">你好，我是 {{ currentEmployee.name }}</p>
            <p class="text-sm mt-2 text-gray-500 max-w-md text-center leading-relaxed">{{ getIntroduction() }}</p>
          </div>

          <!-- Message list -->
          <div v-for="(msg, idx) in messages" :key="idx" class="flex gap-3" :class="msg.role === 'user' ? 'flex-row-reverse' : ''">
            <div class="w-9 h-9 rounded-full flex items-center justify-center text-white flex-shrink-0"
              :class="msg.role === 'user' ? 'bg-blue-500' : getAvatarClass(currentEmployee.id)">
              <span v-if="msg.role === 'user'" class="material-symbols-outlined text-[18px]">person</span>
              <span v-else class="material-symbols-outlined text-[18px]">{{ currentEmployee.icon || 'smart_toy' }}</span>
            </div>
            <div class="flex flex-col max-w-[75%]" :class="msg.role === 'user' ? 'items-end' : 'items-start'">
              <div class="px-4 py-3 rounded-2xl"
                :class="msg.role === 'user' ? 'bg-blue-600 text-white rounded-tr-sm' : 'bg-white text-gray-800 border border-gray-200 rounded-tl-sm'">
                <div v-if="msg.role === 'assistant' && msg.streaming && !msg.content" class="flex items-center gap-1">
                  <span class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0ms"></span>
                  <span class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 150ms"></span>
                  <span class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 300ms"></span>
                </div>
                <div v-else class="text-sm leading-relaxed whitespace-pre-wrap break-words">{{ msg.content }}</div>
              </div>
              <span class="text-[11px] text-gray-400 mt-1 px-2">{{ formatTime(msg.time) }}</span>
            </div>
          </div>
        </div>

        <!-- Input -->
        <div class="px-6 py-4 border-t border-gray-200 bg-white">
          <div class="flex items-end gap-3">
            <div class="flex-1 relative">
              <textarea v-model="inputMessage" @keydown.enter.exact.prevent="sendMessage()"
                rows="1" ref="inputRef"
                class="w-full px-4 py-3 border border-gray-200 rounded-xl text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent max-h-32"
                placeholder="输入消息，Enter发送，Shift+Enter换行..."
                @input="autoResize"></textarea>
            </div>
            <button @click="sendMessage()" :disabled="!inputMessage.trim() || sending"
              class="px-5 py-3 bg-blue-600 text-white rounded-xl text-sm font-medium hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2">
              <span v-if="sending" class="material-symbols-outlined text-[18px] animate-spin">progress_activity</span>
              <span v-else class="material-symbols-outlined text-[18px]">send</span>
              {{ sending ? '发送中' : '发送' }}
            </button>
          </div>
          <p class="text-xs text-gray-400 mt-2">数字员工基于 {{ currentEmployee.model_name || '默认模型' }}，对话记录保存在本地浏览器</p>
        </div>
      </template>
    </div>

    <!-- Toast -->
    <div v-if="toast.show" class="fixed bottom-xl left-1/2 -translate-x-1/2 z-[200] px-lg py-sm rounded-lg shadow-lg flex items-center gap-sm text-body-md"
      :class="toast.type === 'success' ? 'bg-green-600 text-white' : 'bg-red-600 text-white'">
      <span class="material-symbols-outlined text-[20px]">{{ toast.type === 'success' ? 'check_circle' : 'error' }}</span>
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted } from 'vue'

const API_BASE = 'http://localhost:8001/api/chat'
const token = () => sessionStorage.getItem('user_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

// 聊天记录持久化：每个用户 + 每个员工独立存储
const STORAGE_PREFIX = 'de_chat_history_'

// 从 sessionStorage 获取当前用户ID
function getCurrentUserId() {
  try {
    const userInfo = JSON.parse(sessionStorage.getItem('user_userInfo') || 'null')
    return userInfo?.id || userInfo?.username || 'anonymous'
  } catch {
    return 'anonymous'
  }
}

const getStorageKey = (employeeId) => `${STORAGE_PREFIX}${getCurrentUserId()}_${employeeId}`

function saveMessages(employeeId, msgs) {
  try {
    // 只保存非流式完成的消息（避免保存 streaming 状态）
    const toSave = msgs.filter(m => !m.streaming).map(m => ({
      role: m.role,
      content: m.content,
      time: m.time,
    }))
    localStorage.setItem(getStorageKey(employeeId), JSON.stringify(toSave))
  } catch (e) {
    console.warn('保存聊天记录失败', e)
  }
}

function loadMessages(employeeId) {
  try {
    const raw = localStorage.getItem(getStorageKey(employeeId))
    if (!raw) return []
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed : []
  } catch (e) {
    console.warn('加载聊天记录失败', e)
    return []
  }
}

function clearMessages(employeeId) {
  try {
    localStorage.removeItem(getStorageKey(employeeId))
  } catch (e) {
    console.warn('清除聊天记录失败', e)
  }
}

const employees = ref([])
const searchKeyword = ref('')
const currentEmployee = ref(null)
const messages = ref([])
const inputMessage = ref('')
const sending = ref(false)
const showInfo = ref(false)
const messagesContainer = ref(null)
const inputRef = ref(null)
const toast = ref({ show: false, message: '', type: 'success' })

const avatarClasses = [
  'bg-blue-500', 'bg-purple-500', 'bg-green-500', 'bg-orange-500',
  'bg-pink-500', 'bg-teal-500', 'bg-indigo-500', 'bg-red-500',
]

const filteredEmployees = computed(() => {
  if (!searchKeyword.value) return employees.value
  const kw = searchKeyword.value.toLowerCase()
  return employees.value.filter(e =>
    e.name.toLowerCase().includes(kw) ||
    (e.model_name && e.model_name.toLowerCase().includes(kw)) ||
    (e.skills && e.skills.some(s => s.toLowerCase().includes(kw)))
  )
})

// 根据技能名称生成自我介绍
const skillIntroductions = {
  '毒鸡汤': '我会发送一句毒鸡汤安慰你噢',
  'poison_soup': '我会发送一句毒鸡汤安慰你噢',
  '天气查询': '发送一个地名给我，我会汇报给你这个地点的天气状况哦',
  'weather': '发送一个地名给我，我会汇报给你这个地点的天气状况哦',
  '天气': '发送一个地名给我，我会汇报给你这个地点的天气状况哦',
  'sql_query': '用自然语言问我数据相关的问题，我会帮你查询并返回结果',
  '数据查询': '用自然语言问我数据相关的问题，我会帮你查询并返回结果',
  '新闻摘要': '发送一篇新闻或链接给我，我会为你生成摘要',
  'news_summary': '发送一篇新闻或链接给我，我会为你生成摘要',
  '翻译': '发送需要翻译的文本给我，我会帮你翻译',
  'translate': '发送需要翻译的文本给我，我会帮你翻译',
  '代码生成': '描述你想要的功能，我会帮你生成代码',
  'code_gen': '描述你想要的功能，我会帮你生成代码',
  '情感分析': '发送一段文本给我，我会分析其中的情感倾向',
  'sentiment': '发送一段文本给我，我会分析其中的情感倾向',
}

function getIntroduction() {
  if (!currentEmployee.value) return '有什么可以帮助你的吗？'
  const emp = currentEmployee.value
  const skills = emp.skills || []
  // 优先根据技能匹配介绍
  for (const skill of skills) {
    const key = skill.trim().toLowerCase()
    // 精确匹配
    if (skillIntroductions[skill.trim()]) {
      return skillIntroductions[skill.trim()]
    }
    // 模糊匹配（包含关键词）
    for (const [k, v] of Object.entries(skillIntroductions)) {
      if (key.includes(k.toLowerCase()) || k.toLowerCase().includes(key)) {
        return v
      }
    }
  }
  // 根据员工名字匹配
  const name = emp.name || ''
  for (const [k, v] of Object.entries(skillIntroductions)) {
    if (name.includes(k) || k.includes(name)) {
      return v
    }
  }
  // 默认介绍
  if (skills.length > 0) {
    return `我具备${skills.join('、')}能力，有什么需要帮忙的尽管问我吧`
  }
  return '有什么可以帮助你的吗？'
}

function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  setTimeout(() => { toast.value.show = false }, 2500)
}

function getAvatarClass(id) {
  return avatarClasses[id % avatarClasses.length]
}

async function loadEmployees() {
  try {
    const res = await fetch(`${API_BASE}/digital-employees`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      employees.value = data.data.items || []
    } else {
      showToast(data.message || '加载失败', 'error')
    }
  } catch (e) {
    showToast('加载失败: ' + e.message, 'error')
  }
}

function selectEmployee(emp) {
  if (currentEmployee.value && currentEmployee.value.id === emp.id) return
  currentEmployee.value = emp
  // 加载该员工的历史聊天记录
  messages.value = loadMessages(emp.id)
  showInfo.value = false
  nextTick(() => {
    inputRef.value?.focus()
    scrollToBottom()
  })
}

function clearChat() {
  if (currentEmployee.value) {
    clearMessages(currentEmployee.value.id)
  }
  messages.value = []
}

function formatTime(time) {
  if (!time) return ''
  try {
    const d = new Date(time)
    return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

function autoResize() {
  const el = inputRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, 128) + 'px'
}

async function sendMessage(text) {
  const content = (text || inputMessage.value).trim()
  if (!content || sending.value) return

  // 添加用户消息
  messages.value.push({
    role: 'user',
    content,
    time: new Date().toISOString(),
  })
  // 保存用户消息到本地
  saveMessages(currentEmployee.value.id, messages.value)
  inputMessage.value = ''
  nextTick(() => {
    autoResize()
    scrollToBottom()
  })

  // 添加助手占位消息
  const assistantMsg = ref({
    role: 'assistant',
    content: '',
    streaming: true,
    time: new Date().toISOString(),
  })
  messages.value.push(assistantMsg.value)

  sending.value = true
  try {
    const res = await fetch(`${API_BASE}/digital-employees/chat`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({
        employee_id: currentEmployee.value.id,
        message: content,
      }),
    })

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}))
      throw new Error(errData.detail || `请求失败 (${res.status})`)
    }

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    let fullContent = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const dataStr = line.slice(6).trim()
          if (!dataStr) continue
          try {
            const data = JSON.parse(dataStr)
            if (data.error) {
              fullContent += `\n[错误: ${data.error}]`
              assistantMsg.value.content = fullContent
            } else if (data.content) {
              fullContent += data.content
              assistantMsg.value.content = fullContent
            } else if (data.done) {
              assistantMsg.value.streaming = false
            }
          } catch (e) {
            // ignore parse errors
          }
        }
      }
      nextTick(scrollToBottom)
    }

    assistantMsg.value.streaming = false
    if (!fullContent) {
      assistantMsg.value.content = '[未收到响应内容]'
    }
  } catch (e) {
    assistantMsg.value.content = `[请求失败: ${e.message}]`
    assistantMsg.value.streaming = false
    showToast('对话失败: ' + e.message, 'error')
  } finally {
    sending.value = false
    // 保存助手回复到本地（此时 streaming 已为 false）
    if (currentEmployee.value) {
      saveMessages(currentEmployee.value.id, messages.value)
    }
    nextTick(scrollToBottom)
  }
}

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

onMounted(() => {
  loadEmployees()
})
</script>
