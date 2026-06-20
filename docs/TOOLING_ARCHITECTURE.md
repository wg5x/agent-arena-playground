# 工具与开源项目架构

## 1. 目标

趋势情报报告模式会用到很多外部工具和开源项目。工具层必须单独设计，不能让业务流程直接依赖某一个爬虫框架、浏览器 Agent 或 LLM SDK。

目标：

- 工具可替换：browser-use、Playwright、Crawl4AI、Firecrawl、MCP 工具都可以替换。
- 数据契约稳定：上游工具怎么变，最终都输出统一 evidence。
- 运行可观测：每次采集能看到来源、耗时、截图、trace、错误和字段置信度。
- 失败可降级：某个平台失败，不影响其他数据源和报告生成。
- 成本可控：限制页数、频率、LLM 调用次数和重试次数。

## 2. 总体分层

```text
report app
  主题配置、运行记录、报告生成
        ↓
workflow orchestrator
  编排采集、抽取、归一化、分析、报告
        ↓
tool adapter layer
  GitHub adapter
  Browser adapter
  Crawl adapter
  LLM extractor adapter
  Search adapter
  Document renderer adapter
        ↓
external tools
  GitHub API
  Playwright
  browser-use
  Crawl4AI
  Firecrawl
  OpenAI-compatible LLM
  arXiv / HN / Product Hunt / job APIs
```

业务层只认识工作流和 evidence，不直接认识具体工具。

## 3. 核心原则

- 适配器隔离工具差异。
- 原始数据先落盘，再抽取字段。
- 抽取结果必须带来源和置信度。
- 工具失败返回结构化错误，不抛给报告层。
- 所有工具运行必须有限速、超时和最大输入规模。
- 不把登录态、账号、cookie 写进 evidence 或报告。

## 4. 工具分类

| 类型 | 职责 | 候选工具 |
| --- | --- | --- |
| API 采集器 | 调官方 API 获取结构化数据 | GitHub API、arXiv API、USAJOBS API、Greenhouse、Lever |
| 浏览器执行器 | 打开页面、点击、翻页、保存截图和 trace | Playwright、Playwright MCP |
| 浏览器智能体 | 在复杂页面做语义搜索和异常恢复 | browser-use、Stagehand、Computer Use |
| 网页抽取器 | 把网页转 Markdown、JSON、截图或文本块 | Crawl4AI、Firecrawl |
| LLM 抽取器 | 从文本中抽取统一字段 | OpenAI-compatible gateway |
| 搜索工具 | 搜索公开网页和候选来源 | 搜索 API、站内搜索 |
| 文档渲染器 | 输出 Markdown、HTML、PDF、画报草稿 | Markdown renderer、后续图片生成工具 |

## 5. 适配器契约

每个工具适配器都实现统一输入输出。

### 5.1 ToolRequest

```json
{
  "tool": "github_search",
  "run_id": "2026-W25-ai-trading-bot",
  "source_type": "github",
  "query": "ai trading bot",
  "limits": {
    "max_items": 30,
    "timeout_seconds": 60,
    "max_retries": 2
  },
  "options": {
    "sort": "stars",
    "language": "python"
  }
}
```

### 5.2 ToolResult

```json
{
  "ok": true,
  "tool": "github_search",
  "items": [],
  "artifacts": [
    {
      "type": "raw_json",
      "path": "runs/2026-W25-ai-trading-bot/raw/github_search.json"
    }
  ],
  "metrics": {
    "duration_ms": 1340,
    "item_count": 30,
    "retry_count": 0
  },
  "errors": []
}
```

失败也返回结构化结果：

```json
{
  "ok": false,
  "tool": "boss_browser_crawler",
  "items": [],
  "artifacts": [
    {
      "type": "screenshot",
      "path": "runs/2026-W25-ai-trading-bot/artifacts/boss-captcha.png"
    }
  ],
  "metrics": {
    "duration_ms": 8200,
    "item_count": 0,
    "retry_count": 1
  },
  "errors": [
    {
      "code": "captcha_detected",
      "message": "页面出现验证码，停止该平台采集"
    }
  ]
}
```

## 6. 数据落盘结构

```text
runs/
  2026-W25-ai-trading-bot/
    run.yml
    sources.yml
    raw/
      github_search.json
      greenhouse_jobs.html
      boss_page_001.html
    artifacts/
      boss_page_001.png
      boss_trace.zip
    extracted/
      github_repos.jsonl
      job_posts.jsonl
      procurements.jsonl
    evidence.jsonl
    reports/
      business.md
      poster.md
```

