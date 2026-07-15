<template>
  <div class="flex h-[calc(100vh-140px)] bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
    <!-- Left Sidebar -->
    <div class="w-80 border-r border-gray-200 flex flex-col bg-gray-50">
      <!-- Tabs -->
      <div class="flex border-b border-gray-200 bg-white">
        <button v-for="tab in tabs" :key="tab.key" @click="activeTab = tab.key"
          class="flex-1 py-3 text-sm font-medium transition-colors relative"
          :class="activeTab === tab.key ? 'text-blue-600' : 'text-gray-500 hover:text-gray-700'">
          {{ tab.label }}
          <span v-if="tab.key === 'friends' && pendingRequestCount > 0"
            class="absolute top-1 right-1/4 bg-red-500 text-white text-xs rounded-full w-4 h-4 flex items-center justify-center">
            {{ pendingRequestCount }}
          </span>
          <div v-if="activeTab === tab.key" class="absolute bottom-0 left-0 right-0 h-0.5 bg-blue-600"></div>
        </button>
      </div>

      <!-- Search Bar -->
      <div class="p-3 border-b border-gray-200 bg-white">
        <div class="relative">
          <span class="absolute inset-y-0 left-3 flex items-center text-gray-400">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
          </span>
          <input v-model="searchKeyword" class="w-full pl-9 pr-4 py-2 border border-gray-200 rounded-lg bg-gray-50 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            :placeholder="activeTab === 'chats' ? '搜索会话...' : activeTab === 'friends' ? '搜索好友...' : '搜索账号...'"
            @input="handleSearch" />
        </div>
        <div v-if="activeTab === 'chats'" class="flex gap-2 mt-2">
          <button @click="showCreateGroup = true" class="flex-1 flex items-center justify-center gap-1 py-1.5 bg-blue-600 text-white rounded-lg text-xs font-medium hover:bg-blue-700">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
            创建群组
          </button>
          <button @click="showAddFriend = true" class="flex-1 flex items-center justify-center gap-1 py-1.5 border border-gray-200 rounded-lg text-xs text-gray-600 hover:bg-gray-100">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z"/></svg>
            添加好友
          </button>
        </div>
      </div>

      <!-- Content Area -->
      <div class="flex-1 overflow-y-auto">
        <!-- Chats Tab -->
        <div v-if="activeTab === 'chats'">
          <div v-for="room in filteredRooms" :key="room.id" @click="selectRoom(room)"
            class="flex items-center gap-3 px-4 py-3 cursor-pointer transition-colors border-l-4"
            :class="currentRoom && currentRoom.id === room.id ? 'bg-blue-50 border-blue-600' : 'border-transparent hover:bg-gray-100'">
            <div class="w-11 h-11 rounded-full flex items-center justify-center text-white font-bold text-sm flex-shrink-0"
              :class="room.room_type === 'group' ? 'bg-purple-500' : 'bg-blue-500'">
              {{ room.display_name ? room.display_name.charAt(0) : '?' }}
            </div>
            <div class="flex-1 min-w-0">
              <div class="flex items-center justify-between">
                <p class="text-sm font-semibold text-gray-900 truncate">{{ room.display_name || room.name || '私聊' }}</p>
                <span class="text-xs text-gray-400 ml-2 flex-shrink-0">{{ formatTime(room.last_message_time) }}</span>
              </div>
              <div class="flex items-center justify-between mt-0.5">
                <p class="text-xs text-gray-500 truncate flex-1">
                  <span v-if="room.last_message_type === 'file'" class="text-blue-500">[文件]</span>
                  <span v-else-if="room.last_message_type === 'image'" class="text-green-500">[图片]</span>
                  {{ room.last_message || (room.room_type === 'group' ? '暂无消息' : '开始聊天') }}
                </p>
                <span v-if="room.unread_count > 0" class="ml-2 bg-red-500 text-white text-xs rounded-full min-w-[18px] h-[18px] flex items-center justify-center px-1 flex-shrink-0">
                  {{ room.unread_count > 99 ? '99+' : room.unread_count }}
                </span>
              </div>
            </div>
          </div>
          <div v-if="rooms.length === 0" class="flex flex-col items-center justify-center h-full text-gray-400 py-12">
            <svg class="w-16 h-16 mb-3 opacity-30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/></svg>
            <p class="text-sm">暂无会话</p>
            <p class="text-xs opacity-70 mt-1">添加好友或创建群组开始聊天</p>
          </div>
        </div>

        <!-- Friends Tab -->
        <div v-if="activeTab === 'friends'">
          <div v-if="pendingRequests.length > 0" class="border-b border-gray-200">
            <div class="px-4 py-2 bg-amber-50 text-xs font-medium text-amber-700">好友请求 ({{ pendingRequests.length }})</div>
            <div v-for="req in pendingRequests" :key="req.id" class="flex items-center gap-3 px-4 py-3 border-b border-gray-100">
              <div class="w-10 h-10 rounded-full bg-amber-500 flex items-center justify-center text-white text-sm font-bold flex-shrink-0">
                {{ req.from_user_name.charAt(0) }}
              </div>
              <div class="flex-1 min-w-0">
                <p class="text-sm font-medium text-gray-900">{{ req.from_user_name }}</p>
                <p class="text-xs text-gray-500 truncate">{{ req.message || '请求添加你为好友' }}</p>
              </div>
              <div class="flex gap-1 flex-shrink-0">
                <button @click="handleFriendRequest(req.id, 'accept')" class="px-2 py-1 bg-blue-600 text-white text-xs rounded hover:bg-blue-700">同意</button>
                <button @click="handleFriendRequest(req.id, 'reject')" class="px-2 py-1 border border-gray-300 text-gray-600 text-xs rounded hover:bg-gray-100">拒绝</button>
              </div>
            </div>
          </div>
          <div v-for="friend in filteredFriends" :key="friend.friend_id" class="flex items-center gap-3 px-4 py-3 hover:bg-gray-100 cursor-pointer transition-colors" @click="startPrivateChat(friend.friend_id)">
            <div class="relative">
              <div class="w-11 h-11 rounded-full bg-green-500 flex items-center justify-center text-white text-sm font-bold flex-shrink-0">
                {{ friend.friend_name.charAt(0) }}
              </div>
              <div v-if="friend.is_online" class="absolute bottom-0 right-0 w-3 h-3 bg-green-400 border-2 border-white rounded-full"></div>
            </div>
            <div class="flex-1 min-w-0">
              <p class="text-sm font-semibold text-gray-900">{{ friend.friend_name }}</p>
              <p class="text-xs text-gray-400">{{ friend.friend_username }}</p>
            </div>
            <button @click.stop="handleDeleteFriend(friend.friend_id)" class="p-1 text-gray-300 hover:text-red-500" title="删除好友">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
            </button>
          </div>
          <div v-if="friends.length === 0 && pendingRequests.length === 0" class="flex flex-col items-center justify-center h-full text-gray-400 py-12">
            <svg class="w-16 h-16 mb-3 opacity-30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
            <p class="text-sm">暂无好友</p>
            <p class="text-xs opacity-70 mt-1">搜索用户添加好友</p>
          </div>
        </div>

        <!-- Discover Tab -->
        <div v-if="activeTab === 'discover'">
          <div v-for="user in filteredSearchUsers" :key="user.id" class="flex items-center gap-3 px-4 py-3 hover:bg-gray-100 transition-colors">
            <div class="w-11 h-11 rounded-full bg-indigo-500 flex items-center justify-center text-white text-sm font-bold flex-shrink-0">
              {{ user.name.charAt(0) }}
            </div>
            <div class="flex-1 min-w-0">
              <p class="text-sm font-semibold text-gray-900">{{ user.name }}</p>
              <p class="text-xs text-gray-400">{{ user.username }}</p>
            </div>
            <button v-if="!user.is_friend" @click="handleSendFriendRequest(user.id)"
              class="px-3 py-1 bg-blue-600 text-white text-xs rounded-lg hover:bg-blue-700 flex-shrink-0">
              添加好友
            </button>
            <template v-else>
              <button @click="startPrivateChat(user.id)"
                class="px-3 py-1 border border-blue-600 text-blue-600 text-xs rounded-lg hover:bg-blue-50 flex-shrink-0">
                发消息
              </button>
              <span class="text-xs text-green-600 flex-shrink-0">已是好友</span>
            </template>
          </div>
          <div v-if="allUsers.length === 0 && searchKeyword" class="text-center text-gray-400 text-sm py-6">未找到用户</div>
          <div v-if="allUsers.length === 0 && !searchKeyword" class="text-center text-gray-400 text-sm py-6">加载中...</div>
        </div>
      </div>
    </div>

    <!-- Right: Chat Window -->
    <div class="flex-1 flex flex-col">
      <template v-if="currentRoom">
        <!-- Chat Header -->
        <div class="h-14 px-5 flex items-center justify-between border-b border-gray-200 bg-white">
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 rounded-full flex items-center justify-center text-white font-bold text-sm"
              :class="currentRoom.room_type === 'group' ? 'bg-purple-500' : 'bg-blue-500'">
              {{ (currentRoom.display_name || currentRoom.name || '?').charAt(0) }}
            </div>
            <div>
              <h3 class="text-sm font-bold text-gray-900">{{ currentRoom.display_name || currentRoom.name || '私聊' }}</h3>
              <p class="text-xs text-gray-400">{{ currentRoom.room_type === 'group' ? `${currentRoom.member_count} 名成员` : '单聊' }}</p>
            </div>
          </div>
          <div class="flex items-center gap-1">
            <button v-if="currentRoom.room_type === 'group'" @click="showRoomDetail = true"
              class="p-2 rounded-full hover:bg-gray-100 text-gray-500" title="群信息">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
            </button>
            <button v-if="currentRoom.room_type === 'group'" @click="handleLeaveRoom"
              class="p-2 rounded-full hover:bg-red-50 text-gray-400 hover:text-red-500" title="退出群聊">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"/></svg>
            </button>
          </div>
        </div>

        <!-- Messages Area -->
        <div ref="messagesContainer" class="flex-1 overflow-y-auto p-5 space-y-4 bg-gray-50">
          <div v-for="msg in messages" :key="msg.id" class="flex" :class="msg.sender_id === userId ? 'justify-end' : 'justify-start'">
            <div class="flex gap-2 max-w-[70%]" :class="msg.sender_id === userId ? 'flex-row-reverse' : ''">
              <div class="w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold flex-shrink-0"
                :class="msg.is_digital_employee ? 'bg-purple-500' : (msg.sender_id === userId ? 'bg-blue-500' : 'bg-gray-400')">
                <template v-if="msg.is_digital_employee">🤖</template>
                <template v-else>{{ msg.sender_name.charAt(0) }}</template>
              </div>
              <div>
                <div v-if="msg.sender_id !== userId && currentRoom.room_type === 'group'" class="flex items-center gap-1.5 mb-1 ml-1">
                  <span class="text-xs text-gray-400">{{ msg.sender_name }}</span>
                  <span v-if="msg.is_digital_employee" class="px-1.5 py-0.5 bg-purple-100 text-purple-700 text-[10px] rounded-full font-medium">数字员工</span>
                </div>
                <!-- Text Message -->
                <div v-if="msg.message_type === 'text'"
                  class="px-4 py-2.5 rounded-2xl text-sm whitespace-pre-wrap break-words"
                  :class="msg.sender_id === userId ? 'bg-blue-600 text-white rounded-tr-sm' : (msg.is_digital_employee ? 'bg-purple-50 text-gray-800 border border-purple-200 rounded-tl-sm' : 'bg-white text-gray-800 border border-gray-200 rounded-tl-sm shadow-sm')">
                  {{ msg.content }}<span v-if="streamingMessages[msg.id] !== undefined" class="inline-block w-1.5 h-4 bg-purple-500 animate-pulse ml-0.5 align-middle"></span>
                </div>
                <!-- Emoji Message -->
                <div v-if="msg.message_type === 'emoji'"
                  class="text-5xl"
                  :class="msg.sender_id === userId ? '' : ''">
                  {{ msg.content }}
                </div>
                <!-- Image Message -->
                <div v-if="msg.message_type === 'image'"
                  class="rounded-xl overflow-hidden border"
                  :class="msg.sender_id === userId ? 'border-blue-200' : 'border-gray-200'">
                  <img :src="`http://localhost:8001${msg.file_url}`" class="max-w-[280px] max-h-[200px] object-cover cursor-pointer" @click="previewImage(msg.file_url)" />
                </div>
                <!-- File Message -->
                <div v-if="msg.message_type === 'file'"
                  class="px-4 py-3 rounded-2xl border"
                  :class="msg.sender_id === userId ? 'bg-blue-50 border-blue-200 rounded-tr-sm' : 'bg-white border-gray-200 rounded-tl-sm shadow-sm'">
                  <div class="flex items-center gap-2">
                    <svg class="w-8 h-8 text-blue-500 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>
                    <div class="min-w-0">
                      <p class="text-sm font-medium text-gray-900 truncate">{{ msg.file_name || '文件' }}</p>
                      <p class="text-xs text-gray-400">{{ formatFileSize(msg.file_size) }}</p>
                    </div>
                  </div>
                  <a v-if="msg.file_url" :href="`http://localhost:8001${msg.file_url}`" target="_blank"
                    class="mt-2 inline-block text-xs text-blue-600 hover:text-blue-800 font-medium">
                    下载文件
                  </a>
                </div>
                <!-- Blocked Message -->
                <div v-if="msg.status === 'blocked'"
                  class="px-4 py-2 rounded-xl bg-red-50 border border-red-200 text-xs text-red-500">
                  消息包含违规内容，已被屏蔽
                </div>
                <p class="text-xs text-gray-400 mt-1" :class="msg.sender_id === userId ? 'text-right mr-1' : 'ml-1'">{{ formatTime(msg.created_at) }}</p>
              </div>
            </div>
          </div>
          <div v-if="messages.length === 0" class="flex flex-col items-center justify-center h-full text-gray-400">
            <svg class="w-16 h-16 mb-3 opacity-30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/></svg>
            <p class="text-sm">暂无消息</p>
          </div>
        </div>

        <!-- Input Area -->
        <div class="p-4 border-t border-gray-200 bg-white">
          <div class="flex items-end gap-2">
            <div class="relative">
              <button @click="showEmojiPicker = !showEmojiPicker" class="p-2 text-gray-400 hover:text-yellow-500" title="表情">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.828 14.828a4 4 0 01-5.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
              </button>
              <div v-if="showEmojiPicker" class="absolute bottom-full left-0 mb-2 bg-white border border-gray-200 rounded-xl shadow-lg p-3 w-72 z-50">
                <div class="grid grid-cols-8 gap-1">
                  <button v-for="emoji in emojis" :key="emoji" @click="insertEmoji(emoji)"
                    class="text-xl hover:bg-gray-100 rounded p-1">{{ emoji }}</button>
                </div>
              </div>
            </div>
            <label class="p-2 text-gray-400 hover:text-blue-500 cursor-pointer" title="发送文件/图片">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13"/></svg>
              <input type="file" class="hidden" @change="handleFileUpload" accept="image/*,.pdf,.doc,.docx,.xls,.xlsx,.txt,.zip,.rar" />
            </label>
            <div class="relative flex-1">
              <textarea v-model="inputContent" @keydown.enter.exact.prevent="handleSend" @input="handleInputChange" ref="inputRef"
                class="w-full px-4 py-2.5 border border-gray-200 rounded-xl bg-gray-50 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                placeholder="输入消息... @数字员工名 可触发技能" style="min-height: 42px; max-height: 120px;"></textarea>
              <!-- @提及弹出框 -->
              <div v-if="showMentionPopup && roomEmployees.length > 0" class="absolute bottom-full left-0 mb-2 bg-white border border-gray-200 rounded-xl shadow-lg w-64 z-50 max-h-48 overflow-y-auto">
                <div class="px-3 py-1.5 bg-purple-50 text-xs font-medium text-purple-700 sticky top-0">@数字员工</div>
                <button v-for="emp in filteredRoomEmployees" :key="emp.id" @click="selectMention(emp)"
                  class="w-full flex items-center gap-2 px-3 py-2 hover:bg-gray-50 text-left border-b border-gray-100 last:border-0">
                  <div class="w-7 h-7 rounded-full bg-purple-100 flex items-center justify-center text-purple-600 flex-shrink-0">🤖</div>
                  <div><p class="text-sm text-gray-900">{{ emp.name }}</p><p class="text-xs text-purple-500">数字员工</p></div>
                </button>
              </div>
            </div>
            <button @click="handleSend" :disabled="!inputContent.trim() || sending"
              class="px-5 py-2.5 bg-blue-600 text-white rounded-xl text-sm font-bold hover:bg-blue-700 disabled:opacity-50 flex-shrink-0">
              发送
            </button>
          </div>
          <p v-if="sendError" class="text-xs text-red-500 mt-1.5">{{ sendError }}</p>
          <p v-if="uploading" class="text-xs text-blue-500 mt-1.5">文件上传中...</p>
        </div>
      </template>

      <div v-else class="flex-1 flex flex-col items-center justify-center text-gray-400">
        <svg class="w-24 h-24 mb-4 opacity-20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/></svg>
        <p class="text-lg text-gray-400">选择一个会话开始聊天</p>
      </div>
    </div>

    <!-- Create Group Dialog -->
    <div v-if="showCreateGroup" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50" @click.self="showCreateGroup = false">
      <div class="bg-white rounded-xl shadow-2xl w-[480px] max-h-[80vh] flex flex-col">
        <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h3 class="text-base font-bold text-gray-900">创建群组</h3>
          <button @click="showCreateGroup = false" class="p-1 rounded-full hover:bg-gray-100"><svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>
        <div class="p-6 flex-1 overflow-y-auto">
          <div class="mb-4">
            <label class="block text-sm text-gray-600 mb-1.5">群组名称</label>
            <input v-model="newGroup.name" class="w-full px-4 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="请输入群组名称" />
          </div>
          <div class="mb-4">
            <label class="block text-sm text-gray-600 mb-1.5">群组描述（可选）</label>
            <textarea v-model="newGroup.description" class="w-full px-4 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none" rows="2" placeholder="请输入群组描述"></textarea>
          </div>
          <div>
            <label class="block text-sm text-gray-600 mb-1.5">选择成员</label>
            <div v-if="allUsers.length === 0 && digitalEmployees.length === 0" class="text-center text-gray-400 text-sm py-4">暂无可选用户</div>
            <div v-else class="border border-gray-200 rounded-lg max-h-48 overflow-y-auto">
              <div v-if="digitalEmployees.length > 0" class="border-b border-gray-200">
                <div class="px-4 py-1.5 bg-purple-50 text-xs font-medium text-purple-700 sticky top-0">数字员工</div>
                <label v-for="emp in digitalEmployees" :key="'emp_'+emp.id" class="flex items-center gap-3 px-4 py-2.5 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-0">
                  <input type="checkbox" :value="emp.id" v-model="newGroup.employeeIds" class="rounded border-gray-300 text-purple-600" />
                  <div class="w-8 h-8 rounded-full bg-purple-100 flex items-center justify-center text-purple-600 text-xs font-bold">🤖</div>
                  <div><p class="text-sm text-gray-900">{{ emp.name }}</p><p class="text-xs text-purple-500">数字员工</p></div>
                </label>
              </div>
              <div v-if="allUsers.length > 0">
                <div class="px-4 py-1.5 bg-blue-50 text-xs font-medium text-blue-700 sticky top-0">用户</div>
                <label v-for="user in allUsers" :key="user.id" class="flex items-center gap-3 px-4 py-2.5 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-0">
                  <input type="checkbox" :value="user.id" v-model="newGroup.memberIds" class="rounded border-gray-300 text-blue-600" />
                  <div class="w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 text-xs font-bold">{{ user.name.charAt(0) }}</div>
                  <div><p class="text-sm text-gray-900">{{ user.name }}</p><p class="text-xs text-gray-400">{{ user.username }}</p></div>
                </label>
              </div>
            </div>
          </div>
        </div>
        <div class="px-6 py-4 border-t border-gray-200 flex justify-end gap-2">
          <button @click="showCreateGroup = false" class="px-5 py-2 border border-gray-200 rounded-lg text-sm text-gray-600 hover:bg-gray-50">取消</button>
          <button @click="handleCreateGroup" :disabled="!newGroup.name.trim() || loading" class="px-5 py-2 bg-blue-600 text-white rounded-lg text-sm font-bold hover:bg-blue-700 disabled:opacity-50">{{ loading ? '创建中...' : '创建' }}</button>
        </div>
      </div>
    </div>

    <!-- Add Friend Dialog -->
    <div v-if="showAddFriend" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50" @click.self="showAddFriend = false">
      <div class="bg-white rounded-xl shadow-2xl w-[400px] flex flex-col">
        <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h3 class="text-base font-bold text-gray-900">添加好友</h3>
          <button @click="showAddFriend = false" class="p-1 rounded-full hover:bg-gray-100"><svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>
        <div class="p-6">
          <div class="relative mb-4">
            <span class="absolute inset-y-0 left-3 flex items-center text-gray-400"><svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg></span>
            <input v-model="friendSearchKeyword" class="w-full pl-9 pr-4 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="搜索账号或姓名..." @input="handleFriendSearch" />
          </div>
          <div class="space-y-2 max-h-64 overflow-y-auto">
            <div v-for="user in friendSearchResults" :key="user.id" class="flex items-center gap-3 p-3 hover:bg-gray-50 rounded-lg">
              <div class="w-10 h-10 rounded-full bg-indigo-500 flex items-center justify-center text-white text-sm font-bold">{{ user.name.charAt(0) }}</div>
              <div class="flex-1 min-w-0"><p class="text-sm font-medium text-gray-900">{{ user.name }}</p><p class="text-xs text-gray-400">{{ user.username }}</p></div>
              <button v-if="!user.is_friend" @click="handleSendFriendRequest(user.id)" class="px-3 py-1.5 bg-blue-600 text-white text-xs rounded-lg hover:bg-blue-700">添加</button>
              <span v-else class="text-xs text-green-600 font-medium">已是好友</span>
            </div>
            <div v-if="friendSearchKeyword && friendSearchResults.length === 0" class="text-center text-gray-400 text-sm py-6">未找到用户</div>
            <div v-if="!friendSearchKeyword" class="text-center text-gray-400 text-sm py-6">请输入关键词搜索</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Room Detail Dialog -->
    <div v-if="showRoomDetail && roomDetail" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50" @click.self="showRoomDetail = false">
      <div class="bg-white rounded-xl shadow-2xl w-[480px] max-h-[80vh] flex flex-col">
        <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h3 class="text-base font-bold text-gray-900">群组信息</h3>
          <button @click="showRoomDetail = false" class="p-1 rounded-full hover:bg-gray-100"><svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>
        <div class="p-6 flex-1 overflow-y-auto">
          <div class="text-center mb-6">
            <div class="w-16 h-16 rounded-full bg-purple-500 flex items-center justify-center text-white mx-auto mb-3">
              <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
            </div>
            <h4 class="text-base font-bold text-gray-900">{{ roomDetail.room.name }}</h4>
            <p v-if="roomDetail.room.description" class="text-sm text-gray-500 mt-1">{{ roomDetail.room.description }}</p>
            <!-- 群管理和文件管理入口 -->
            <div class="flex justify-center gap-2 mt-4">
              <button v-if="isRoomAdmin" @click="openGroupManage"
                class="px-4 py-1.5 bg-purple-600 text-white text-xs rounded-lg hover:bg-purple-700 flex items-center gap-1">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
                群管理
              </button>
              <button @click="openFileManage"
                class="px-4 py-1.5 bg-blue-600 text-white text-xs rounded-lg hover:bg-blue-700 flex items-center gap-1">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"/></svg>
                文件管理
              </button>
            </div>
          </div>
          <div class="mb-6">
            <div class="flex items-center justify-between mb-3">
              <h5 class="text-sm font-bold text-gray-700">群成员 ({{ roomDetail.member_count }})</h5>
              <button @click="showInviteMembers = true" class="px-3 py-1 bg-blue-600 text-white text-xs rounded-lg hover:bg-blue-700">邀请成员</button>
            </div>
            <div class="space-y-2">
              <div v-for="member in roomDetail.members" :key="member.id" class="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                <div class="w-9 h-9 rounded-full flex items-center justify-center text-white text-xs font-bold" :class="member.is_digital_employee ? 'bg-purple-500' : (member.role === 'owner' ? 'bg-amber-500' : member.role === 'admin' ? 'bg-blue-500' : 'bg-gray-400')">
                  <template v-if="member.is_digital_employee">🤖</template>
                  <template v-else>{{ member.user_name.charAt(0) }}</template>
                </div>
                <div class="flex-1">
                  <div class="flex items-center gap-1.5">
                    <p class="text-sm text-gray-900">{{ member.user_name }}</p>
                    <span v-if="member.is_digital_employee" class="px-1.5 py-0.5 bg-purple-100 text-purple-700 text-[10px] rounded-full font-medium">数字员工</span>
                  </div>
                  <p class="text-xs text-gray-400">{{ member.is_digital_employee ? 'AI助手' : member.user_username }}</p>
                </div>
                <span class="px-2 py-0.5 rounded-full text-xs font-medium" :class="member.role === 'owner' ? 'bg-amber-100 text-amber-700' : member.role === 'admin' ? 'bg-blue-100 text-blue-700' : 'bg-gray-200 text-gray-600'">{{ member.role === 'owner' ? '群主' : member.role === 'admin' ? '管理员' : '成员' }}</span>
                <div v-if="isRoomOwner && member.role !== 'owner'" class="flex gap-1">
                  <button v-if="member.role !== 'admin'" @click="handleSetAdmin(member.user_id)" class="px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded hover:bg-blue-200">设为管理员</button>
                  <button v-else @click="handleRemoveAdmin(member.user_id)" class="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded hover:bg-gray-200">取消管理员</button>
                  <button @click="handleKickMember(member.user_id)" class="px-2 py-1 text-xs bg-red-100 text-red-700 rounded hover:bg-red-200">踢出</button>
                </div>
              </div>
            </div>
          </div>
          <button v-if="isRoomOwner" @click="showDissolveConfirm = true" class="w-full flex items-center justify-center gap-2 px-4 py-2.5 border border-red-300 text-red-600 rounded-lg text-sm hover:bg-red-50">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
            解散群组
          </button>
        </div>
      </div>
    </div>

    <!-- Invite Members Dialog -->
    <div v-if="showInviteMembers" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50" @click.self="showInviteMembers = false">
      <div class="bg-white rounded-xl shadow-2xl w-[400px] flex flex-col">
        <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h3 class="text-base font-bold text-gray-900">邀请成员</h3>
          <button @click="showInviteMembers = false" class="p-1 rounded-full hover:bg-gray-100"><svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>
        <div class="p-6">
          <div v-if="inviteUsers.length === 0 && inviteEmployees.length === 0" class="text-center text-gray-400 text-sm py-4">没有可邀请的用户或数字员工</div>
          <div v-else class="border border-gray-200 rounded-lg max-h-64 overflow-y-auto">
            <div v-if="inviteEmployees.length > 0" class="border-b border-gray-200">
              <div class="px-4 py-1.5 bg-purple-50 text-xs font-medium text-purple-700 sticky top-0">数字员工</div>
              <label v-for="emp in inviteEmployees" :key="'inv_emp_'+emp.id" class="flex items-center gap-3 px-4 py-2.5 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-0">
                <input type="checkbox" :value="'emp_'+emp.id" v-model="inviteMemberIds" class="rounded border-gray-300 text-purple-600" />
                <div class="w-8 h-8 rounded-full bg-purple-100 flex items-center justify-center text-purple-600 text-xs font-bold">🤖</div>
                <div><p class="text-sm text-gray-900">{{ emp.name }}</p><p class="text-xs text-purple-500">数字员工</p></div>
              </label>
            </div>
            <div v-if="inviteUsers.length > 0">
              <div class="px-4 py-1.5 bg-blue-50 text-xs font-medium text-blue-700 sticky top-0">用户</div>
              <label v-for="user in inviteUsers" :key="user.id" class="flex items-center gap-3 px-4 py-2.5 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-0">
                <input type="checkbox" :value="user.id" v-model="inviteMemberIds" class="rounded border-gray-300 text-blue-600" />
                <div class="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 text-xs font-bold">{{ user.name.charAt(0) }}</div>
                <div><p class="text-sm text-gray-900">{{ user.name }}</p><p class="text-xs text-gray-400">{{ user.username }}</p></div>
              </label>
            </div>
          </div>
        </div>
        <div class="px-6 py-4 border-t border-gray-200 flex justify-end gap-2">
          <button @click="showInviteMembers = false" class="px-5 py-2 border border-gray-200 rounded-lg text-sm text-gray-600 hover:bg-gray-50">取消</button>
          <button @click="handleInviteMembers" :disabled="inviteMemberIds.length === 0" class="px-5 py-2 bg-blue-600 text-white rounded-lg text-sm font-bold hover:bg-blue-700 disabled:opacity-50">邀请</button>
        </div>
      </div>
    </div>

    <!-- Dissolve Confirm -->
    <div v-if="showDissolveConfirm" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50" @click.self="showDissolveConfirm = false">
      <div class="bg-white rounded-xl shadow-2xl w-[360px] p-6 text-center">
        <svg class="w-12 h-12 text-red-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.834-1.964-.834-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z"/></svg>
        <h4 class="text-base font-bold text-gray-900 mb-2">确认解散群组？</h4>
        <p class="text-sm text-gray-500 mb-6">解散后所有聊天记录将保留，但群组将无法恢复。</p>
        <div class="flex gap-3 justify-center">
          <button @click="showDissolveConfirm = false" class="px-5 py-2 border border-gray-200 rounded-lg text-sm text-gray-600 hover:bg-gray-50">取消</button>
          <button @click="handleDissolveRoom" class="px-5 py-2 bg-red-600 text-white rounded-lg text-sm font-bold hover:bg-red-700">确认解散</button>
        </div>
      </div>
    </div>

    <!-- Image Preview -->
    <div v-if="previewImageUrl" class="fixed inset-0 bg-black/80 flex items-center justify-center z-50" @click="previewImageUrl = null">
      <img :src="`http://localhost:8001${previewImageUrl}`" class="max-w-[90vw] max-h-[90vh] object-contain" />
    </div>

    <!-- 群管理弹窗（仅群主/管理员可见） -->
    <div v-if="showGroupManage && roomDetail" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50" @click.self="showGroupManage = false">
      <div class="bg-white rounded-xl shadow-2xl w-[640px] max-h-[85vh] flex flex-col">
        <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <div class="flex items-center gap-2">
            <svg class="w-5 h-5 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
            <h3 class="text-base font-bold text-gray-900">群管理 · {{ roomDetail.room.name }}</h3>
          </div>
          <button @click="showGroupManage = false" class="p-1 rounded-full hover:bg-gray-100"><svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>

        <!-- Tabs -->
        <div class="flex border-b border-gray-200 px-6">
          <button v-for="t in [{key:'info',label:'群信息'},{key:'announcement',label:'群公告'},{key:'status',label:'群状态'},{key:'members',label:'成员管理'}]" :key="t.key" @click="groupManageTab = t.key"
            class="px-4 py-2.5 text-sm font-medium relative" :class="groupManageTab === t.key ? 'text-purple-600' : 'text-gray-500 hover:text-gray-700'">
            {{ t.label }}
            <div v-if="groupManageTab === t.key" class="absolute bottom-0 left-0 right-0 h-0.5 bg-purple-600"></div>
          </button>
        </div>

        <div class="flex-1 overflow-y-auto p-6">
          <!-- 群信息 Tab -->
          <div v-if="groupManageTab === 'info'" class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
              <div class="p-3 bg-gray-50 rounded-lg">
                <p class="text-xs text-gray-500">群组ID</p>
                <p class="text-sm font-medium text-gray-900 mt-1">{{ roomDetail.room.id }}</p>
              </div>
              <div class="p-3 bg-gray-50 rounded-lg">
                <p class="text-xs text-gray-500">创建时间</p>
                <p class="text-sm font-medium text-gray-900 mt-1">{{ roomDetail.room.created_at || '-' }}</p>
              </div>
              <div class="p-3 bg-gray-50 rounded-lg">
                <p class="text-xs text-gray-500">成员数</p>
                <p class="text-sm font-medium text-gray-900 mt-1">{{ roomDetail.member_count }} 人</p>
              </div>
              <div class="p-3 bg-gray-50 rounded-lg">
                <p class="text-xs text-gray-500">消息数</p>
                <p class="text-sm font-medium text-gray-900 mt-1">{{ roomDetail.message_count || 0 }} 条</p>
              </div>
            </div>
            <div class="p-3 bg-gray-50 rounded-lg">
              <p class="text-xs text-gray-500">群描述</p>
              <p class="text-sm text-gray-900 mt-1">{{ roomDetail.room.description || '暂无描述' }}</p>
            </div>
            <div class="p-3 bg-amber-50 rounded-lg border border-amber-200">
              <p class="text-xs text-amber-700">当前状态</p>
              <p class="text-sm font-medium text-amber-900 mt-1">
                <span class="px-2 py-0.5 rounded-full text-xs" :class="{
                  'bg-green-100 text-green-700': roomDetail.room.status === 'active',
                  'bg-yellow-100 text-yellow-700': roomDetail.room.status === 'restricted',
                  'bg-red-100 text-red-700': roomDetail.room.status === 'banned',
                }">{{ {active:'正常',restricted:'受限',banned:'封禁'}[roomDetail.room.status] || roomDetail.room.status }}</span>
              </p>
            </div>
          </div>

          <!-- 群公告 Tab -->
          <div v-else-if="groupManageTab === 'announcement'" class="space-y-4">
            <div v-if="roomDetail.room.announcement" class="p-3 bg-blue-50 rounded-lg border border-blue-200">
              <p class="text-xs text-blue-700 font-medium">当前公告</p>
              <p class="text-sm text-gray-900 mt-1">{{ roomDetail.room.announcement }}</p>
              <p class="text-xs text-gray-400 mt-1">发布于：{{ roomDetail.room.announcement_at || '-' }}</p>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">发布新公告</label>
              <textarea v-model="groupAnnouncement" rows="4" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-purple-500" placeholder="请输入群公告内容，将以系统消息形式发送到群聊..."></textarea>
              <p class="text-xs text-gray-400 mt-1">提示：公告将作为系统消息发送到群聊中，所有成员可见</p>
            </div>
            <button @click="handlePublishAnnouncement" class="px-4 py-2 bg-purple-600 text-white text-sm rounded-lg hover:bg-purple-700">发布公告</button>
          </div>

          <!-- 群状态 Tab -->
          <div v-else-if="groupManageTab === 'status'" class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">群组状态</label>
              <div class="space-y-2">
                <label class="flex items-start gap-2 p-3 border rounded-lg cursor-pointer" :class="groupStatusForm.status === 'active' ? 'border-green-500 bg-green-50' : 'border-gray-200'">
                  <input type="radio" v-model="groupStatusForm.status" value="active" class="mt-0.5" />
                  <div>
                    <p class="text-sm font-medium text-gray-900">正常</p>
                    <p class="text-xs text-gray-500">群组正常使用，成员可自由发言</p>
                  </div>
                </label>
                <label class="flex items-start gap-2 p-3 border rounded-lg cursor-pointer" :class="groupStatusForm.status === 'restricted' ? 'border-yellow-500 bg-yellow-50' : 'border-gray-200'">
                  <input type="radio" v-model="groupStatusForm.status" value="restricted" class="mt-0.5" />
                  <div>
                    <p class="text-sm font-medium text-gray-900">受限</p>
                    <p class="text-xs text-gray-500">群组受限，仅管理员可发言</p>
                  </div>
                </label>
                <label class="flex items-start gap-2 p-3 border rounded-lg cursor-pointer" :class="groupStatusForm.status === 'banned' ? 'border-red-500 bg-red-50' : 'border-gray-200'">
                  <input type="radio" v-model="groupStatusForm.status" value="banned" class="mt-0.5" />
                  <div>
                    <p class="text-sm font-medium text-gray-900">封禁</p>
                    <p class="text-xs text-gray-500">群组被封禁，所有成员无法发言</p>
                  </div>
                </label>
              </div>
            </div>
            <div v-if="groupStatusForm.status === 'restricted' || groupStatusForm.status === 'banned'">
              <label class="block text-sm font-medium text-gray-700 mb-2">原因（可选）</label>
              <input v-model="groupStatusForm.ban_reason" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-purple-500" placeholder="请输入封禁/受限原因" />
            </div>
            <div v-if="groupStatusForm.status === 'restricted' || groupStatusForm.status === 'banned'">
              <label class="block text-sm font-medium text-gray-700 mb-2">截止时间（可选）</label>
              <input v-model="groupStatusForm.ban_until" type="datetime-local" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-purple-500" />
            </div>
            <button @click="handleUpdateGroupStatus" class="px-4 py-2 bg-purple-600 text-white text-sm rounded-lg hover:bg-purple-700">更新状态</button>
            <div v-if="isRoomOwner" class="pt-4 border-t border-gray-200">
              <p class="text-xs text-red-600 mb-2">危险操作（仅群主）</p>
              <button @click="handleDissolveGroup" class="px-4 py-2 bg-red-600 text-white text-sm rounded-lg hover:bg-red-700">解散群组</button>
            </div>
          </div>

          <!-- 成员管理 Tab -->
          <div v-else-if="groupManageTab === 'members'" class="space-y-2">
            <div v-for="member in roomDetail.members" :key="member.id" class="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
              <div class="w-9 h-9 rounded-full flex items-center justify-center text-white text-xs font-bold" :class="member.is_digital_employee ? 'bg-purple-500' : (member.role === 'owner' ? 'bg-amber-500' : member.role === 'admin' ? 'bg-blue-500' : 'bg-gray-400')">
                <template v-if="member.is_digital_employee">🤖</template>
                <template v-else>{{ member.user_name.charAt(0) }}</template>
              </div>
              <div class="flex-1">
                <p class="text-sm text-gray-900">{{ member.user_name }}</p>
                <p class="text-xs text-gray-400">{{ member.is_digital_employee ? 'AI助手' : member.user_username }}</p>
              </div>
              <span class="px-2 py-0.5 rounded-full text-xs font-medium" :class="member.role === 'owner' ? 'bg-amber-100 text-amber-700' : member.role === 'admin' ? 'bg-blue-100 text-blue-700' : 'bg-gray-200 text-gray-600'">{{ member.role === 'owner' ? '群主' : member.role === 'admin' ? '管理员' : '成员' }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 文件管理弹窗（群内所有成员可见） -->
    <div v-if="showFileManage && currentRoom" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50" @click.self="showFileManage = false">
      <div class="bg-white rounded-xl shadow-2xl w-[760px] max-h-[85vh] flex flex-col">
        <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <div class="flex items-center gap-2">
            <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"/></svg>
            <h3 class="text-base font-bold text-gray-900">文件管理 · {{ currentRoom.name }}</h3>
          </div>
          <button @click="showFileManage = false" class="p-1 rounded-full hover:bg-gray-100"><svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>

        <!-- 统计信息 -->
        <div v-if="fileManageStats" class="px-6 py-3 bg-gray-50 border-b border-gray-200 grid grid-cols-4 gap-3">
          <div class="text-center">
            <p class="text-xs text-gray-500">文件总数</p>
            <p class="text-lg font-bold text-blue-600">{{ fileManageStats.total_files }}</p>
          </div>
          <div class="text-center">
            <p class="text-xs text-gray-500">总大小</p>
            <p class="text-lg font-bold text-green-600">{{ formatFileSize(fileManageStats.total_size) }}</p>
          </div>
          <div class="text-center">
            <p class="text-xs text-gray-500">去重节省</p>
            <p class="text-lg font-bold text-purple-600">{{ fileManageStats.dedup_count }}</p>
          </div>
          <div class="text-center">
            <p class="text-xs text-gray-500">引用次数</p>
            <p class="text-lg font-bold text-amber-600">{{ fileManageStats.total_ref }}</p>
          </div>
        </div>

        <!-- 搜索栏 -->
        <div class="px-6 py-3 border-b border-gray-200 flex items-center gap-2">
          <input v-model="fileManageKeyword" @keyup.enter="handleFileSearch" class="flex-1 px-3 py-1.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="搜索文件名..." />
          <button @click="handleFileSearch" class="px-3 py-1.5 bg-blue-600 text-white text-xs rounded-lg hover:bg-blue-700">搜索</button>
          <button @click="fileManageKeyword = ''; handleFileSearch()" class="px-3 py-1.5 border border-gray-200 text-gray-600 text-xs rounded-lg hover:bg-gray-50">重置</button>
        </div>

        <!-- 文件列表 -->
        <div class="flex-1 overflow-y-auto p-6">
          <div v-if="fileManageLoading" class="text-center py-12 text-gray-400 text-sm">加载中...</div>
          <div v-else-if="fileManageList.length === 0" class="text-center py-12 text-gray-400 text-sm">
            <svg class="w-12 h-12 mx-auto mb-2 opacity-30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"/></svg>
            <p>暂无文件</p>
          </div>
          <div v-else class="space-y-2">
            <div v-for="file in fileManageList" :key="file.id" class="flex items-center gap-3 p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
              <div class="w-10 h-10 rounded-lg bg-white flex items-center justify-center text-xl flex-shrink-0">{{ getFileIcon(file.file_ext) }}</div>
              <div class="flex-1 min-w-0">
                <p class="text-sm font-medium text-gray-900 truncate">{{ file.file_name }}</p>
                <div class="flex items-center gap-3 text-xs text-gray-500 mt-0.5">
                  <span>{{ formatFileSize(file.file_size) }}</span>
                  <span>·</span>
                  <span>{{ file.sender_name }}</span>
                  <span>·</span>
                  <span>{{ file.sent_at }}</span>
                  <span v-if="file.ref_count > 1" class="text-purple-500">· 去重{{ file.ref_count }}次</span>
                </div>
              </div>
              <a :href="`${API_BASE}${file.url}`" download class="px-3 py-1.5 bg-blue-100 text-blue-700 text-xs rounded-lg hover:bg-blue-200 flex-shrink-0">下载</a>
              <button v-if="isRoomAdmin || file.sender_name === userStore.userInfo?.name" @click="handleDeleteFile(file.id, file.file_name)" class="px-3 py-1.5 bg-red-100 text-red-700 text-xs rounded-lg hover:bg-red-200 flex-shrink-0">删除</button>
            </div>
          </div>
        </div>

        <!-- 分页 -->
        <div v-if="fileManageTotal > 20" class="px-6 py-3 border-t border-gray-200 flex items-center justify-between">
          <p class="text-xs text-gray-500">共 {{ fileManageTotal }} 个文件</p>
          <div class="flex gap-2">
            <button @click="fileManagePrevPage" :disabled="fileManagePage === 1" class="px-3 py-1 border border-gray-200 text-xs rounded-lg disabled:opacity-50 hover:bg-gray-50">上一页</button>
            <span class="px-3 py-1 text-xs text-gray-600">第 {{ fileManagePage }} 页</span>
            <button @click="fileManageNextPage" :disabled="fileManagePage * 20 >= fileManageTotal" class="px-3 py-1 border border-gray-200 text-xs rounded-lg disabled:opacity-50 hover:bg-gray-50">下一页</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, onUnmounted, watch } from 'vue'
