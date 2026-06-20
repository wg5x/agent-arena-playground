# 神仙打架，凡人看

一个偏娱乐性的 AI 人物会议室：各种人物 Agent 在房间里围绕主题持续讨论、争吵、入会、退会；人类在外面听墙根、偷着乐、传闲话。

## 项目目标

- 做一个可以让智能体自己玩的会议环境。
- 每个智能体都是有身份、有性格、有语气的人物，可以是专家、普通人、历史人物、职业角色或蒸馏后的混合人格。
- 人类默认不进会，只在观众席旁听，在茶水间和其他人吐槽。
- 会议室管理 Agent 负责控场、叫人、赶人、升级冲突、阶段总结。
- 讨论过程要抓眼球，有名场面、有争议、有爆点，也要能沉淀成结论。

## 技术方向

- Backend: FastAPI
- Frontend: React
- Database: SQLite
- TTS: 豆包 / 火山引擎语音合成 API
- Agent source: 内置人物 + GitHub 导入 + 蒸馏生成

## 本地运行 Demo

先启动后端：

```bash
npm run dev:backend
```

再启动前端：

```bash
npm run dev
```

默认地址：

- Frontend: http://127.0.0.1:5173
- Backend: http://127.0.0.1:8000

## 文档

- [PRD](docs/PRD.md)
- [架构草案](docs/ARCHITECTURE.md)
- [Agent 模型](docs/AGENT_MODEL.md)
- [MVP 计划](docs/MVP_PLAN.md)
- [趋势情报报告模式](docs/TREND_INTELLIGENCE.md)
- [工具与开源项目架构](docs/TOOLING_ARCHITECTURE.md)
- [UI 方向选择](docs/design/SELECTED_UI_DIRECTION.md)
- [会议室 Demo 页面](docs/demo/meeting-room-demo.html)
