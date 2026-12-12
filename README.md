# code.mcp — 代码工程技能 MCP 知识库

基于 [template.mcp](https://github.com/yansinan/template.mcp) 构建，将 workspace/skills 中已验证的成熟代码工作流暴露为 MCP 工具。

## 技能列表

| 技能 | 说明 |
|------|------|
| brainstorming | 需求分析、设计探索 |
| chinese-code-review | 中文代码审查 |
| chinese-commit-conventions | 中文 commit 规范 |
| chinese-documentation | 中文文档排版 |
| chinese-git-workflow | 国内 Git 平台配置 |
| dispatching-parallel-agents | 并行任务分发 |
| executing-plans | 计划执行 |
| finishing-a-development-branch | 分支收尾 |
| mcp-builder | MCP 服务器构建 |
| receiving-code-review | 接收代码审查 |
| requesting-code-review | 请求代码审查 |
| subagent-driven-development | 子代理开发 |
| systematic-debugging | 系统化调试 |
| test-driven-development | 测试驱动开发 |
| using-git-worktrees | Git worktree |
| using-superpowers | 超能力使用 |
| verification-before-completion | 完成前验证 |
| workflow-runner | 工作流执行 |
| writing-plans | 实现规划 |
| writing-skills | 技能编写 |

## 使用

### Hermes 配置

```json
{
  "mcpServers": {
    "code": {
      "command": "python3",
      "args": ["/home/dr/workspace/code.mcp/mcp-server.py"]
    }
  }
}
```

### 验证

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 mcp-server.py
```

## tools/call 参数（附件通道）

无参数返回 SKILL.md 正文；技能目录下的其它文件（references/ scripts/ templates/）都算附件：

| 参数 | 返回 |
|---|---|
| `{"list": true}` | 附件清单（相对路径 + 字节数） |
| `{"file": "references/x.md"}` | 附件正文（可只写文件名；`../` 越界会被拦） |
| `{"grep": "正则"}` | 附件内容检索，返回「路径:行号: 内容」（最多 60 行） |

## 更新

从 workspace/skills 同步最新技能内容：

```bash
cp -a /home/dr/workspace/skills/. /home/dr/workspace/code.mcp/skills/
```

## 许可

同 template.mcp 仓库。