import { useUserStore } from '../stores/user'

const API_BASE = 'http://localhost:8001'
const userStore = useUserStore()
const userId = computed(() => userStore.userInfo?.id)
const token = () => sessionStorage.getItem('user_token') || ''

const activeTab = ref('chats')
const tabs = [
  { key: 'chats', label: '会话' },
  { key: 'friends', label: '好友' },
  { key: 'discover', label: '发现' },
]

const rooms = ref([])
const currentRoom = ref(null)
const messages = ref([])
const friends = ref([])
const pendingRequests = ref([])
const allUsers = ref([])
const roomDetail = ref(null)
const loading = ref(false)
const sending = ref(false)
const uploading = ref(false)

const inputContent = ref('')
const sendError = ref('')
const searchKeyword = ref('')
const friendSearchKeyword = ref('')
const friendSearchResults = ref([])
const messagesContainer = ref(null)
const previewImageUrl = ref(null)

const showCreateGroup = ref(false)
const showAddFriend = ref(false)
const showRoomDetail = ref(false)
const showDissolveConfirm = ref(false)
const showEmojiPicker = ref(false)
const showInviteMembers = ref(false)
const inviteMemberIds = ref([])

// 群管理 & 文件管理
const showGroupManage = ref(false)
const showFileManage = ref(false)
const groupManageTab = ref('info')  // info/announcement/status
const groupAnnouncement = ref('')
const groupStatusForm = ref({ status: 'active', ban_reason: '', ban_until: '' })
const fileManageList = ref([])
const fileManageStats = ref(null)
const fileManageLoading = ref(false)
const fileManageKeyword = ref('')
const fileManagePage = ref(1)
const fileManageTotal = ref(0)

