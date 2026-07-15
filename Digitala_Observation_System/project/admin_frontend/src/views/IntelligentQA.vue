<template>
  <div class="flex gap-gutter" style="height: calc(100vh - 120px);">
    <!-- 聊天区域 -->
    <section class="flex-[3] flex flex-col bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
      <!-- 头部 -->
      <div class="p-md border-b border-outline-variant flex items-center justify-between bg-surface-container-low">
        <div class="flex items-center gap-sm">
          <div class="w-8 h-8 rounded-full bg-primary flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-[18px]">smart_toy</span>
          </div>
          <div>
            <h3 class="text-title-lg text-on-surface">AI 智能问数</h3>
            <p class="text-label-md text-on-surface-variant">自然语言转SQL · 流式响应 · 智能图表</p>
          </div>
        </div>
        <div class="flex items-center gap-sm">
          <select v-model="dataSource" @change="loadSuggestions" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-sm py-xs text-label-md">
            <option value="all">全部数据</option>
            <option value="chat">聊天内容</option>
            <option value="crawl">采集内容</option>
          </select>
          <select v-model="selectedModelId" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-sm py-xs text-label-md">
            <option :value="null">默认模型</option>
            <option v-for="m in models" :key="m.id" :value="m.id">{{ m.name }}</option>
          </select>
          <button @click="clearChat" class="p-xs rounded hover:bg-surface-container transition-colors" title="清空对话">
            <span class="material-symbols-outlined text-on-surface-variant text-[20px]">delete_sweep</span>
          </button>
        </div>
      </div>

      <!-- 消息列表 -->
      <div ref="chatContainer" class="flex-1 overflow-y-auto p-lg flex flex-col gap-lg custom-scrollbar">
        <!-- 欢迎消息 -->
        <div v-if="messages.length === 0" class="flex gap-md max-w-[85%]">
          <div class="w-8 h-8 rounded-full bg-primary flex items-center justify-center flex-shrink-0">
            <span class="material-symbols-outlined text-white text-[18px]">bolt</span>
          </div>
          <div class="flex flex-col gap-sm">
            <div class="bg-surface-container-low p-md rounded-xl rounded-tl-none">
              <p class="text-body-md text-on-surface">您好！我是智能问数助手。您可以用自然语言提问，我会自动生成SQL查询数据库，并用图表直观展示结果。</p>
            </div>
            <div class="flex flex-wrap gap-sm">
              <button v-for="s in suggestions" :key="s" @click="sendMessage(s)"
                class="px-md py-xs border border-primary text-primary text-label-md rounded-full hover:bg-primary/10 transition-colors">
                {{ s }}
              </button>
            </div>
          </div>
        </div>

        <!-- 对话消息 -->
        <template v-for="msg in messages" :key="msg.id">
          <!-- 用户消息 -->
          <div :ref="el => messageRefs[msg.id] = el" class="flex gap-md flex-row-reverse max-w-[85%] self-end transition-all duration-500" :class="msg.highlight ? 'ring-2 ring-primary ring-offset-2 rounded-xl' : ''">
            <div class="w-8 h-8 rounded-full bg-surface-container-highest flex items-center justify-center flex-shrink-0 border border-outline-variant">
              <span class="material-symbols-outlined text-on-surface-variant text-[18px]">person</span>
            </div>
            <div class="bg-primary text-on-primary p-md rounded-xl rounded-tr-none shadow-md">
              <p class="text-body-md">{{ msg.question }}</p>
            </div>
          </div>

          <!-- AI消息 -->
          <div class="flex gap-md max-w-[90%]">
            <div class="w-8 h-8 rounded-full bg-primary flex items-center justify-center flex-shrink-0">
              <span class="material-symbols-outlined text-white text-[18px]">bolt</span>
            </div>
            <div class="flex flex-col gap-sm w-full">
              <!-- 状态指示 -->
              <div v-if="msg.status" class="flex items-center gap-xs text-label-md text-on-surface-variant">
                <span v-if="msg.status === 'thinking'" class="material-symbols-outlined text-[16px] animate-spin">progress_activity</span>
                <span v-else class="material-symbols-outlined text-[16px] text-green-600">check_circle</span>
                {{ msg.statusText }}
              </div>

              <!-- SQL代码块 -->
              <div v-if="msg.sql" class="bg-gray-900 text-gray-100 p-sm rounded-lg text-[12px] font-mono leading-relaxed overflow-x-auto">
                <div class="flex items-center justify-between mb-xs">
                  <span class="text-gray-400 text-[11px]">生成的SQL</span>
                  <button @click="copySql(msg.sql)" class="text-gray-400 hover:text-white transition-colors">
                    <span class="material-symbols-outlined text-[14px]">content_copy</span>
                  </button>
                </div>
                <pre class="whitespace-pre-wrap">{{ msg.sql }}</pre>
              </div>

              <!-- 数据表格 -->
              <div v-if="msg.tableData" class="overflow-auto border border-outline-variant rounded-lg max-h-[300px]">
                <table class="w-full text-left text-label-md">
                  <thead class="bg-surface-container-low sticky top-0">
                    <tr>
                      <th v-for="col in msg.tableData.columns" :key="col" class="px-sm py-xs font-bold border-b border-outline-variant whitespace-nowrap">{{ col }}</th>
                    </tr>
                  </thead>
                  <tbody class="divide-y divide-outline-variant/30">
                    <tr v-for="(row, i) in msg.tableData.rows" :key="i" class="hover:bg-surface-container-low/50">
                      <td v-for="col in msg.tableData.columns" :key="col" class="px-sm py-xs whitespace-nowrap">{{ row[col] }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <!-- ECharts 图表 -->
              <div v-if="msg.chartOption" class="w-full bg-surface-container-low p-sm rounded-lg">
                <div :ref="el => chartRefs[msg.id] = el" style="width: 100%; height: 300px;"></div>
              </div>

              <!-- AI总结文本（流式） -->
              <div v-if="msg.summary" class="bg-surface-container-low p-md rounded-xl rounded-tl-none">
                <p class="text-body-md text-on-surface whitespace-pre-wrap">{{ msg.summary }}</p>
              </div>

              <!-- 错误提示 -->
              <div v-if="msg.error" class="bg-red-50 border border-red-200 p-md rounded-xl rounded-tl-none">
                <p class="text-body-md text-red-600">{{ msg.error }}</p>
              </div>
            </div>
          </div>
        </template>
      </div>

      <!-- 输入框 -->
      <div class="p-md border-t border-outline-variant bg-surface-container-lowest">
        <div class="relative flex items-end">
          <textarea
            v-model="inputText"
            class="w-full pl-md pr-14 py-md border border-outline-variant rounded-xl focus:ring-2 focus:ring-primary focus:border-primary resize-none text-body-md"
            placeholder="输入您的问题，如：今天采集了多少条数据？"
            rows="2"
            @keydown.enter.exact.prevent="sendMessage(inputText)"
            :disabled="loading"
          ></textarea>
          <button @click="sendMessage(inputText)" :disabled="loading || !inputText.trim()"
            class="absolute right-3 bottom-3 w-10 h-10 bg-primary text-on-primary rounded-lg flex items-center justify-center shadow-lg hover:scale-105 active:scale-95 transition-all disabled:opacity-50">
            <span v-if="loading" class="material-symbols-outlined animate-spin">progress_activity</span>
            <span v-else class="material-symbols-outlined">send</span>
          </button>
        </div>
        <p class="text-label-md text-on-surface-variant mt-xs px-xs">按 Enter 发送 · 支持 聊天内容 和 采集内容 查询</p>
      </div>
    </section>

    <!-- 右侧：推荐问题 + 历史 -->
    <section class="flex-[1] flex flex-col gap-gutter">
      <!-- 推荐问题 -->
      <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
        <div class="p-md border-b border-outline-variant bg-surface-container-low">
          <h3 class="text-title-md text-on-surface flex items-center gap-sm">
            <span class="material-symbols-outlined text-primary text-[18px]">lightbulb</span>
            推荐问题
          </h3>
        </div>
        <div class="p-sm space-y-xs">
          <button v-for="s in suggestions" :key="s" @click="sendMessage(s)"
            class="w-full text-left p-sm rounded-lg hover:bg-surface-container-low transition-colors text-body-sm text-on-surface border border-transparent hover:border-outline-variant">
            {{ s }}
          </button>
        </div>
      </div>

      <!-- 查询历史 -->
      <div class="flex-1 bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden flex flex-col">
        <div class="p-md border-b border-outline-variant bg-surface-container-low">
          <h3 class="text-title-md text-on-surface flex items-center gap-sm">
            <span class="material-symbols-outlined text-primary text-[18px]">history</span>
            查询历史
          </h3>
        </div>
        <div class="flex-1 overflow-y-auto custom-scrollbar divide-y divide-outline-variant/30">
          <div v-for="item in history" :key="item.id" @click="scrollToHistory(item)"
            class="p-md hover:bg-surface-container-low transition-colors cursor-pointer">
            <p class="text-body-sm font-medium text-on-surface mb-xs line-clamp-2">{{ item.question }}</p>
            <div class="flex items-center justify-between">
              <span class="text-label-md text-on-surface-variant">{{ item.time }}</span>
              <span class="px-xs py-xs rounded text-label-md" :class="item.statusClass">{{ item.status }}</span>
            </div>
          </div>
          <div v-if="history.length === 0" class="p-xl text-center text-body-sm text-on-surface-variant">
            暂无查询历史
          </div>
        </div>
      </div>
    </section>

    <!-- Toast -->
    <div v-if="toast.show" class="fixed bottom-xl left-1/2 -translate-x-1/2 z-[200] px-lg py-sm rounded-lg shadow-lg text-white"
      :class="toast.type === 'success' ? 'bg-green-600' : (toast.type === 'error' ? 'bg-red-600' : 'bg-primary')">
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const API_BASE = 'http://localhost:8001/api/admin'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

// 状态
const inputText = ref('')
const messages = ref([])
const loading = ref(false)
const dataSource = ref('all')
const selectedModelId = ref(null)
const models = ref([])
const suggestions = ref([])
const history = ref([])
const chatContainer = ref(null)
const chartRefs = ref({})
const messageRefs = ref({})
const toast = ref({ show: false, message: '', type: 'success' })
let msgIdCounter = 0

function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  setTimeout(() => { toast.value.show = false }, 3000)
}

