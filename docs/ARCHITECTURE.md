# 架构草案

## 1. 技术栈

- Backend: FastAPI
- Frontend: React
- Database: SQLite
- TTS: 豆包 / 火山引擎语音合成 API
- LLM: OpenAI-compatible gateway

## 2. 服务边界

```text
frontend/
  React app
  会议室主舞台
  观众席
  茶水间
  Agent 管理后台

backend/
  FastAPI app
  Room runtime
  Meeting manager
  Agent registry
  LLM gateway
  TTS gateway
  Import/distill pipeline
  SQLite persistence
```

## 3. 后端模块

### 3.1 Room Runtime

负责会议循环。

- 创建房间
- 暂停 / 继续
- 推进下一轮
- 记录消息和事件
- 维护当前会议状态

### 3.2 Meeting Manager

会议室管理 Agent 的运行模块。

每轮判断：

- 当前讨论卡在哪里
- 谁应该发言
- 是否需要打断
- 是否需要新人物入会
- 是否有人应该退场
- 是否需要升温或降温
- 是否需要阶段总结

### 3.3 Agent Registry

人物库。

- CRUD
- 标签
- 人格设定
- 语气设定
- 声音配置
- 来源记录
- 启用 / 禁用

### 3.4 LLM Gateway

统一模型调用。

- chat completion
- JSON mode
- retry
- timeout
- cost log
- provider config

### 3.5 TTS Gateway

统一语音合成。

- 豆包非流式合成
- 后续支持流式合成
- voice profile 映射
- 情绪参数映射
- 音频缓存

### 3.6 Import / Distill Pipeline

从外部来源生成可用人物。

- GitHub Markdown 导入
- 本地 Markdown 导入
- 人物蒸馏
- 来源记录
- 许可证备注

## 4. SQLite 表草案

```text
agents
  id
  name
  type
  persona
  knowledge_scope
  speaking_style
  conflict_bias
  catchphrases
  voice_profile_id
  source_id
  enabled
  created_at
  updated_at

voice_profiles
  id
  name
  provider
  voice_type
  speed_ratio
  pitch_ratio
  emotion
  emotion_scale
  config_json

rooms
  id
  title
  topic
  mode
  conflict_level
  status
  current_focus
  created_at
  updated_at

room_agents
  room_id
  agent_id
  state
  joined_at
  left_at

messages
  id
  room_id
  agent_id
  role
  action
  content
  emotion
  heat
  created_at

room_events
  id
  room_id
  event_type
  payload_json
  created_at

audience_chats
  id
  room_id
  user_label
  content
  created_at

highlights
  id
  room_id
  message_id
  highlight_type
  title
  reason
  created_at

agent_sources
  id
  source_type
  url
  license_note
  raw_excerpt
  created_at

tts_jobs
  id
  room_id
  message_id
  provider
  status
  audio_path
  error
  created_at
```

## 5. 关键 API 草案

```text
GET    /api/agents
POST   /api/agents
GET    /api/agents/{id}
PATCH  /api/agents/{id}
DELETE /api/agents/{id}

POST   /api/rooms
GET    /api/rooms
GET    /api/rooms/{id}
POST   /api/rooms/{id}/start
POST   /api/rooms/{id}/pause
POST   /api/rooms/{id}/resume
POST   /api/rooms/{id}/tick

GET    /api/rooms/{id}/messages
GET    /api/rooms/{id}/events
POST   /api/rooms/{id}/audience-chat

POST   /api/tts/synthesize
GET    /api/tts/jobs/{id}

POST   /api/import/github
POST   /api/import/local
POST   /api/agents/distill
```

## 6. 实时通信

MVP 可以先用轮询。

第二阶段改为：

- Server-Sent Events：推送消息、入会、退会、名场面
- WebSocket：茶水间聊天和实时语音状态

## 7. 设计原则

- 娱乐性优先，但不靠低质量胡说。
- 会议室管理 Agent 是核心，不让多人物讨论退化成轮流发言。
- 观众席和茶水间是产品的一等公民。
- TTS 是人物性格的一部分，不只是把文字读出来。
- 外部导入的人物必须保留来源，不直接混成原创。