const newGroup = ref({ name: '', description: '', memberIds: [], employeeIds: [] })

const emojis = ['😀','😂','🤣','😊','😍','🥰','😘','','🤔','😎','😢','😭','😡','👍','','👏','','💪','🤝','❤️','💔','💕','⭐','✅','❌','💯','','📌','🔥','','📄','💡','🔔','🎉','🌟','','🤗','😏','😴','🥺','😤','👀','💬','📢','🎵','🌈','☀️','']

// 数字员工相关
const digitalEmployees = ref([])
const showMentionPopup = ref(false)
const mentionSearch = ref('')
const mentionPosition = ref({ start: 0 })
const streamingMessages = ref({})  // msgId -> 正在流式生成的文本

const pendingRequestCount = computed(() => pendingRequests.value.length)

const filteredRooms = computed(() => {
  if (!searchKeyword.value) return rooms.value
  const kw = searchKeyword.value.toLowerCase()
  return rooms.value.filter(r => (r.display_name || r.name || '').toLowerCase().includes(kw))
})

const filteredFriends = computed(() => {
  if (!searchKeyword.value) return friends.value
  const kw = searchKeyword.value.toLowerCase()
  return friends.value.filter(f => f.friend_name.toLowerCase().includes(kw) || f.friend_username.toLowerCase().includes(kw))
})