// 加载模型列表
async function loadModels() {
  try {
    const res = await fetch(`${API_BASE}/models`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) models.value = (data.data || []).filter(m => m.is_active)
  } catch (e) { console.error(e) }
}

// 加载推荐问题
async function loadSuggestions() {
  try {
    const res = await fetch(`${API_BASE}/qa/suggestions?data_source=${dataSource.value}`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) suggestions.value = data.data.suggestions
  } catch (e) { console.error(e) }
}

// 发送消息
async function sendMessage(question) {
  if (!question?.trim() || loading.value) return
  inputText.value = ''
  loading.value = true

  const msgId = ++msgIdCounter
  const aiMsg = ref({
    id: msgId,
    question: question.trim(),
    status: 'thinking',
    statusText: '正在思考...',
    sql: '',
    tableData: null,
    chartOption: null,
    summary: '',
    error: '',
    highlight: false,
  })

  messages.value.push(aiMsg.value)

  // 添加到历史
  history.value.unshift({
    id: Date.now(),
    msgId: msgId,
    question: question.trim(),
    time: new Date().toLocaleTimeString('zh-CN', { hour12: false }),
    status: '处理中',
    statusClass: 'bg-amber-100 text-amber-700',
  })

  await scrollToBottom()

  try {
    const res = await fetch(`${API_BASE}/qa/ask`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({
        question: question.trim(),
        data_source: dataSource.value,
        model_id: selectedModelId.value,
      }),
    })

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    let historyItem = history.value[0]

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        try {
          const data = JSON.parse(line.slice(6))

          switch (data.type) {
            case 'status':
              aiMsg.value.status = 'thinking'
              aiMsg.value.statusText = data.message
              break

            case 'sql':
              aiMsg.value.sql = data.sql
              aiMsg.value.statusText = 'SQL已生成'
              break

            case 'data':
              if (data.rows && data.rows.length > 0) {
                aiMsg.value.tableData = { columns: data.columns, rows: data.rows }
              }
              aiMsg.value.statusText = `查询到 ${data.total} 条数据`
              break

            case 'chunk':
              aiMsg.value.status = 'done'
              aiMsg.value.statusText = ''
              aiMsg.value.summary += data.content
              await scrollToBottom()
              break

            case 'chart':
              aiMsg.value.chartOption = buildChartOption(data.chart_type, data.columns, data.rows)
              // 等待DOM更新后渲染图表
              nextTick(() => {
                renderChart(msgId)
              })
              break

            case 'error':
              aiMsg.value.error = data.message
              aiMsg.value.status = ''
              aiMsg.value.statusText = ''
              historyItem.status = '失败'
              historyItem.statusClass = 'bg-red-100 text-red-700'
              break

            case 'done':
              aiMsg.value.status = 'done'
              aiMsg.value.statusText = ''
              historyItem.status = '成功'
              historyItem.statusClass = 'bg-green-100 text-green-700'
              break
          }
        } catch (e) {
          // JSON解析失败，忽略
        }
      }
    }
  } catch (e) {
    aiMsg.value.error = '请求失败: ' + e.message
    aiMsg.value.status = ''
  } finally {
    loading.value = false
  }
}

