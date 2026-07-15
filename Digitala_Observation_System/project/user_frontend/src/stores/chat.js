import { defineStore } from 'pinia'
import { ref } from 'vue'

const API_BASE = 'http://localhost:8001'

export const useChatStore = defineStore('chat', () => {
  const rooms = ref([])
  const currentRoom = ref(null)
  const messages = ref([])
  const allUsers = ref([])
  const loading = ref(false)
  const error = ref('')
  const ws = ref(null)
  const wsConnected = ref(false)

  const token = () => sessionStorage.getItem('user_token') || ''

  // ============ HTTP API ============
  async function fetchRooms() {
    loading.value = true
    error.value = ''
    try {
      const res = await fetch(`${API_BASE}/api/chat/rooms`, {
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        rooms.value = data.data.rooms
      } else {
        error.value = data.detail || '获取会话列表失败'
      }
    } catch (e) {
      error.value = '网络错误'
    } finally {
      loading.value = false
    }
  }

  async function fetchRoomDetail(roomId) {
    loading.value = true
    try {
      const res = await fetch(`${API_BASE}/api/chat/rooms/${roomId}`, {
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        return data.data
      }
    } catch (e) {
      error.value = '网络错误'
    } finally {
      loading.value = false
    }
    return null
  }

  async function fetchMessages(roomId, limit = 50, offset = 0) {
    try {
      const res = await fetch(`${API_BASE}/api/chat/rooms/${roomId}/messages?limit=${limit}&offset=${offset}`, {
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        // 反转消息顺序（后端返回的是倒序）
        messages.value = data.data.messages.reverse()
      }
    } catch (e) {
      error.value = '网络错误'
    }
  }

  async function sendMessage(roomId, content, messageType = 'text') {
    try {
      const res = await fetch(`${API_BASE}/api/chat/messages`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token()}`
        },
        body: JSON.stringify({ room_id: roomId, content, message_type: messageType })
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        const msg = data.data.message
        // 添加到本地消息列表
        messages.value.push({
          id: msg.id,
          room_id: msg.room_id,
          sender_id: msg.sender_id,
          sender_name: msg.sender_name,
          content: msg.content,
          message_type: msg.message_type,
          status: msg.status,
          created_at: msg.created_at,
        })
        // 更新房间最后消息
        const room = rooms.value.find(r => r.id === roomId)
        if (room) {
          room.last_message = msg.content
          room.last_message_time = msg.created_at
        }
        return { success: true, reviewStatus: data.data.review_status }
      } else {
        error.value = data.detail || '发送失败'
        return { success: false }
      }
    } catch (e) {
      error.value = '网络错误'
      return { success: false }
    }
  }

  async function createRoom(name, description, memberIds) {
    loading.value = true
    try {
      const res = await fetch(`${API_BASE}/api/chat/rooms`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token()}`
        },
        body: JSON.stringify({ name, description, member_ids: memberIds })
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        await fetchRooms()
        return { success: true, roomId: data.data.room_id }
      } else {
        error.value = data.detail || '创建失败'
        return { success: false }
      }
    } catch (e) {
      error.value = '网络错误'
      return { success: false }
    } finally {
      loading.value = false
    }
  }

  async function createPrivateChat(targetUserId) {
    try {
      const res = await fetch(`${API_BASE}/api/chat/rooms/private?target_user_id=${targetUserId}`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        await fetchRooms()
        return { success: true, roomId: data.data.room_id }
      } else {
        error.value = data.detail || '创建私聊失败'
        return { success: false }
      }
    } catch (e) {
      error.value = '网络错误'
      return { success: false }
    }
  }

  async function joinRoom(roomId) {
    try {
      const res = await fetch(`${API_BASE}/api/chat/rooms/${roomId}/join`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        await fetchRooms()
        return true
      } else {
        error.value = data.detail || '加入失败'
        return false
      }
    } catch (e) {
      error.value = '网络错误'
      return false
    }
  }

  async function leaveRoom(roomId) {
    try {
      const res = await fetch(`${API_BASE}/api/chat/rooms/${roomId}/leave`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        rooms.value = rooms.value.filter(r => r.id !== roomId)
        if (currentRoom.value && currentRoom.value.id === roomId) {
          currentRoom.value = null
          messages.value = []
        }
        return true
      } else {
        error.value = data.detail || '退出失败'
        return false
      }
    } catch (e) {
      error.value = '网络错误'
      return false
    }
  }

  async function dissolveRoom(roomId) {
    try {
      const res = await fetch(`${API_BASE}/api/chat/rooms/${roomId}/dissolve`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        rooms.value = rooms.value.filter(r => r.id !== roomId)
        if (currentRoom.value && currentRoom.value.id === roomId) {
          currentRoom.value = null
          messages.value = []
        }
        return true
      } else {
        error.value = data.detail || '解散失败'
        return false
      }
    } catch (e) {
      error.value = '网络错误'
      return false
    }
  }

  async function fetchAllUsers() {
    try {
      const res = await fetch(`${API_BASE}/api/chat/users`, {
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        allUsers.value = data.data.users
      }
    } catch (e) {
      error.value = '网络错误'
    }
  }

  async function searchMessages(keyword) {
    try {
      const res = await fetch(`${API_BASE}/api/chat/messages/search?keyword=${encodeURIComponent(keyword)}`, {
        headers: { 'Authorization': `Bearer ${token()}` }
      })
      const data = await res.json()
      if (res.ok && data.code === 200) {
        return data.data.messages
      }
    } catch (e) {
      error.value = '网络错误'
    }
    return []
  }

  // ============ WebSocket ============
  function connectWebSocket() {
    const t = token()
    if (!t || ws.value) return

    const wsUrl = `ws://localhost:8001/api/chat/ws`
    const socket = new WebSocket(wsUrl)

    socket.onopen = () => {
      // 发送认证
      socket.send(JSON.stringify({ type: 'auth', token: t }))
    }

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data)
      handleWsMessage(data)
    }

    socket.onclose = () => {
      wsConnected.value = false
      ws.value = null
      // 3秒后重连
      setTimeout(() => {
        if (token()) connectWebSocket()
      }, 3000)
    }

    socket.onerror = () => {
      wsConnected.value = false
    }

    ws.value = socket
  }

  function disconnectWebSocket() {
    if (ws.value) {
      ws.value.close()
      ws.value = null
      wsConnected.value = false
    }
  }

  function handleWsMessage(data) {
    switch (data.type) {
      case 'connected':
        wsConnected.value = true
        break

      case 'new_message': {
        const msg = data.message
        messages.value.push({
          id: msg.id,
          room_id: msg.room_id,
          sender_id: msg.sender_id,
          sender_name: msg.sender_name,
          content: msg.content,
          message_type: msg.message_type,
          status: msg.status,
          created_at: msg.created_at,
        })
        // 更新房间列表最后消息
        const room = rooms.value.find(r => r.id === msg.room_id)
        if (room) {
          room.last_message = msg.content
          room.last_message_time = msg.created_at
        }
        break
      }

      case 'message_blocked':
        // 消息被屏蔽，不展示
        break

      case 'typing':
        // 可以展示"对方正在输入..."
        break

      case 'member_joined':
      case 'member_left':
        // 刷新房间成员列表
        if (currentRoom.value && currentRoom.value.id === data.room_id) {
          fetchRoomDetail(data.room_id)
        }
        break

      case 'room_dissolved':
        rooms.value = rooms.value.filter(r => r.id !== data.room_id)
        if (currentRoom.value && currentRoom.value.id === data.room_id) {
          currentRoom.value = null
          messages.value = []
        }
        break
    }
  }

  function sendTyping(roomId) {
    if (ws.value && wsConnected.value) {
      ws.value.send(JSON.stringify({ type: 'typing', room_id: roomId }))
    }
  }

  function joinWsRoom(roomId) {
    if (ws.value && wsConnected.value) {
      ws.value.send(JSON.stringify({ type: 'join_room', room_id: roomId }))
    }
  }

  function leaveWsRoom(roomId) {
    if (ws.value && wsConnected.value) {
      ws.value.send(JSON.stringify({ type: 'leave_room', room_id: roomId }))
    }
  }

  function setCurrentRoom(room) {
    currentRoom.value = room
    if (room) {
      fetchMessages(room.id)
      joinWsRoom(room.id)
    }
  }

  return {
    rooms, currentRoom, messages, allUsers, loading, error, wsConnected,
    fetchRooms, fetchRoomDetail, fetchMessages, sendMessage,
    createRoom, createPrivateChat, joinRoom, leaveRoom, dissolveRoom,
    fetchAllUsers, searchMessages,
    connectWebSocket, disconnectWebSocket,
    sendTyping, joinWsRoom, leaveWsRoom, setCurrentRoom,
  }
})
