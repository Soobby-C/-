<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">模型管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">管理AI模型配置，支持OpenAI协议兼容的模型服务。已启用的模型可在数字员工管理中选择使用。</p>
      </div>
      <div class="flex items-center gap-sm">
        <button @click="handleInitModels" class="px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg border border-amber-500 text-amber-600 hover:bg-amber-50 transition-all active:scale-95">
          <span class="material-symbols-outlined">restart_alt</span>
          初始化模型
        </button>
        <button @click="showQuickAdd = true" class="px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg border border-primary text-primary hover:bg-primary/5 transition-all active:scale-95">
          <span class="material-symbols-outlined">bolt</span>
          快速添加
        </button>
        <button @click="openCreateDialog" class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
          <span class="material-symbols-outlined">add</span>
          自定义添加
        </button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-gutter mb-lg">
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center text-primary">
          <span class="material-symbols-outlined">neurology</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">模型总数</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ models.length }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-green-100 flex items-center justify-center text-green-700">
          <span class="material-symbols-outlined">check_circle</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">已启用</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ models.filter(m => m.is_active).length }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-amber-100 flex items-center justify-center text-amber-700">
          <span class="material-symbols-outlined">star</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">默认模型</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ defaultModelName }}</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-purple-100 flex items-center justify-center text-purple-700">
          <span class="material-symbols-outlined">dns</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">提供商</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ providerCount }}</p>
        </div>
      </div>
    </div>

    <!-- 关联提示 -->
    <div v-if="models.filter(m => m.is_active).length > 0" class="mb-lg p-md bg-primary/5 border border-primary/20 rounded-xl flex items-center gap-sm">
      <span class="material-symbols-outlined text-primary">link</span>
      <p class="text-body-md text-on-surface">已启用 <b class="text-primary">{{ models.filter(m => m.is_active).length }}</b> 个模型，可在 <b>数字员工管理</b> 中为数字员工选择使用。</p>
    </div>

    <!-- 模型卡片列表 -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-gutter mb-lg">
      <div v-for="model in models" :key="model.id" class="bg-surface-container-lowest rounded-xl border shadow-sm p-md hover:shadow-md transition-shadow"
           :class="model.is_default ? 'border-primary ring-1 ring-primary/20' : 'border-outline-variant'">
        <!-- 头部 -->
        <div class="flex items-center justify-between mb-md">
          <div class="flex items-center gap-sm">
            <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="getProviderBgClass(model.provider)">
              <span class="material-symbols-outlined" :class="getProviderTextClass(model.provider)">{{ getProviderIcon(model.provider) }}</span>
            </div>
            <div>
              <div class="flex items-center gap-xs">
                <h3 class="text-title-lg text-on-surface">{{ model.name }}</h3>
                <span v-if="model.is_default" class="px-xs py-[2px] bg-primary/10 text-primary rounded text-[10px] font-bold">默认</span>
              </div>
              <p class="text-label-md text-on-surface-variant">{{ model.model_id }}</p>
            </div>
          </div>
          <div class="flex items-center gap-xs">
            <button @click="openTestDialog(model)" class="p-1 hover:bg-green-50 rounded-lg transition-colors" title="测试连接">
              <span class="material-symbols-outlined text-green-600 text-[20px]">play_circle</span>
            </button>
            <button @click="openEditDialog(model)" class="p-1 hover:bg-surface-container-low rounded-lg transition-colors" title="编辑">
              <span class="material-symbols-outlined text-on-surface-variant text-[20px]">edit</span>
            </button>
            <button @click="handleDelete(model)" class="p-1 hover:bg-error-container/20 rounded-lg transition-colors" title="删除">
              <span class="material-symbols-outlined text-error text-[20px]">delete</span>
            </button>
          </div>
        </div>

        <!-- 信息 -->
        <div class="space-y-xs mb-md">
          <div class="flex items-center gap-sm text-body-md text-on-surface-variant">
            <span class="material-symbols-outlined text-[16px]">link</span>
            <span class="truncate">{{ model.base_url }}</span>
          </div>
          <div class="flex items-center gap-sm text-body-md text-on-surface-variant">
            <span class="material-symbols-outlined text-[16px]">key</span>
            <span>{{ model.api_key }}</span>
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
            {{ model.max_tokens }} tokens
          </span>
        </div>

        <!-- 描述 -->
        <p v-if="model.description" class="text-body-md text-on-surface-variant mb-md">{{ model.description }}</p>

        <!-- 底部操作 -->
        <div class="flex items-center justify-between pt-sm border-t border-outline-variant">
          <div class="flex items-center gap-sm">
            <span class="px-sm py-xs rounded-full text-label-md" :class="model.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'">
              {{ model.is_active ? '已启用' : '已禁用' }}
            </span>
            <span class="px-sm py-xs rounded-full text-label-md" :class="getProviderBadgeClass(model.provider)">{{ getProviderLabel(model.provider) }}</span>
          </div>
          <div class="flex items-center gap-sm">
            <button v-if="!model.is_default" @click="handleSetDefault(model)" class="text-label-md text-primary hover:underline">设为默认</button>
            <button @click="toggleActive(model)" class="text-label-md" :class="model.is_active ? 'text-amber-600 hover:underline' : 'text-green-600 hover:underline'">
              {{ model.is_active ? '禁用' : '启用' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="!models.length" class="text-center py-xl text-on-surface-variant">
      <span class="material-symbols-outlined text-[48px] text-outline-variant mb-md block">neurology</span>
      <p>暂无模型配置，点击右上角添加模型</p>
    </div>

    <!-- 快速添加弹窗 -->
    <div v-if="showQuickAdd" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showQuickAdd = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[720px] p-xl max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-lg">
          <div>
            <h3 class="text-headline-sm text-on-surface">快速添加模型</h3>
            <p class="text-label-md text-on-surface-variant mt-xs">选择预置模型，只需填写API密钥即可快速添加</p>
          </div>
          <button @click="showQuickAdd = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>

        <!-- 按提供商分组 -->
        <div v-for="group in presetModels" :key="group.provider" class="mb-lg">
          <div class="flex items-center gap-sm mb-sm">
            <span class="material-symbols-outlined text-[20px]" :class="getProviderTextClass(group.provider)">{{ getProviderIcon(group.provider) }}</span>
            <h4 class="text-title-md text-on-surface font-bold">{{ group.label }}</h4>
            <span class="text-label-md text-on-surface-variant">{{ group.baseUrl }}</span>
          </div>
          <div class="grid grid-cols-2 gap-sm">
            <div v-for="pm in group.models" :key="pm.model_id"
              class="p-sm rounded-lg border-2 transition-all cursor-pointer"
              :class="quickSelected === pm.model_id ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'"
              @click="selectPreset(group, pm)">
              <div class="flex items-center justify-between">
                <div>
                  <p class="text-body-md font-medium text-on-surface">{{ pm.name }}</p>
                  <p class="text-label-md text-on-surface-variant">{{ pm.model_id }} · {{ pm.max_tokens }} tokens</p>
                </div>
                <div v-if="isModelAdded(pm.model_id)" class="px-xs py-xs bg-green-100 text-green-700 rounded text-[11px]">已添加</div>
              </div>
              <p v-if="pm.description" class="text-[11px] text-on-surface-variant mt-xs">{{ pm.description }}</p>
            </div>
          </div>
        </div>

        <!-- 快速添加表单 -->
        <div v-if="quickSelected" class="mt-lg p-md bg-primary/5 rounded-xl space-y-md">
          <h4 class="text-title-md text-primary font-bold">添加 {{ quickForm.name }}</h4>
          <div class="grid grid-cols-2 gap-md">
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">模型名称</label>
              <input v-model="quickForm.name" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" />
            </div>
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">模型ID</label>
              <input v-model="quickForm.model_id" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" />
            </div>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">API地址</label>
            <input v-model="quickForm.base_url" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" />
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">API密钥 <span v-if="quickForm.provider !== 'ollama'" class="text-error">*</span><span v-else class="text-green-600">(本地模型无需密钥)</span></label>
            <input v-model="quickForm.api_key" type="password" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" :placeholder="quickForm.provider === 'ollama' ? '本地模型无需填写' : '请输入API密钥'" />
          </div>
          <div class="grid grid-cols-2 gap-md">
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">温度</label>
              <div class="flex items-center gap-sm">
                <input v-model.number="quickForm.temperature" type="range" min="0" max="2" step="0.1" class="flex-1" />
                <span class="text-label-md text-on-surface w-8 text-right">{{ quickForm.temperature }}</span>
              </div>
            </div>
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">最大Token数</label>
              <input v-model.number="quickForm.max_tokens" type="number" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md focus:outline-none focus:ring-2 focus:ring-primary" />
            </div>
          </div>
          <div class="flex items-center justify-end gap-sm">
            <button @click="quickSelected = ''" class="px-lg py-sm border border-outline-variant rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low">取消选择</button>
            <button @click="handleQuickAdd" :disabled="quickForm.provider !== 'ollama' && !quickForm.api_key" class="px-lg py-sm bg-primary text-on-primary rounded-lg text-title-md hover:shadow-lg active:scale-95 disabled:opacity-50">添加模型</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 自定义新增/编辑弹窗 -->
    <div v-if="showDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showDialog = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[600px] p-xl max-h-[90vh] overflow-y-auto">
        <h3 class="text-headline-sm text-on-surface mb-lg">{{ isEdit ? '编辑模型' : '自定义添加模型' }}</h3>
        <div class="space-y-md">
          <div class="grid grid-cols-2 gap-md">
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">模型名称 <span class="text-error">*</span></label>
              <input v-model="form.name" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="如：GPT-4o" />
            </div>
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">模型ID <span class="text-error">*</span></label>
              <input v-model="form.model_id" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="如：gpt-4o" />
            </div>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">提供商</label>
            <div class="grid grid-cols-3 gap-sm">
              <button v-for="p in providers" :key="p.value" @click="form.provider = p.value" class="px-sm py-sm rounded-lg border text-label-md transition-all flex items-center justify-center gap-xs"
                :class="form.provider === p.value ? 'bg-primary text-on-primary border-primary' : 'border-outline-variant text-on-surface-variant hover:border-primary'">
                <span class="material-symbols-outlined text-[16px]">{{ p.icon }}</span>
                {{ p.label }}
              </button>
            </div>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">API地址 <span class="text-error">*</span></label>
            <input v-model="form.base_url" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="如：https://api.openai.com" />
            <p class="text-label-md text-on-surface-variant mt-xs">OpenAI协议兼容的API基础地址，不含 /v1/chat/completions</p>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">API密钥 <span v-if="form.provider !== 'ollama'" class="text-error">*</span><span v-else class="text-green-600">(本地模型无需密钥)</span></label>
            <div class="relative">
              <input v-model="form.api_key" :type="showApiKey ? 'text' : 'password'" class="w-full px-md py-sm pr-10 border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" :placeholder="isEdit ? '不修改请保持原值（****）' : (form.provider === 'ollama' ? '本地模型无需填写' : 'sk-...')" />
              <button @click="showApiKey = !showApiKey" class="absolute right-2 top-1/2 -translate-y-1/2 p-1 text-on-surface-variant hover:text-primary">
                <span class="material-symbols-outlined text-[18px]">{{ showApiKey ? 'visibility_off' : 'visibility' }}</span>
              </button>
            </div>
            <p v-if="isEdit" class="text-label-md text-amber-600 mt-xs">编辑模式下，API密钥显示为脱敏值，不修改则保持原值不变</p>
          </div>
          <div class="grid grid-cols-2 gap-md">
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">温度 (Temperature)</label>
              <div class="flex items-center gap-sm">
                <input v-model.number="form.temperature" type="range" min="0" max="2" step="0.1" class="flex-1" />
                <span class="text-label-md text-on-surface w-8 text-right">{{ form.temperature }}</span>
              </div>
            </div>
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">最大Token数</label>
              <input v-model.number="form.max_tokens" type="number" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary" placeholder="4096" />
            </div>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">描述</label>
            <textarea v-model="form.description" rows="2" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary resize-none" placeholder="模型用途说明"></textarea>
          </div>
          <div>
            <label class="flex items-center gap-sm cursor-pointer">
              <input type="checkbox" v-model="form.is_default" class="rounded" />
              <span class="text-body-md text-on-surface">设为默认模型</span>
            </label>
            <p class="text-label-md text-on-surface-variant mt-xs">默认模型将用于系统中所有AI功能和数字员工的默认调用</p>
          </div>
        </div>
        <div class="flex justify-end gap-md mt-xl">
          <button @click="showDialog = false" class="px-lg py-sm border border-outline-variant rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low">取消</button>
          <button @click="handleSave" :disabled="saving" class="px-lg py-sm bg-primary text-on-primary rounded-lg text-title-md hover:shadow-lg active:scale-95 disabled:opacity-50">
            <span v-if="saving" class="flex items-center gap-sm"><span class="material-symbols-outlined animate-spin text-[18px]">progress_activity</span>保存中...</span>
            <span v-else>保存</span>
          </button>
        </div>
      </div>
    </div>

    <!-- 测试弹窗 -->
    <div v-if="showTestDialog" class="fixed inset-0 bg-black/40 z-50 flex items-center justify-center" @click.self="showTestDialog = false">
      <div class="bg-surface-container-lowest rounded-xl shadow-xl w-full max-w-[560px] p-xl">
        <div class="flex items-center gap-sm mb-lg">
          <span class="material-symbols-outlined text-primary">play_circle</span>
          <h3 class="text-headline-sm text-on-surface">测试模型连接</h3>
        </div>
        <div class="space-y-md">
          <div class="flex items-center gap-sm p-md bg-surface-container-low rounded-lg">
            <span class="material-symbols-outlined" :class="getProviderTextClass(testingModel.provider)">{{ getProviderIcon(testingModel.provider) }}</span>
            <div>
              <p class="text-title-md text-on-surface">{{ testingModel.name }}</p>
              <p class="text-label-md text-on-surface-variant">{{ testingModel.model_id }} · {{ testingModel.base_url }}</p>
            </div>
          </div>
          <div>
            <label class="block text-label-md text-on-surface-variant mb-xs">测试提示词</label>
            <textarea v-model="testPrompt" rows="2" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary resize-none" placeholder="输入测试内容"></textarea>
          </div>

          <!-- 测试结果 -->
          <div v-if="testResult" class="rounded-lg border overflow-hidden" :class="testResult.success ? 'border-green-200' : 'border-red-200'">
            <div class="px-md py-sm flex items-center gap-sm" :class="testResult.success ? 'bg-green-50' : 'bg-red-50'">
              <span class="material-symbols-outlined" :class="testResult.success ? 'text-green-600' : 'text-red-600'">
                {{ testResult.success ? 'check_circle' : 'error' }}
              </span>
              <span class="text-title-md" :class="testResult.success ? 'text-green-700' : 'text-red-700'">{{ testResult.success ? '连接成功' : '连接失败' }}</span>
            </div>
            <div v-if="testResult.success" class="p-md space-y-sm">
              <div>
                <p class="text-label-md text-on-surface-variant mb-xs">模型回复：</p>
                <p class="text-body-md text-on-surface bg-surface-container-low p-md rounded-lg">{{ testResult.data.reply }}</p>
              </div>
              <div class="flex items-center gap-md text-label-md text-on-surface-variant">
                <span>模型: {{ testResult.data.model }}</span>
                <span>Prompt: {{ testResult.data.usage.prompt_tokens }} tokens</span>
                <span>Completion: {{ testResult.data.usage.completion_tokens }} tokens</span>
                <span>总计: {{ testResult.data.usage.total_tokens }} tokens</span>
              </div>
            </div>
            <div v-else class="p-md">
              <p class="text-body-md text-red-600">{{ testResult.message }}</p>
            </div>
          </div>

          <div v-if="testing" class="flex items-center justify-center gap-sm p-md text-primary">
            <span class="material-symbols-outlined animate-spin">progress_activity</span>
            <span class="text-body-md">正在测试连接...</span>
          </div>
        </div>
        <div class="flex justify-end gap-md mt-lg">
          <button @click="showTestDialog = false" class="px-lg py-sm border border-outline-variant rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low">关闭</button>
          <button @click="runTest" :disabled="testing" class="px-lg py-sm bg-green-600 text-white rounded-lg text-title-md hover:shadow-lg active:scale-95 disabled:opacity-50 flex items-center gap-sm">
            <span class="material-symbols-outlined text-[18px]">play_arrow</span>
            {{ testing ? '测试中...' : '开始测试' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API = 'http://localhost:8001/api/admin/models'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const models = ref([])
const showDialog = ref(false)
const showTestDialog = ref(false)
const showQuickAdd = ref(false)
const showApiKey = ref(false)
const saving = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const testingModel = ref(null)
const testPrompt = ref('你好，请用一句话介绍你自己。')
const testResult = ref(null)
const testing = ref(false)

// 快速添加
const quickSelected = ref('')
const quickForm = ref({ name: '', model_id: '', provider: 'openai', base_url: '', api_key: '', temperature: 0.7, max_tokens: 4096, description: '', is_default: false })

const form = ref({
  name: '', model_id: '', provider: 'openai', base_url: '', api_key: '',
  temperature: 0.7, max_tokens: 4096, description: '', is_default: false
})

// 提供商列表（扩展）
const providers = [
  { value: 'openai', label: 'OpenAI', icon: 'smart_toy' },
  { value: 'anthropic', label: 'Anthropic', icon: 'psychology' },
  { value: 'deepseek', label: 'DeepSeek', icon: 'neurology' },
  { value: 'qwen', label: '通义千问', icon: 'language' },
  { value: 'zhipu', label: '智谱AI', icon: 'hub' },
  { value: 'moonshot', label: 'Moonshot', icon: 'dark_mode' },
  { value: 'azure', label: 'Azure', icon: 'cloud' },
  { value: 'ollama', label: 'Ollama', icon: 'dns' },
  { value: 'custom', label: '自定义', icon: 'settings' },
]

// 预置模型列表
const presetModels = [
  {
    provider: 'openai', label: 'OpenAI', baseUrl: 'https://api.openai.com',
    models: [
      { name: 'GPT-4o', model_id: 'gpt-4o', max_tokens: 128000, temperature: 0.7, description: '最新多模态旗舰模型，推理能力强' },
      { name: 'GPT-4o Mini', model_id: 'gpt-4o-mini', max_tokens: 128000, temperature: 0.7, description: '高性价比轻量模型，适合日常任务' },
      { name: 'GPT-4 Turbo', model_id: 'gpt-4-turbo', max_tokens: 128000, temperature: 0.7, description: 'GPT-4增强版，支持128K上下文' },
      { name: 'o1', model_id: 'o1', max_tokens: 200000, temperature: 1.0, description: '推理模型，适合复杂逻辑推理任务' },
      { name: 'o1-mini', model_id: 'o1-mini', max_tokens: 128000, temperature: 1.0, description: '轻量推理模型，速度更快' },
    ]
  },
  {
    provider: 'anthropic', label: 'Anthropic', baseUrl: 'https://api.anthropic.com',
    models: [
      { name: 'Claude 3.5 Sonnet', model_id: 'claude-3-5-sonnet-20241022', max_tokens: 200000, temperature: 0.7, description: '平衡性能与成本，适合大多数场景' },
      { name: 'Claude 3.5 Haiku', model_id: 'claude-3-5-haiku-20241022', max_tokens: 200000, temperature: 0.7, description: '最快速度，适合简单任务' },
      { name: 'Claude 3 Opus', model_id: 'claude-3-opus-20240229', max_tokens: 200000, temperature: 0.7, description: '最强推理能力，适合复杂任务' },
    ]
  },
  {
    provider: 'deepseek', label: 'DeepSeek', baseUrl: 'https://api.deepseek.com',
    models: [
      { name: 'DeepSeek-V3', model_id: 'deepseek-chat', max_tokens: 64000, temperature: 0.7, description: 'DeepSeek最新对话模型，性能强劲' },
      { name: 'DeepSeek-R1', model_id: 'deepseek-reasoner', max_tokens: 64000, temperature: 0.7, description: '推理模型，擅长数学和逻辑推理' },
    ]
  },
  {
    provider: 'qwen', label: '通义千问', baseUrl: 'https://dashscope.aliyuncs.com/compatible-mode',
    models: [
      { name: 'Qwen-Max', model_id: 'qwen-max', max_tokens: 32000, temperature: 0.7, description: '通义千问旗舰模型' },
      { name: 'Qwen-Plus', model_id: 'qwen-plus', max_tokens: 128000, temperature: 0.7, description: '性价比模型，支持长上下文' },
      { name: 'Qwen-Turbo', model_id: 'qwen-turbo', max_tokens: 128000, temperature: 0.7, description: '极速响应，适合简单任务' },
    ]
  },
  {
    provider: 'zhipu', label: '智谱AI', baseUrl: 'https://open.bigmodel.cn/api/paas',
    models: [
      { name: 'GLM-4-Plus', model_id: 'glm-4-plus', max_tokens: 128000, temperature: 0.7, description: '智谱旗舰模型，综合能力强' },
      { name: 'GLM-4-Flash', model_id: 'glm-4-flash', max_tokens: 128000, temperature: 0.7, description: '免费模型，适合基础任务' },
    ]
  },
  {
    provider: 'moonshot', label: 'Moonshot', baseUrl: 'https://api.moonshot.cn',
    models: [
      { name: 'Moonshot-v1-8K', model_id: 'moonshot-v1-8k', max_tokens: 8192, temperature: 0.7, description: 'Kimi基础模型' },
      { name: 'Moonshot-v1-32K', model_id: 'moonshot-v1-32k', max_tokens: 32768, temperature: 0.7, description: 'Kimi中等上下文模型' },
      { name: 'Moonshot-v1-128K', model_id: 'moonshot-v1-128k', max_tokens: 131072, temperature: 0.7, description: 'Kimi超长上下文模型' },
    ]
  },
  {
    provider: 'ollama', label: 'Ollama (本地)', baseUrl: 'http://localhost:11434',
    models: [
      { name: 'Llama 3.1 8B', model_id: 'llama3.1:8b', max_tokens: 8192, temperature: 0.7, description: 'Meta开源模型，本地运行' },
      { name: 'Qwen2.5 7B', model_id: 'qwen2.5:7b', max_tokens: 8192, temperature: 0.7, description: '通义千问开源版，本地运行' },
      { name: 'DeepSeek-R1 8B', model_id: 'deepseek-r1:8b', max_tokens: 8192, temperature: 0.7, description: 'DeepSeek推理模型本地版' },
    ]
  },
]

const defaultModelName = computed(() => {
  const d = models.value.find(m => m.is_default)
  return d ? d.name : '未设置'
})

const providerCount = computed(() => new Set(models.value.map(m => m.provider)).size)

function isModelAdded(modelId) {
  return models.value.some(m => m.model_id === modelId)
}

function selectPreset(group, pm) {
  if (isModelAdded(pm.model_id)) return
  quickSelected.value = pm.model_id
  quickForm.value = {
    name: pm.name,
    model_id: pm.model_id,
    provider: group.provider,
    base_url: group.baseUrl,
    api_key: '',
    temperature: pm.temperature,
    max_tokens: pm.max_tokens,
    description: pm.description || '',
    is_default: models.value.length === 0
  }
}

async function handleQuickAdd() {
  // Ollama本地模型无需API Key
  if (quickForm.value.provider !== 'ollama' && !quickForm.value.api_key) { alert('请填写API密钥'); return }
  if (quickForm.value.provider === 'ollama' && !quickForm.value.api_key) { quickForm.value.api_key = 'ollama' }
  await fetch(`${API}`, { method: 'POST', headers: headers(), body: JSON.stringify(quickForm.value) })
  quickSelected.value = ''
  showQuickAdd.value = false
  await loadModels()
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

async function loadModels() {
  const res = await fetch(`${API}`, { headers: headers() })
  const data = await res.json()
  if (data.code === 200) models.value = data.data.items || data.data
}

async function handleInitModels() {
  if (!confirm('初始化模型将清除所有现有模型配置并重新创建默认模型，确定继续吗？')) return
  const res = await fetch(`${API}/init`, { method: 'POST', headers: headers() })
  const data = await res.json()
  if (data.code === 200) {
    alert('模型初始化完成！已添加 Ollama 本地模型（免费）和云端模型（需配置API Key）')
    await loadModels()
  } else {
    alert('初始化失败: ' + data.message)
  }
}

function openCreateDialog() {
  isEdit.value = false
  editingId.value = null
  form.value = { name: '', model_id: '', provider: 'openai', base_url: '', api_key: '', temperature: 0.7, max_tokens: 4096, description: '', is_default: false }
  showApiKey.value = false
  showDialog.value = true
}

function openEditDialog(model) {
  isEdit.value = true
  editingId.value = model.id
  form.value = {
    name: model.name, model_id: model.model_id, provider: model.provider,
    base_url: model.base_url, api_key: model.api_key, temperature: model.temperature,
    max_tokens: model.max_tokens, description: model.description || '', is_default: model.is_default
  }
  showApiKey.value = false
  showDialog.value = true
}

async function handleSave() {
  if (!form.value.name || !form.value.model_id || !form.value.base_url) {
    alert('请填写必填项：模型名称、模型ID、API地址')
    return
  }
  // 编辑模式下，API Key是脱敏值（包含****），视为未修改，跳过密钥校验
  const isMaskedKey = form.value.api_key && form.value.api_key.includes('****')
  if (form.value.provider !== 'ollama' && !form.value.api_key && !isEdit.value) {
    alert('请填写API密钥')
    return
  }
  if (form.value.provider === 'ollama' && !form.value.api_key) { form.value.api_key = 'ollama' }

  const body = { ...form.value }
  // 编辑时，如果API Key仍是脱敏值，不发送api_key字段
  if (isEdit.value && isMaskedKey) {
    delete body.api_key
  }

  saving.value = true
  try {
    let res
    if (isEdit.value) {
      res = await fetch(`${API}/${editingId.value}`, { method: 'PUT', headers: headers(), body: JSON.stringify(body) })
    } else {
      res = await fetch(`${API}`, { method: 'POST', headers: headers(), body: JSON.stringify(body) })
    }

    // 处理401未授权（token过期）
    if (res.status === 401) {
      sessionStorage.removeItem('admin_token')
      sessionStorage.removeItem('admin_userInfo')
      alert('登录已过期，请重新登录')
      window.location.href = '/login'
      return
    }

    const data = await res.json()
    if (data.code === 200) {
      showDialog.value = false
      await loadModels()
    } else {
      alert('保存失败：' + (data.message || data.detail || '未知错误'))
    }
  } catch (e) {
    alert('保存失败，网络错误：' + e.message)
  } finally {
    saving.value = false
  }
}

async function handleDelete(model) {
  if (!confirm(`确定删除模型「${model.name}」吗？`)) return
  await fetch(`${API}/${model.id}`, { method: 'DELETE', headers: headers() })
  await loadModels()
}

async function handleSetDefault(model) {
  await fetch(`${API}/${model.id}/default`, { method: 'PUT', headers: headers() })
  await loadModels()
}

async function toggleActive(model) {
  await fetch(`${API}/${model.id}`, {
    method: 'PUT', headers: headers(),
    body: JSON.stringify({ is_active: !model.is_active })
  })
  await loadModels()
}

function openTestDialog(model) {
  testingModel.value = model
  testPrompt.value = '你好，请用一句话介绍你自己。'
  testResult.value = null
  testing.value = false
  showTestDialog.value = true
}

async function runTest() {
  if (!testingModel.value) return
  testing.value = true
  testResult.value = null
  try {
    const res = await fetch(`${API}/${testingModel.value.id}/test`, {
      method: 'POST', headers: headers(),
      body: JSON.stringify({ prompt: testPrompt.value })
    })
    const data = await res.json()
    if (data.code === 200) {
      testResult.value = { success: true, data: data.data }
    } else {
      testResult.value = { success: false, message: data.message || '测试失败' }
    }
  } catch (e) {
    testResult.value = { success: false, message: '网络错误: ' + e.message }
  } finally {
    testing.value = false
  }
}

onMounted(() => loadModels())
</script>