// 构建ECharts配置
function buildChartOption(chartType, columns, rows) {
  if (!columns || !rows || rows.length === 0) return null

  // 第一列通常是类别（如名称、日期），后面的列是数值
  const categoryCol = columns[0]
  const valueCols = columns.slice(1).filter(c => {
    return rows.some(r => typeof r[c] === 'number' || !isNaN(parseFloat(r[c])))
  })

  if (valueCols.length === 0) return null

  const categories = rows.map(r => String(r[categoryCol] ?? ''))
  const series = valueCols.map(col => ({
    name: col,
    type: chartType === 'line' ? 'line' : (chartType === 'pie' ? 'pie' : 'bar'),
    data: rows.map(r => parseFloat(r[col]) || 0),
    smooth: chartType === 'line',
  }))

  if (chartType === 'pie') {
    return {
      tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
      legend: { orient: 'vertical', left: 'left', textStyle: { fontSize: 12 } },
      series: [{
        type: 'pie',
        radius: '60%',
        data: rows.map(r => ({ name: String(r[categoryCol] ?? ''), value: parseFloat(r[valueCols[0]]) || 0 })),
        emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.5)' } }
      }]
    }
  }

  return {
    tooltip: { trigger: 'axis' },
    legend: { data: valueCols, textStyle: { fontSize: 12 } },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: categories,
      axisLabel: { rotate: categories.length > 6 ? 30 : 0, fontSize: 11 }
    },
    yAxis: { type: 'value', axisLabel: { fontSize: 11 } },
    series: series,
  }
}

