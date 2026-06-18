# 技能上游来源

本目录下全部 20 个技能来自 **[superpowers-zh](https://github.com/jnMetaCode/superpowers-zh)**。

## 同步更新

当上游 superpowers-zh 更新时，运行：

```bash
# 克隆最新版本
git clone --depth 1 https://github.com/jnMetaCode/superpowers-zh.git /tmp/superpowers-zh

# 同步技能内容
cp -r /tmp/superpowers-zh/skills/. /home/dr/workspace/code.mcp/skills/

# 清理
rm -rf /tmp/superpowers-zh
```

## 技能构成（20 个）

| 类别 | 技能 | 数量 |
|------|------|------|
| 英文翻译（14） | brainstorming, dispatching-parallel-agents, executing-plans, finishing-a-development-branch, receiving-code-review, requesting-code-review, subagent-driven-development, systematic-debugging, test-driven-development, using-git-worktrees, using-superpowers, verification-before-completion, workflow-runner, writing-plans | 14 |
| 中文原创（4） | chinese-code-review, chinese-commit-conventions, chinese-documentation, chinese-git-workflow | 4 |
| 上游历史（2） | mcp-builder, writing-skills | 2 |

## 上游仓库

- URL: https://github.com/jnMetaCode/superpowers-zh
- 上游作者: jnMetaCode
- 安装日期: 2026-06-01

参见: `.hermes/skills/local/hermes-external-skills/references/superpowers-zh-install-2026-06-01.md`
