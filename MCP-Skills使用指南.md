# MCP & Skills 使用指南

> 本指南介绍 Claude Code 中可用的 MCP（Model Context Protocol）和 Skills，以及如何高效使用它们。

---

## MCP 概览

MCP（Model Context Protocol）是 Claude Code 连接外部工具的协议。通过 MCP，可以让 Claude 访问网页搜索、文件操作、浏览器自动化等各种能力。

### 当前已配置的 MCP

| MCP | 类型 | API Key | 用途 |
|-----|------|---------|------|
| web-search-prime | 网页搜索 | ✅ 已配置 | ZAi 智能搜索 |
| tavily | 网页搜索 | ✅ 已配置 | Tavily 高级搜索 |
| exa | 网页搜索 | ✅ 已配置 | Exa 语义搜索 |
| open-websearch | 网页搜索 | 免费 | 多引擎免费搜索 |
| linkup | 网页搜索 | ✅ 已配置 | Linkup 实时搜索 |
| firecrawl | 网页抓取 | ✅ 已配置 | Firecrawl 智能抓取 |
| fetcher | 网页抓取 | 免费 | 通用网页获取 |
| chrome-devtools | 网页抓取 | 免费 | Chrome DevTools |
| context7 | 文档查询 | 免费 | 实时文档查询 |
| github | 代码/Git | 免费 | GitHub 操作 |
| filesystem | 文件操作 | 免费 | 文件系统操作 |
| memory | 记忆系统 | 免费 | 持久化记忆 |
| excel | Office | 免费 | Excel 文件操作 |
| playwright | 浏览器自动化 | 免费 | Playwright 测试 |
| antv-chart | 数据可视化 | 免费 | 图表生成 |
| sequential-thinking | 推理 | 免费 | 链式思考推理 |

---

## MCP 自动切换机制

### 核心原则

> **当一个 MCP 不可用时，自动切换到同类型的备用 MCP，确保系统可运行性。**

### 切换规则

1. **同类型自动切换**
   - 网页搜索失败 → 自动尝试下一个网页搜索 MCP
   - 网页抓取失败 → 自动尝试下一个网页抓取 MCP

2. **失败跳过，不阻塞**
   - 超时、401、403、429 等错误立即跳过
   - 不询问 Boss，直接切换到下一个
   - 记录失败原因，但继续执行

3. **所有备选失败后**
   - 尝试基础工具（curl/wget）作为最后手段
   - 向 Boss 报告，但继续其他可用任务

4. **API Key 缺失处理**
   - 标记为"需要配置"
   - 跳过并尝试下一个 MCP
   - 不等待配置，继续其他任务

### 优先级列表

#### 网页搜索类（按优先级排序）
```
1. web-search-prime ← 首选（最智能）
2. tavily ← 次选
3. exa ← 语义搜索强
4. open-websearch ← 免费多引擎
5. linkup ← 实时搜索
```

#### 网页抓取类（按优先级排序）
```
1. firecrawl ← 首选（最智能）
2. fetcher ← 次选
3. chrome-devtools ← 兜底
```

---

## Skills 概览

Skills 是预定义的工作流程，帮助完成特定任务。

### 快速参考表

| Skill | 命令 | 用途 |
|-------|------|------|
| **thesis-rewrite** | `/thesis-rewrite` | 论文重写、降重、润色 |
| **humanizer-cn** | `/humanizer-cn` | 中文去AI化 |
| **de-ai-fy** | `/de-ai-fy` | 通用去AI化 |
| **websocket-migrate** | `/websocket-migrate` | HTTP→WebSocket迁移 |
| **data-crawl** | `/data-crawl` | YOLO数据集爬取 |
| **frontend-debug** | `/frontend-debug` | 前端调试 |
| **context-compact** | `/context-compact` | 上下文压缩 |
| **competitive-intelligence** | `/competitive-intelligence` | 竞争情报卡片 |
| **competitive-analysis** | `/competitive-analysis` | 竞争分析 |
| **simplify** | `/simplify` | 代码审计 |
| **multi-agent-team** | `/multi-agent-team` | 多Agent协作 |
| **chart-visualization** | `/chart-visualization` | 图表生成 |