// 渲染图表
function renderChart(msgId) {
  const el = chartRefs.value[msgId]
  if (!el) return
  const msg = messages.value.find(m => m.id === msgId)
  if (!msg || !msg.chartOption) return

  // 销毁旧图表
  const existing = echarts.getInstanceByDom(el)
  if (existing) existing.dispose()

  const chart = echarts.init(el)
  chart.setOption(msg.chartOption)
}

// 复制SQL
function copySql(sql) {
  navigator.clipboard.writeText(sql).then(() => {
    showToast('SQL已复制到剪贴板', 'success')
  })
}

// 清空对话
function clearChat() {
  messages.value = []
}

// 滚动到底部
async function scrollToBottom() {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

// 滚动到历史记录对应的消息
async function scrollToHistory(item) {
  if (!item.msgId) return
  const el = messageRefs.value[item.msgId]
  if (!el) return

  // 清除之前的高亮
  messages.value.forEach(m => { if (m.id !== item.msgId) m.highlight = false })

  // 滚动到对应消息
  await nextTick()
  el.scrollIntoView({ behavior: 'smooth', block: 'center' })

  // 高亮该消息
  const msg = messages.value.find(m => m.id === item.msgId)
  if (msg) {
    msg.highlight = true
    // 3秒后取消高亮
    setTimeout(() => { msg.highlight = false }, 3000)
  }
}

onMounted(() => {
  loadModels()
  loadSuggestions()
})
</script>