const filteredSearchUsers = computed(() => {
  if (!searchKeyword.value) return allUsers.value
  const kw = searchKeyword.value.toLowerCase()
  return allUsers.value.filter(u => u.name.toLowerCase().includes(kw) || u.username.toLowerCase().includes(kw))
})

const isRoomOwner = computed(() => {
  if (!roomDetail.value || !userId.value) return false
  return roomDetail.value.members.some(m => m.user_id === userId.value && m.role === 'owner')
})

const isRoomAdmin = computed(() => {
  if (!roomDetail.value || !userId.value) return false
  return roomDetail.value.members.some(m => m.user_id === userId.value && (m.role === 'owner' || m.role === 'admin'))
})

const inviteUsers = computed(() => {
  if (!roomDetail.value) return []
  const memberIds = new Set(roomDetail.value.members.map(m => m.user_id))
  return allUsers.value.filter(u => !memberIds.has(u.id) && !u.username.startsWith('employee_'))
})

// 群聊中的数字员工成员
const roomEmployees = computed(() => {
  if (!roomDetail.value) return []
  const result = []
  for (const m of roomDetail.value.members) {
    if (m.is_digital_employee && m.employee_id) {
      const emp = digitalEmployees.value.find(e => e.id === m.employee_id)
      if (emp) result.push(emp)
    }
  }
  return result
})

