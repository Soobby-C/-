<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">模型中心</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">查看可用的AI模型，选择模型进行对话体验</p>
      </div>
    </div>

    <!-- 默认模型提示 -->
    <div v-if="defaultModel" class="mb-lg p-md bg-primary/5 border border-primary/20 rounded-xl flex items-center gap-md">
      <div class="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center text-primary">
        <span class="material-symbols-outlined">star</span>
      </div>
      <div>
        <p class="text-title-md text-on-surface">当前默认模型：<b class="text-primary">{{ defaultModel.name }}</b></p>
        <p class="text-label-md text-on-surface-variant">{{ defaultModel.description || defaultModel.model_id }}</p>
      </div>
    </div>

    <!-- 模型卡片列表 -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-gutter mb-lg">
      <div v-for="model in models" :key="model.id"
        class="bg-white rounded-xl border shadow-sm p-md hover:shadow-md transition-all cursor-pointer"
        :class="model.is_default ? 'border-primary ring-1 ring-primary/20' : 'border-outline-variant'"
        @click="openChatDialog(model)">
        <!-- 头部 -->
        <div class="flex items-center gap-sm mb-md">
          <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="getProviderBgClass(model.provider)">
            <span class="material-symbols-outlined" :class="getProviderTextClass(model.provider)">{{ getProviderIcon(model.provider) }}</span>
          </div>
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-xs">
              <h3 class="text-title-lg text-on-surface truncate">{{ model.name }}</h3>
              <span v-if="model.is_default" class="px-xs py-[2px] bg-primary/10 text-primary rounded text-[10px] font-bold shrink-0">默认</span>
            </div>
            <p class="text-label-md text-on-surface-variant">{{ model.model_id }}</p>
          </div>
        </div>

        <!-- 参数 -->
        <div class="flex items-center gap-md mb-md text-label-md text-on-surface-variant">
          <span class="flex items-center gap-xs">
            <span class="material-symbols-outlined text-[14px]">thermostat</span>
            T={{ model.temperature }}
          </span>
          <span class="flex items-center gap-xs">
            <span class="material-symbols-outlined text-[14px]">data_usage</span>
            {{ model.max_tokens >= 1000 ? (model.max_tokens / 1000) + 'K' : model.max_tokens }} tokens
          </span>
        </div>

        <!-- 描述 -->
        <p v-if="model.description" class="text-body-sm text-on-surface-variant mb-md line-clamp-2">{{ model.description }}</p>

        <!-- 底部 -->
        <div class="flex items-center justify-between pt-sm border-t border-outline-variant">
          <span class="px-sm py-xs rounded-full text-label-md" :class="getProviderBadgeClass(model.provider)">{{ getProviderLabel(model.provider) }}</span>
          <span class="text-label-md text-primary flex items-center gap-xs">
            <span class="material-symbols-outlined text-[16px]">chat</span>
            开始对话
          </span>
        </div>
      </div>
    </div>

    <div v-if="!models.length" class="text-center py-xl text-on-surface-variant">
      <span class="material-symbols-outlined text-[48px] text-outline-variant mb-md block">neurology</span>
      <p>暂无可用模型，请联系管理员在管理端添加模型配置</p>
    </div>

    <!-- 对话弹窗 -->
    <div v-if="showChatDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showChatDialog = false">
      <div class="bg-white rounded-xl shadow-xl w-full max-w-[640px] max-h-[80vh] flex flex-col">
        <!-- 头部 -->
        <div class="px-lg py-md border-b border-outline-variant flex items-center justify-between shrink-0">
          <div class="flex items-center gap-sm">
            <div class="w-8 h-8 rounded-lg flex items-center justify-center" :class="getProviderBgClass(chatModel.provider)">
              <span class="material-symbols-outlined text-[18px]" :class="getProviderTextClass(chatModel.provider)">{{ getProviderIcon(chatModel.provider) }}</span>
            </div>
            <div>
              <h3 class="text-title-lg text-on-surface">{{ chatModel.name }}</h3>
              <p class="text-label-md text-on-surface-variant">{{ chatModel.model_id }}</p>
            </div>
          </div>
          <button @click="showChatDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>

        <!-- 对话内容 -->
        <div class="flex-1 overflow-y-auto p-lg space-y-md" ref="chatContainer">
          <div v-if="!chatMessages.length" class="text-center py-lg text-on-surface-variant">
            <span class="material-symbols-outlined text-[36px] text-outline-variant mb-sm block">forum</span>
            <p class="text-body-md">输入消息开始与 {{ chatModel.name }} 对话</p>
          </div>
          <div v-for="(msg, idx) in chatMessages" :key="idx" class="flex" :class="msg.role === 'user' ? 'justify-end' : 'justify-start'">
            <div class="max-w-[80%] px-md py-sm rounded-xl text-body-md"
              :class="msg.role === 'user' ? 'bg-primary text-on-primary rounded-br-sm' : 'bg-surface-container-low text-on-surface rounded-bl-sm'">
              <p class="whitespace-pre-wrap">{{ msg.content }}</p>
            </div>
          </div>
          <div v-if="chatLoading" class="flex justify-start">
            <div class="bg-surface-container-low px-md py-sm rounded-xl rounded-bl-sm flex items-center gap-sm">
              <span class="material-symbols-outlined animate-spin text-primary text-[18px]">progress_activity</span>
              <span class="text-body-md text-on-surface-variant">思考中...</span>
            </div>
          </div>
        </div>

        <!-- 输入框 -->
        <div class="px-lg py-md border-t border-outline-variant shrink-0">
          <div class="flex items-center gap-sm">
            <input v-model="chatInput" @keydown.enter="sendMessage" class="flex-1 px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="输入消息..." :disabled="chatLoading" />
            <button @click="sendMessage" :disabled="!chatInput.trim() || chatLoading" class="px-md py-sm bg-primary text-on-primary rounded-lg flex items-center gap-xs hover:shadow-lg active:scale-95 disabled:opacity-50 transition-all">
              <span class="material-symbols-outlined text-[18px]">send</span>
              发送
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'