---

## 常用场景指南

### 场景1：搜索网页信息

**需求**：查找某个主题的最新信息

**自动行为**：
1. 尝试 web-search-prime
2. 失败 → 尝试 tavily
3. 失败 → 尝试 exa
4. 失败 → 尝试 open-websearch
5. 失败 → 尝试 linkup
6. 全部失败 → 报告

**触发示例**：
- "帮我搜索一下最新的React 19文档"
- "查一下YOLO的最新版本"

---

### 场景2：抓取网页内容

**需求**：获取某个网页的完整内容

**自动行为**：
1. 尝试 firecrawl
2. 失败 → 尝试 fetcher
3. 失败 → 尝试 chrome-devtools
4. 全部失败 → 报告

**触发示例**：
- "读取这个网页的内容：[URL]"
- "抓取这个页面的数据"

---

### 场景3：代码审查

**需求**：审查代码质量

**方法**：使用 `/simplify` Skill

**触发示例**：
- "审查一下这个文件"
- "/simplify"

---

### 场景4：前端调试

**需求**：Dashboard 没有数据显示

**方法**：使用 `/frontend-debug` Skill

**触发示例**：
- "Dashboard 没有数据显示"
- "/frontend-debug"

---

### 场景5：论文改写

**需求**：对论文进行降重或润色

**方法**：使用 `/thesis-rewrite` Skill

**触发示例**：
- "帮我改写这段论文"
- "/thesis-rewrite"

---

## Skill 自动触发规则

以下场景**无需手动调用**，直接使用对应 Skill：

| 场景 | Skill |
|------|-------|
| 论文重写/润色 | `/thesis-rewrite` |
| 中文去AI化 | `/humanizer-cn` |
| 通用去AI化 | `/de-ai-fy` |
| 参考文献数量控制 | `/reference-count` |
| HTTP polling→WebSocket | `/websocket-migrate` |
| YOLO数据集爬取 | `/data-crawl` |
| Dashboard无数据 | `/frontend-debug` |
| 上下文压缩 | `/context-compact` |
| 大型重构 | `/context-compact` |

---

## MCP 配置说明

### .mcp.json 位置
```
C:\Users\Lenovo\.claude\.mcp.json
```

### 配置格式
```json
{
  "mcpServers": {
    "mcp-name": {
      "command": "cmd /c npx",
      "args": ["-y", "package-name"],
      "env": {
        "API_KEY": "your-key"
      },
      "description": "描述"
    }
  }
}
```

### 添加新 MCP
1. 安装：`npm install -g <package-name>`
2. 编辑 `.mcp.json` 添加配置
3. 重启 Claude Code

### 移除 MCP
1. 编辑 `.mcp.json` 删除配置
2. 重启 Claude Code

---

## 故障排除

### MCP 不可用
**症状**：调用 MCP 时报错

**排查**：
1. 检查 `.mcp.json` 配置是否正确
2. 检查 API Key 是否设置
3. 检查网络连接
4. 尝试重启 Claude Code

**解决方案**：
- 使用其他同类型 MCP（自动切换）
- 检查 API Key 是否有效
- 联系 Boss 配置新的 API Key

### Skill 无法使用
**症状**：Skill 命令不生效

**排查**：
1. 检查 Skill 是否已安装
2. 检查命令拼写是否正确
3. 查看 Skill 目录

**解决方案**：
- 手动创建 Skill 文件
- 使用 `/find-skills` 查找可用 Skill

---

## Skills 文件位置

```
C:\Users\Lenovo\.claude\skills\.claude\skills\
├── competitive-analysis\SKILL.md
├── competitive-intelligence\SKILL.md
└── memory-management\SKILL.md
```

---

## 更新日志

### 2026-04-19
- 添加 Exa MCP（exa-mcp-server）
- 添加 OpenWebSearch MCP（@iflow-mcp/open-websearch）
- 添加 Linkup MCP（via smithery）
- 添加 competitive-analysis Skill
- 添加 MCP 自动切换机制
- 移除 Brave Search（需要付费）