// 可邀请的数字员工（不在群中的）
const inviteEmployees = computed(() => {
  if (!roomDetail.value) return digitalEmployees.value
  const memberEmployeeIds = new Set(
    roomDetail.value.members.filter(m => m.is_digital_employee).map(m => m.employee_id)
  )
  return digitalEmployees.value.filter(e => !memberEmployeeIds.has(e.id))
})

// 过滤后的群内数字员工（用于@提及搜索）
const filteredRoomEmployees = computed(() => {
  if (!mentionSearch.value) return roomEmployees.value
  const kw = mentionSearch.value.toLowerCase()
  return roomEmployees.value.filter(e => e.name.toLowerCase().includes(kw))
})

async function apiGet(url) {
  const res = await fetch(`${API_BASE}${url}`, { headers: { 'Authorization': `Bearer ${token()}` } })
  return res.json()
}
async function apiPost(url, body) {
  const res = await fetch(`${API_BASE}${url}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token()}` },
    body: JSON.stringify(body)
  })
  return res.json()
}
async function apiDelete(url) {
  const res = await fetch(`${API_BASE}${url}`, { headers: { 'Authorization': `Bearer ${token()}` } })
  return res.json()
}

async function loadRooms() {
  const data = await apiGet('/api/chat/rooms')
  if (data.code === 200) rooms.value = data.data.rooms
}

