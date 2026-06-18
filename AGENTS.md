# AGENTS.md — AI Agent 工作指南

本文档是 AI Agent（Hermes、Claude Code 等）在操作此仓库时的行为准则。

---

## 仓库范围

**code.mcp** — 代码工程技能 MCP 知识库服务。

将 workspace/skills 中已验证的成熟代码工作流暴露为 MCP 工具，供 AI Agent 按需调用。

**目录结构：**

```
code.mcp/
├── mcp-server.py       # Stdio MCP 服务器（主入口）
├── skills/             # 技能知识库（每个子目录一个技能）
├── scripts/            # 辅助脚本
├── configs/            # 参考配置
├── docs/               # 文档与笔记
├── PRINCIPLES.md       # 仓库基本原则
├── AGENTS.md           # 本文件
└── README.md
```

---

## 技能更新流程

### 技能来源

- 主源：`/home/dr/workspace/skills/`
- 同步策略：手动从 workspace/skills 复制到本仓库 skills/
- 当 workspace/skills 更新时，需要同步更新本仓库

### 添加新技能

1. 在 `skills/` 下创建子目录
2. 编写 `SKILL.md`（含 frontmatter: name, description, tags）
3. 验证 `mcp-server.py` 能扫描到新技能

### 修改现有技能

直接编辑 `skills/<name>/SKILL.md` 即可，`load_entries()` 自动读取最新内容。

---

## 基本原则

### 1. 官方文档优先

以各功能模块的 **官方文档** 为第一优先依据源。所有文档中的配置参数、命令、路径均应以官方文档为准，不得凭空杜撰。

### 2. 来源必注明

所有操作，**先有具体的来源出处，再执行**。每个配置项、每条命令、每个脚本，都必须在文档中注明来源 URL 或引用出处。

### 3. 来源优先级

```
官方文档（本地/线上） > 开源仓库 > 社区信息 > 技能注明的以往经验 > 其他网络信息
```

### 4. 不确定即查证

**不知道/不确定的马上去查线上/线下资料**，不要盲猜、乱测。

### 5. 定期同步

本地文档信息源安排定期同步线上官方文档来源。

---

## Agent 操作规范

### 定制 mcp-server.py

- 修改 `可定制区域` 内的常量（SERVER_INFO、CONTENT_DIR）
- 保持 MCP 协议主循环（`main()` 函数）不变
- 按需扩展 `load_entries()`、`handle_list_tools()`、`handle_call_tool()`

### 测试 MCP 服务

```bash
# 验证能正常列出工具
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{}}}' | python3 mcp-server.py
```

---

*本文件需与 PRINCIPLES.md 保持一致。*