const API = 'http://localhost:8001/api/models'
const models = ref([])
const defaultModel = ref(null)
const showChatDialog = ref(false)
const chatModel = ref(null)
const chatMessages = ref([])
const chatInput = ref('')
const chatLoading = ref(false)
const chatContainer = ref(null)

async function loadModels() {
  try {
    const [modelsRes, defaultRes] = await Promise.all([
      fetch(`${API}`),
      fetch(`${API}/default`)
    ])
    const modelsData = await modelsRes.json()
    if (modelsData.code === 200) {
      models.value = modelsData.data.items || []
    }
    const defaultData = await defaultRes.json()
    if (defaultData.code === 200) {
      defaultModel.value = defaultData.data
    }
  } catch (e) {
    console.error('加载模型失败', e)
  }
}

function openChatDialog(model) {
  chatModel.value = model
  chatMessages.value = []
  chatInput.value = ''
  chatLoading.value = false
  showChatDialog.value = true
}

async function sendMessage() {
  if (!chatInput.value.trim() || chatLoading.value) return
  const msg = chatInput.value.trim()
  chatMessages.value.push({ role: 'user', content: msg })
  chatInput.value = ''
  chatLoading.value = true

  await nextTick()
  scrollChatToBottom()

  try {
    const res = await fetch(`${API}/chat?model_id=${chatModel.value.id}&prompt=${encodeURIComponent(msg)}`, {
      method: 'POST',
    })
    const data = await res.json()
    if (data.code === 200) {
      chatMessages.value.push({ role: 'assistant', content: data.data.reply })
    } else {
      chatMessages.value.push({ role: 'assistant', content: `[错误] ${data.message}` })
    }
  } catch (e) {
    chatMessages.value.push({ role: 'assistant', content: `[网络错误] ${e.message}` })
  } finally {
    chatLoading.value = false
    await nextTick()
    scrollChatToBottom()
  }
}

function scrollChatToBottom() {
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

function getProviderIcon(provider) {
  return { openai: 'smart_toy', azure: 'cloud', deepseek: 'neurology', anthropic: 'psychology', qwen: 'language', zhipu: 'hub', moonshot: 'dark_mode', ollama: 'dns', custom: 'settings' }[provider] || 'smart_toy'
}
function getProviderLabel(provider) {
  return { openai: 'OpenAI', azure: 'Azure', deepseek: 'DeepSeek', anthropic: 'Anthropic', qwen: '通义千问', zhipu: '智谱AI', moonshot: 'Moonshot', ollama: 'Ollama', custom: '自定义' }[provider] || provider
}
function getProviderBgClass(provider) {
  return { openai: 'bg-green-100', azure: 'bg-blue-100', deepseek: 'bg-purple-100', anthropic: 'bg-orange-100', qwen: 'bg-cyan-100', zhipu: 'bg-indigo-100', moonshot: 'bg-slate-100', ollama: 'bg-gray-100', custom: 'bg-gray-100' }[provider] || 'bg-gray-100'
}
function getProviderTextClass(provider) {
  return { openai: 'text-green-700', azure: 'text-blue-700', deepseek: 'text-purple-700', anthropic: 'text-orange-700', qwen: 'text-cyan-700', zhipu: 'text-indigo-700', moonshot: 'text-slate-700', ollama: 'text-gray-700', custom: 'text-gray-700' }[provider] || 'text-gray-700'
}
function getProviderBadgeClass(provider) {
  return { openai: 'bg-green-100 text-green-700', azure: 'bg-blue-100 text-blue-700', deepseek: 'bg-purple-100 text-purple-700', anthropic: 'bg-orange-100 text-orange-700', qwen: 'bg-cyan-100 text-cyan-700', zhipu: 'bg-indigo-100 text-indigo-700', moonshot: 'bg-slate-100 text-slate-700', ollama: 'bg-gray-100 text-gray-700', custom: 'bg-gray-100 text-gray-700' }[provider] || 'bg-gray-100 text-gray-700'
}

onMounted(loadModels)
</script>