async function loadFriends() {
  const data = await apiGet('/api/chat/friends')
  if (data.code === 200) friends.value = data.data.friends
}

async function loadPendingRequests() {
  const data = await apiGet('/api/chat/friends/requests')
  if (data.code === 200) pendingRequests.value = data.data.requests
}

async function loadAllUsers() {
  const data = await apiGet('/api/chat/users')
  if (data.code === 200) allUsers.value = data.data.users
}

async function loadDigitalEmployees() {
  const data = await apiGet('/api/chat/digital-employees')
  if (data.code === 200) digitalEmployees.value = data.data.items || []
}

async function loadMessages(roomId) {
  const data = await apiGet(`/api/chat/rooms/${roomId}/messages?limit=100`)
  if (data.code === 200) messages.value = data.data.messages.reverse()
}

async function loadRoomDetail(roomId) {
  const data = await apiGet(`/api/chat/rooms/${roomId}`)
  if (data.code === 200) roomDetail.value = data.data
}

async function selectRoom(room) {
  // 离开之前的房间
  if (currentRoom.value && ws && wsAuthenticated) {
    ws.send(JSON.stringify({ type: 'leave_room', room_id: currentRoom.value.id }))
  }
  currentRoom.value = room
  sendError.value = ''
  await loadMessages(room.id)
  await loadRoomDetail(room.id)
  // 通过WebSocket加入房间
  if (ws && wsAuthenticated) {
    ws.send(JSON.stringify({ type: 'join_room', room_id: room.id }))
  }
  await nextTick()
  scrollToBottom()
  // 刷新房间列表以清除未读数
  await loadRooms()
}

function scrollToBottom() {
  if (messagesContainer.value) {
    nextTick(() => { messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight })
  }
}

watch(messages, () => scrollToBottom(), { deep: true })

async function handleSend() {
  const content = inputContent.value.trim()
  if (!content || !currentRoom.value || sending.value) return
  sending.value = true
  sendError.value = ''

  // 前端立即显示消息
  const tempMsg = {
    id: Date.now(),
    room_id: currentRoom.value.id,
    sender_id: userId.value,
    sender_name: userStore.userInfo?.name || '我',
    content: content,
    message_type: 'text',
    status: 'normal',
    created_at: new Date().toISOString(),
  }
  messages.value.push(tempMsg)

  const data = await apiPost('/api/chat/messages', {
    room_id: currentRoom.value.id, content, message_type: 'text'
  })

  if (data.code === 200) {
    // 替换临时消息为真实消息
    const idx = messages.value.findIndex(m => m.id === tempMsg.id)
    if (idx !== -1) messages.value.splice(idx, 1, data.data.message)

    const room = rooms.value.find(r => r.id === currentRoom.value.id)
    if (room) { room.last_message = content; room.last_message_time = data.data.message.created_at }

    if (data.data.review_status === 'blocked') {
      sendError.value = '消息包含违规内容，已被自动撤回'
      const msgIdx = messages.value.findIndex(m => m.id === data.data.message.id)
      if (msgIdx !== -1) messages.value[msgIdx].status = 'blocked'
    }

    // 清空输入栏（在触发流式响应之前）
    inputContent.value = ''
    sending.value = false

    // 检测是否@了数字员工，触发流式响应（不阻塞输入栏清空）
    handleMentionDigitalEmployee(content)
  } else {
    sendError.value = data.detail || '发送失败'
    const idx = messages.value.findIndex(m => m.id === tempMsg.id)
    if (idx !== -1) messages.value.splice(idx, 1)
    inputContent.value = ''
    sending.value = false
  }
}

// 检测消息中是否@了数字员工，触发流式响应
async function handleMentionDigitalEmployee(content) {
  // 查找群聊中的数字员工成员
  if (!currentRoom.value || currentRoom.value.room_type !== 'group') return
  if (!roomDetail.value) return

  const roomEmployeeIds = new Set()
  for (const m of roomDetail.value.members) {
    if (m.is_digital_employee && m.employee_id) {
      roomEmployeeIds.add(m.employee_id)
    }
  }

  // 匹配@数字员工
  const mentionPattern = /@(\S+)/g
  let match
  const mentionedEmployees = []
  while ((match = mentionPattern.exec(content)) !== null) {
    const name = match[1]
    const emp = digitalEmployees.value.find(e => e.name === name)
    if (emp && roomEmployeeIds.has(emp.id)) {
      mentionedEmployees.push(emp)
    }
  }

  for (const emp of mentionedEmployees) {
    await streamEmployeeResponse(emp, content)
  }
}

// 流式调用数字员工
async function streamEmployeeResponse(employee, userMessage) {
  const streamMsgId = `stream_${employee.id}_${Date.now()}`
  const streamMsg = {
    id: streamMsgId,
    room_id: currentRoom.value.id,
    sender_id: `employee_${employee.id}`,
    sender_name: employee.name,
    content: '',
    message_type: 'text',
    status: 'normal',
    is_digital_employee: true,
    employee_id: employee.id,
    icon: employee.icon,
    created_at: new Date().toISOString(),
  }
  messages.value.push(streamMsg)
  streamingMessages.value[streamMsgId] = ''

  try {
    const res = await fetch(`${API_BASE}/api/chat/digital-employees/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token()}` },
      body: JSON.stringify({ employee_id: employee.id, message: userMessage, room_id: currentRoom.value.id })
    })

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6))
            if (data.content) {
              streamingMessages.value[streamMsgId] += data.content
              // 更新消息内容
              const msgIdx = messages.value.findIndex(m => m.id === streamMsgId)
              if (msgIdx !== -1) {
                messages.value[msgIdx].content = streamingMessages.value[streamMsgId]
              }
            }
            if (data.done) {
              // 流式完成，以数字员工身份保存消息
              const finalContent = streamingMessages.value[streamMsgId]
              delete streamingMessages.value[streamMsgId]
              // 调用专用API以数字员工身份保存消息
              await apiPost(`/api/chat/rooms/${currentRoom.value.id}/employee-reply`, {
                employee_id: employee.id,
                content: finalContent,
              })
            }
            if (data.error) {
              const msgIdx = messages.value.findIndex(m => m.id === streamMsgId)
              if (msgIdx !== -1) {
                messages.value[msgIdx].content = `[响应错误] ${data.error}`
              }
            }
          } catch (e) {}
        }
      }
    }
  } catch (e) {
    const msgIdx = messages.value.findIndex(m => m.id === streamMsgId)
    if (msgIdx !== -1) {
      messages.value[msgIdx].content = `[调用失败] ${e.message}`
    }
  }
}