要求：

- `raw/` 保存工具原始输出。
- `artifacts/` 保存截图、trace、PDF、图片等调试材料。
- `extracted/` 保存单一来源的结构化抽取结果。
- `evidence.jsonl` 是跨来源统一事实表。
- `reports/` 只读取 evidence，不直接读取 raw。

## 7. 工作流编排

第一版不需要复杂工作流引擎，先用本地 CLI 编排。

```text
trend run --topic "AI trading bot" --week 2026-W25
```

内部步骤：

1. 读取 `sources.yml`。
2. 按 source 类型选择工具适配器。
3. 执行采集并保存 raw 和 artifacts。
4. 抽取为来源级 JSONL。
5. 归一化为 evidence。
6. 运行分析 Agent。
7. 生成商业报告和娱乐画报文案。
8. 输出运行摘要。

后续如果任务变多，再考虑接入队列或工作流引擎。

## 8. 浏览器工具设计

浏览器工具不要直接暴露给报告层，只暴露给 `BrowserAdapter`。

### 8.1 BrowserAdapter 职责

- 创建或复用浏览器上下文。
- 支持用户本地登录态。
- 打开搜索页和详情页。
- 保存 HTML、截图和 trace。
- 检测登录异常、验证码、风控页面。
- 控制限速、页数和最大点击次数。

### 8.2 浏览器 Agent 职责

浏览器 Agent 只处理不稳定环节：

- 判断搜索结果是否相关。
- 找到下一页按钮。
- 在详情页识别 JD 主体区域。
- 页面结构变化时尝试恢复。
- 给失败原因打标签。

不让 Agent 决定：

- 是否无限翻页。
- 是否绕过验证码。
- 是否采集敏感信息。
- 是否把未验证数据写入最终报告。

## 9. 抽取和归一化

不同工具输出不同格式，但最终归一化成 evidence。

抽取分两步：

1. Source Extractor：把单一来源转成结构化记录，例如 `JobPost`、`GitHubRepo`、`ProcurementNotice`。
2. Evidence Normalizer：把结构化记录转成统一 `EvidenceItem`。

### 9.1 JobPost

```json
{
  "source": "boss",
  "url": "https://www.zhipin.com/...",
  "title": "AI Agent 产品经理",
  "company": "某 AI 创业公司",
  "location": "北京",
  "salary": "30-50K",
  "experience": "3-5年",
  "education": "本科",
  "description": "岗位描述原文",
  "skills": ["大模型", "Agent", "RAG", "B端产品"],
  "confidence": 0.82
}
```

### 9.2 EvidenceItem

```json
{
  "source_type": "job",
  "source_name": "boss",
  "url": "https://www.zhipin.com/...",
  "title": "AI Agent 产品经理",
  "organization": "某 AI 创业公司",
  "region": "China",
  "raw_excerpt": "岗位描述原文片段",
  "summary": "该岗位关注 AI Agent 产品化和企业知识库落地。",
  "tags": ["agent", "rag", "b2b"],
  "market_signal": "hiring",
  "confidence": "medium",
  "limitations": "招聘页面样本，不能直接代表公司整体战略"
}
```

## 10. 工具选型建议

第一阶段选型：

- GitHub：官方 REST API。
- 公司官网岗位：Greenhouse / Lever / Ashby API 或公开页面。
- 浏览器控制：Playwright。
- 智能浏览器：先用 Playwright + LLM 抽取，必要时评估 browser-use 或 Stagehand。
- 网页转 Markdown：先评估 Crawl4AI。
- 商业站点级抓取：再评估 Firecrawl。
- LLM：走统一 OpenAI-compatible gateway。

不建议第一阶段就引入太多工具。每类工具最多保留一个主实现和一个候选实现。

## 11. 观测和治理

每次运行记录：

- run_id
- source
- tool
- query
- start_time / end_time
- item_count
- token_usage
- error_code
- artifact_paths
- evidence_count

每周人工复核：

- 哪些来源失败。
- 哪些字段置信度低。
- 哪些结论缺少证据。
- 哪些工具成本过高。
- 哪些平台需要降级或暂停。

## 12. MVP 成功标准

- 新增一个数据源时，只需要新增适配器，不改报告生成器。
- 替换浏览器 Agent 时，不改 evidence schema。
- 一个来源失败时，其他来源仍能生成报告。
- 每条报告结论能追溯到 evidence，再追溯到 raw 或 artifact。
- 每次运行能复盘工具调用和失败原因。
