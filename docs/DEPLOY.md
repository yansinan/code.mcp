# code.mcp 部署指南

## 目标环境

- **主机**: serverhome
- **用户**: dr
- **部署路径**: `~/workspace/litellm.docker/mcp`
- **MCP 注册**: 通过 LiteLLM config.yaml

## 部署步骤

### 1. 部署到 serverhome

在 serverhome 上克隆仓库：

```bash
ssh dr@serverhome
mkdir -p ~/workspace/litellm.docker/mcp
cd ~/workspace/litellm.docker/mcp
git clone https://github.com/yansinan/code.mcp .
```

### 2. 注册到 LiteLLM config.yaml

在 LiteLLM 的 `config.yaml` 中添加：

```yaml
mcp_servers:
  code:
    transport: "stdio"
    command: "python3"
    args: ["/home/dr/workspace/litellm.docker/mcp/mcp-server.py"]
```

如果 LiteLLM 运行在 Docker 容器中，需要确保：
- 容器内有 `python3`
- `mcp/` 目录已挂载到容器内

#### Docker 挂载方式

在 `docker-compose.yml` 或启动命令中添加 volume 挂载：

```yaml
# docker-compose.yml
services:
  litellm:
    volumes:
      - ./mcp:/home/dr/workspace/litellm.docker/mcp:ro
```

然后在 `config.yaml` 中使用容器内路径（与挂载目标一致）。

### 3. 验证

重启 LiteLLM 后，检查 MCP 服务是否加载：

```bash
# 列出已注册的 MCP 工具
curl http://localhost:4000/mcp/tools
```

### 4. 更新技能内容

当上游 [superpowers-zh](https://github.com/jnMetaCode/superpowers-zh) 更新时：

```bash
cd ~/workspace/litellm.docker/mcp
git clone --depth 1 https://github.com/jnMetaCode/superpowers-zh.git /tmp/superpowers-zh
cp -r /tmp/superpowers-zh/skills/. skills/
rm -rf /tmp/superpowers-zh
git add -A && git commit -m "sync: upstream superpowers-zh"
git push
```

或直接 pull code.mcp 仓库的最新版本（如果上游同步已由维护者完成）。

## 配置参考

| 字段 | 值 | 说明 |
|------|-----|------|
| 服务名 | `code` | MCP 服务标识 |
| transport | `stdio` | 通过标准输入输出通信 |
| command | `python3` | Python 解释器 |
| args | `mcp-server.py` 路径 | 服务器入口脚本 |

## 技能列表

共 20 个技能，详见 [skills/UPSTREAM.md](skills/UPSTREAM.md)。