function insertEmoji(emoji) {
  inputContent.value += emoji
  showEmojiPicker.value = false
}

// 处理输入变化，检测@提及
function handleInputChange(e) {
  const value = inputContent.value
  const cursorPos = e.target.selectionStart

  // 查找当前光标位置前的@符号
  const textBeforeCursor = value.substring(0, cursorPos)
  const atIndex = textBeforeCursor.lastIndexOf('@')

  if (atIndex !== -1 && (atIndex === 0 || textBeforeCursor[atIndex - 1] === ' ' || textBeforeCursor[atIndex - 1] === '\n')) {
    const searchText = textBeforeCursor.substring(atIndex + 1)
    // 如果搜索文本中没有空格，显示弹出框
    if (!searchText.includes(' ') && searchText.length <= 20) {
      mentionSearch.value = searchText
      mentionPosition.value = { start: atIndex }
      showMentionPopup.value = true
    } else {
      showMentionPopup.value = false
    }
  } else {
    showMentionPopup.value = false
  }
}

// 选择@提及的数字员工
function selectMention(emp) {
  const value = inputContent.value
  const before = value.substring(0, mentionPosition.value.start)
  const after = value.substring(mentionPosition.value.start + 1 + mentionSearch.value.length)
  inputContent.value = before + `@${emp.name} ` + after
  showMentionPopup.value = false
  mentionSearch.value = ''
}

async function handleFileUpload(event) {
  const file = event.target.files[0]
  if (!file || !currentRoom.value) return
  uploading.value = true
  sendError.value = ''

  const formData = new FormData()
  formData.append('file', file)

  try {
    const res = await fetch(`${API_BASE}/api/chat/upload`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token()}` },
      body: formData
    })
    const data = await res.json()
    if (data.code === 200) {
      const isImage = file.type.startsWith('image/')
      const msgType = isImage ? 'image' : 'file'
      const msgData = await apiPost('/api/chat/messages', {
        room_id: currentRoom.value.id,
        content: isImage ? '[图片]' : `[文件] ${data.data.filename}`,
        message_type: msgType,
        file_name: data.data.filename,
        file_size: data.data.size,
        file_url: data.data.url,
      })
      if (msgData.code === 200) {
        messages.value.push(msgData.data.message)
        const room = rooms.value.find(r => r.id === currentRoom.value.id)
        if (room) { room.last_message = isImage ? '[图片]' : `[文件] ${data.data.filename}`; room.last_message_time = msgData.data.message.created_at }
      }
    } else {
      sendError.value = data.detail || '上传失败'
    }
  } catch (e) {
    sendError.value = '网络错误'
  }
  uploading.value = false
  event.target.value = ''
}

function previewImage(url) {
  previewImageUrl.value = url
}

async function handleCreateGroup() {
  if (!newGroup.value.name.trim()) {
    alert('请输入群组名称')
    return
  }
  loading.value = true
  try {
    const payload = {
      name: newGroup.value.name,
      description: newGroup.value.description,
      member_ids: newGroup.value.memberIds,
      employee_ids: newGroup.value.employeeIds,
    }
    const data = await apiPost('/api/chat/rooms', payload)
    if (data.code === 200) {
      showCreateGroup.value = false
      newGroup.value = { name: '', description: '', memberIds: [], employeeIds: [] }
      await loadRooms()
      const room = rooms.value.find(r => r.id === data.data.room_id)
      if (room) await selectRoom(room)
    } else {
      alert(data.detail || data.message || '创建失败')
    }
  } catch (e) {
    alert('创建群组失败：网络错误')
  }
  loading.value = false
}

async function startPrivateChat(targetUserId) {
  try {
    const data = await apiPost(`/api/chat/rooms/private?target_user_id=${targetUserId}`)
    if (data.code === 200) {
      await loadRooms()
      const room = rooms.value.find(r => r.id === data.data.room_id)
      if (room) await selectRoom(room)
      activeTab.value = 'chats'
    } else {
      alert(data.detail || data.message || '创建私聊失败')
    }
  } catch (e) {
    alert('创建私聊失败：网络错误')
  }
}

async function handleSendFriendRequest(targetUserId) {
  const data = await apiPost('/api/chat/friends/request', { to_user_id: targetUserId, message: '你好，我想添加你为好友' })
  if (data.code === 200) {
    alert('好友请求已发送，等待对方同意')
    await loadAllUsers()
  } else {
    alert(data.detail || data.message || '发送失败')
  }
}

async function handleFriendRequest(requestId, action) {
  const data = await apiPost('/api/chat/friends/request/handle', { request_id: requestId, action })
  if (data.code === 200) {
    await loadPendingRequests()
    await loadFriends()
    await loadAllUsers()
    await loadRooms()
  } else {
    alert(data.detail || data.message || '操作失败')
  }
}

async function handleDeleteFriend(friendId) {
  if (!confirm('确定删除该好友？')) return
  await apiDelete(`/api/chat/friends/${friendId}`)
  await loadFriends()
}

async function handleLeaveRoom() {
  if (!currentRoom.value) return
  if (!confirm('确定退出该群聊？')) return
  const data = await apiPost(`/api/chat/rooms/${currentRoom.value.id}/leave`)
  if (data.code === 200) {
    await loadRooms()
    currentRoom.value = null
    messages.value = []
  } else {
    alert(data.detail || '退出失败')
  }
}

async function handleDissolveRoom() {
  if (!currentRoom.value) return
  const data = await apiPost(`/api/chat/rooms/${currentRoom.value.id}/dissolve`)
  if (data.code === 200) {
    showDissolveConfirm.value = false
    showRoomDetail.value = false
    await loadRooms()
    currentRoom.value = null
    messages.value = []
  }
}

async function handleSetAdmin(memberId) {
  const res = await fetch(`${API_BASE}/api/chat/rooms/${currentRoom.value.id}/members/${memberId}/role?role=admin`, {
    method: 'POST', headers: { 'Authorization': `Bearer ${token()}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    await loadRoomDetail(currentRoom.value.id)
  } else {
    alert(data.detail || '操作失败')
  }
}

async function handleRemoveAdmin(memberId) {
  const res = await fetch(`${API_BASE}/api/chat/rooms/${currentRoom.value.id}/members/${memberId}/role?role=member`, {
    method: 'POST', headers: { 'Authorization': `Bearer ${token()}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    await loadRoomDetail(currentRoom.value.id)
  } else {
    alert(data.detail || '操作失败')
  }
}

async function handleKickMember(memberId) {
  if (!confirm('确定踢出该成员？')) return
  const res = await fetch(`${API_BASE}/api/chat/rooms/${currentRoom.value.id}/members/${memberId}/kick`, {
    method: 'POST', headers: { 'Authorization': `Bearer ${token()}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    await loadRoomDetail(currentRoom.value.id)
  } else {
    alert(data.detail || '操作失败')
  }
}

async function handleInviteMembers() {
  if (inviteMemberIds.value.length === 0) return
  try {
    // 分离普通用户ID和数字员工ID
    const userIds = inviteMemberIds.value.filter(id => typeof id === 'number' || !String(id).startsWith('emp_'))
    const employeeIds = inviteMemberIds.value.filter(id => typeof id === 'string' && id.startsWith('emp_')).map(id => parseInt(id.replace('emp_', '')))

    // 邀请普通用户
    if (userIds.length > 0) {
      const res = await fetch(`${API_BASE}/api/chat/rooms/${currentRoom.value.id}/invite`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token()}` },
        body: JSON.stringify(userIds)
      })
      const data = await res.json()
      if (data.code !== 200) {
        alert(data.detail || '邀请用户失败')
      }
    }

    // 邀请数字员工
    if (employeeIds.length > 0) {
      const res = await fetch(`${API_BASE}/api/chat/rooms/${currentRoom.value.id}/invite-employees`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token()}` },
        body: JSON.stringify(employeeIds)
      })
      const data = await res.json()
      if (data.code !== 200) {
        alert(data.detail || '邀请数字员工失败')
      }
    }

    showInviteMembers.value = false
    inviteMemberIds.value = []
    await loadRoomDetail(currentRoom.value.id)
    await loadRooms()
  } catch (e) {
    alert('邀请失败：网络错误')
  }
}

async function handleSearch() {
  // Tab-specific search handled by computed properties
  if (activeTab.value === 'discover' && searchKeyword.value.trim()) {
    const data = await apiGet(`/api/chat/users/search?keyword=${encodeURIComponent(searchKeyword.value)}`)
    if (data.code === 200) allUsers.value = data.data.users
  } else if (activeTab.value === 'discover') {
    await loadAllUsers()
  }
}

async function handleFriendSearch() {
  if (!friendSearchKeyword.value.trim()) { friendSearchResults.value = []; return }
  const data = await apiGet(`/api/chat/users/search?keyword=${encodeURIComponent(friendSearchKeyword.value)}`)
  if (data.code === 200) friendSearchResults.value = data.data.users
}

// ===================== 群管理 =====================
async function apiPut(url, body) {
  const res = await fetch(`${API_BASE}${url}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token()}` },
    body: JSON.stringify(body)
  })
  return res.json()
}

async function openGroupManage() {
  groupManageTab.value = 'info'
  groupAnnouncement.value = roomDetail.value?.room?.announcement || ''
  groupStatusForm.value = {
    status: roomDetail.value?.room?.status || 'active',
    ban_reason: roomDetail.value?.room?.ban_reason || '',
    ban_until: ''
  }
  showGroupManage.value = true
}

async function handlePublishAnnouncement() {
  if (!groupAnnouncement.value.trim()) {
    alert('公告内容不能为空')
    return
  }
  const data = await apiPost(`/api/chat/manage/groups/${currentRoom.value.id}/announcement`, {
    content: groupAnnouncement.value.trim()
  })
  if (data.code === 200) {
    alert('公告已发布')
    await loadRoomDetail(currentRoom.value.id)
    await loadMessages(currentRoom.value.id)
    groupAnnouncement.value = ''
  } else {
    alert(data.detail || '发布失败')
  }
}

async function handleUpdateGroupStatus() {
  const data = await apiPut(`/api/chat/manage/groups/${currentRoom.value.id}/status`, {
    status: groupStatusForm.value.status,
    ban_reason: groupStatusForm.value.ban_reason,
    ban_until: groupStatusForm.value.ban_until || null
  })
  if (data.code === 200) {
    alert('群状态已更新')
    await loadRoomDetail(currentRoom.value.id)
  } else {
    alert(data.detail || '操作失败')
  }
}

async function handleDissolveGroup() {
  if (!confirm('确定要解散此群组吗？此操作不可恢复。')) return
  const res = await fetch(`${API_BASE}/api/chat/manage/groups/${currentRoom.value.id}`, {
    method: 'DELETE',
    headers: { 'Authorization': `Bearer ${token()}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    alert('群组已解散')
    showGroupManage.value = false
    showRoomDetail.value = false
    currentRoom.value = null
    messages.value = []
    await loadRooms()
  } else {
    alert(data.detail || '解散失败')
  }
}

// ===================== 文件管理 =====================
async function openFileManage() {
  showFileManage.value = true
  fileManagePage.value = 1
  fileManageKeyword.value = ''
  await loadFileManageData()
}

async function loadFileManageData() {
  if (!currentRoom.value) return
  fileManageLoading.value = true
  try {
    const [listRes, statsRes] = await Promise.all([
      apiGet(`/api/chat/manage/groups/${currentRoom.value.id}/files?page=${fileManagePage.value}&page_size=20&keyword=${encodeURIComponent(fileManageKeyword.value)}`),
      apiGet(`/api/chat/manage/groups/${currentRoom.value.id}/files/stats`)
    ])
    if (listRes.code === 200) {
      fileManageList.value = listRes.data.items
      fileManageTotal.value = listRes.data.total
    }
    if (statsRes.code === 200) {
      fileManageStats.value = statsRes.data
    }
  } finally {
    fileManageLoading.value = false
  }
}

function handleFileSearch() {
  fileManagePage.value = 1
  loadFileManageData()
}

function fileManageNextPage() {
  if (fileManagePage.value * 20 < fileManageTotal.value) {
    fileManagePage.value++
    loadFileManageData()
  }
}
function fileManagePrevPage() {
  if (fileManagePage.value > 1) {
    fileManagePage.value--
    loadFileManageData()
  }
}

async function handleDeleteFile(fileId, fileName) {
  if (!confirm(`确定要删除文件 "${fileName}" 吗？`)) return
  const res = await fetch(`${API_BASE}/api/chat/manage/files/${fileId}`, {
    method: 'DELETE',
    headers: { 'Authorization': `Bearer ${token()}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    alert('文件已删除')
    await loadFileManageData()
  } else {
    alert(data.detail || '删除失败')
  }
}

function formatFileSize(bytes) {
  if (!bytes) return '0 B'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  if (bytes < 1024 * 1024 * 1024) return (bytes / 1024 / 1024).toFixed(1) + ' MB'
  return (bytes / 1024 / 1024 / 1024).toFixed(2) + ' GB'
}

function getFileIcon(ext) {
  if (!ext) return '📄'
  const e = ext.toLowerCase().replace('.', '')
  if (['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'].includes(e)) return '🖼️'
  if (['mp4', 'avi', 'mov', 'wmv', 'flv'].includes(e)) return '🎬'
  if (['mp3', 'wav', 'flac', 'aac'].includes(e)) return '🎵'
  if (['pdf'].includes(e)) return '📕'
  if (['doc', 'docx'].includes(e)) return '📘'
  if (['xls', 'xlsx'].includes(e)) return '📗'
  if (['ppt', 'pptx'].includes(e)) return '📙'
  if (['zip', 'rar', '7z', 'tar', 'gz'].includes(e)) return '🗜️'
  if (['txt', 'md'].includes(e)) return '📝'
  if (['js', 'ts', 'py', 'java', 'c', 'cpp', 'go', 'rs', 'html', 'css'].includes(e)) return '💻'
  return '📄'
}

function formatTime(timeStr) {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const diff = Date.now() - date.getTime()
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  if (diff < 604800000) return `${Math.floor(diff / 86400000)}天前`
  return date.toLocaleDateString('zh-CN')
}

// ============ WebSocket ============
let ws = null
let wsReconnectTimer = null
let wsAuthenticated = false

function connectWebSocket() {
  const t = token()
  if (!t) return
  if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) return

  wsAuthenticated = false
  const socket = new WebSocket(`ws://localhost:8001/api/chat/ws`)

  socket.onopen = () => {
    socket.send(JSON.stringify({ type: 'auth', token: t }))
    if (wsReconnectTimer) { clearTimeout(wsReconnectTimer); wsReconnectTimer = null }
  }

  socket.onmessage = (event) => {
    try {
      handleWsMessage(JSON.parse(event.data))
    } catch (e) {}
  }

  socket.onclose = () => {
    ws = null
    wsAuthenticated = false
    // 自动重连
    wsReconnectTimer = setTimeout(() => {
      if (token()) connectWebSocket()
    }, 3000)
  }

  socket.onerror = () => {
    socket.close()
  }

  ws = socket
}

function handleWsMessage(data) {
  if (data.type === 'connected') {
    wsAuthenticated = true
    // 加入当前房间
    if (currentRoom.value) {
      ws.send(JSON.stringify({ type: 'join_room', room_id: currentRoom.value.id }))
    }
    return
  }

  if (data.type === 'new_message') {
    const msg = data.message
    if (currentRoom.value && currentRoom.value.id === msg.room_id) {
      // 避免重复添加自己发的消息（发送时已经添加过了）
      const exists = messages.value.find(m => m.id === msg.id)
      if (!exists) {
        messages.value.push(msg)
        // 实时收到消息后自动滚动到底部
        nextTick(() => scrollToBottom())
      }
    }
    // 更新房间列表
    const room = rooms.value.find(r => r.id === msg.room_id)
    if (room) {
      room.last_message = msg.message_type === 'file' ? `[文件] ${msg.file_name || '文件'}` :
                          msg.message_type === 'image' ? '[图片]' : msg.content
      room.last_message_time = msg.created_at
      room.last_message_type = msg.message_type
      if (!(currentRoom.value && currentRoom.value.id === msg.room_id)) {
        room.unread_count = (room.unread_count || 0) + 1
      }
    }
  } else if (data.type === 'message_blocked') {
    if (currentRoom.value && currentRoom.value.id === data.room_id) {
      const msg = messages.value.find(m => m.id === data.message_id)
      if (msg) msg.status = 'blocked'
    }
  } else if (data.type === 'friend_request') {
    loadPendingRequests()
  } else if (data.type === 'friend_request_accepted') {
    loadFriends()
    loadAllUsers()
    loadRooms()
  } else if (data.type === 'room_dissolved') {
    rooms.value = rooms.value.filter(r => r.id !== data.room_id)
    if (currentRoom.value && currentRoom.value.id === data.room_id) { currentRoom.value = null; messages.value = [] }
  } else if (data.type === 'added_to_room') {
    // 被拉入群聊，刷新会话列表
    loadRooms()
    if (currentRoom.value && currentRoom.value.id === data.room_id) {
      loadRoomDetail(data.room_id)
    }
  } else if (data.type === 'member_joined') {
    // 群成员变动，刷新群详情
    if (currentRoom.value && currentRoom.value.id === data.room_id) {
      loadRoomDetail(data.room_id)
    }
  } else if (data.type === 'kicked_from_room') {
    rooms.value = rooms.value.filter(r => r.id !== data.room_id)
    if (currentRoom.value && currentRoom.value.id === data.room_id) { currentRoom.value = null; messages.value = [] }
    alert(`你已被踢出群组"${data.room_name}"`)
  }
}

onMounted(async () => {
  await Promise.all([loadRooms(), loadFriends(), loadPendingRequests(), loadAllUsers(), loadDigitalEmployees()])
  connectWebSocket()
})

onUnmounted(() => {
  if (ws) { ws.close(); ws = null }
  if (wsReconnectTimer) { clearTimeout(wsReconnectTimer) }
})
</script>

<style scoped>
textarea { field-sizing: content; }
</style>
