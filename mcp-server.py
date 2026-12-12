#!/usr/bin/env python3
"""
code.mcp MCP Server — 代码工程技能知识库服务。

将成熟的代码相关技能（调试、测试、规划、审查等）暴露为 MCP 工具，
供 AI Agent 按需调用获取工作流指导。

协议：MCP JSON-RPC over stdio（符合 MCP 2025-03-26 规范）
生命周期：
  1. client → initialize → server → InitializeResult
  2. client → initialized (notification, 无需回复)
  3. client → tools/list → server → tools[]
  4. client → tools/call → server → content[]

技能来源：workspace/skills 中已验证的成熟代码工作流

tools/call 参数（inputSchema 见 _tool_schema；出处：MCP 规范 2025-11-25 «Tools»）：
  无参数            → SKILL.md 正文
  {"list": true}    → 本技能全部附件清单（路径 + 字节数）
  {"file": "x"}     → 读附件（技能目录内，支持 references/ scripts/ templates/；可只写文件名）
  {"grep": "正则"}  → 在附件里搜行，返回「路径:行号: 内容」
======================
"""

import json
import re
import sys
from pathlib import Path

# ==================== 可定制区域 ====================

# 服务器元信息
SERVER_INFO = {
    "name": "code-mcp",
    "version": "0.2.0",
}

# 服务器能力声明（仅 tools 时保留此结构，如需 resources/prompts 请扩展）
CAPABILITIES = {
    "tools": {},
}

# 内容根目录（脚本所在目录下的 skills/，可按需修改）
HERE = Path(__file__).resolve().parent
CONTENT_DIR = HERE / "skills"

# ==================== 内容加载逻辑 ====================

def load_entries(base: Path) -> list[dict]:
    """
    扫描内容目录（含分类子目录），返回条目元信息列表 + 每个条目的附件清单。

    ⚠️ 如需改为其他文件结构（SQLite、API、本地 JSON 等），修改此函数。
    默认实现：扫描 base/ 下的子目录，SKILL.md / index.md / README.md 作为正文来源。
    """
    if not base.is_dir():
        return []

    entries = []

    def _scan(dirpath: Path):
        for sub in sorted(dirpath.iterdir()):
            if not sub.is_dir():
                continue
            # 查找 index.md 或 SKILL.md 或 README.md 作为描述源
            desc_file = None
            for name in ("SKILL.md", "index.md", "README.md"):
                if (sub / name).is_file():
                    desc_file = sub / name
                    break
            if not desc_file:
                # 没有正文文件则继续递归（兼容分类子目录）
                _scan(sub)
                continue

            text = desc_file.read_text(encoding="utf-8")
            desc = ""
            tags = []
            for line in text.splitlines():
                if line.startswith("description:"):
                    desc = line.split(":", 1)[1].strip().strip('"').strip("'")
                if line.startswith("tags:"):
                    raw = line.split(":", 1)[1].strip()
                    if raw.startswith("["):
                        raw = raw.strip("[]")
                    tags = [t.strip().strip('"').strip("'") for t in raw.split(",") if t.strip()]
                if line.startswith("---") and desc:
                    break

            # 技能目录下除正文外的文件 = 附件
            files = sorted(
                str(p.relative_to(sub))
                for p in sub.rglob("*")
                if p.is_file() and p != desc_file and ".git" not in p.parts
            )

            entries.append({
                "name": sub.name,
                "description": desc or f"条目: {sub.name}",
                "path": str(desc_file),
                "tags": tags,
                "files": files,
            })

    _scan(base)
    return entries


def _tool_schema(files: list[str]) -> dict:
    """构造工具 inputSchema。

    出处：MCP 规范 2025-11-25 «Tools» — `inputSchema` 是 "JSON Schema defining expected
    parameters"，工具通过 tools/call 的 `arguments` 对象传参；无参数工具推荐写
    `{"type": "object", "additionalProperties": false}`。
    """
    if not files:
        return {"type": "object", "additionalProperties": False}
    shown = "、".join(files[:4]) + (f" 等 {len(files)} 个" if len(files) > 4 else "")
    return {
        "type": "object",
        "properties": {
            "file": {
                "type": "string",
                "description": f"读取本技能目录下的附件（如 {shown}）；留空返回 SKILL.md 正文。",
            },
            "list": {
                "type": "boolean",
                "description": "true = 只返回本技能全部附件清单（路径 + 字节数），不返回正文。",
            },
            "grep": {
                "type": "string",
                "description": "正则搜索本技能全部附件内容，返回「路径:行号: 内容」（最多 60 行）。",
            },
        },
        "additionalProperties": False,
    }


def handle_list_tools() -> dict:
    """返回工具列表（每个目录条目对应一个工具）"""
    entries = load_entries(CONTENT_DIR)
    tools = []
    for e in entries:
        tools.append({
            "name": e["name"],
            "description": e["description"],
            # 出处同上：schema 必须携带 name/description/inputSchema 三字段
            "inputSchema": _tool_schema(e.get("files") or []),
        })
    return {"tools": tools}


def _grep(skill_dir: Path, files: list[str], pattern: str, limit: int = 60) -> dict:
    """在附件里按正则搜行，返回「路径:行号: 内容」。"""
    try:
        rx = re.compile(pattern)
    except re.error as exc:
        return {"content": [{"type": "text", "text": f"正则无效：{exc}"}], "isError": True}
    hits, scanned = [], 0
    for rel in files:
        try:
            lines = (skill_dir / rel).read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        scanned += 1
        for i, line in enumerate(lines, 1):
            if rx.search(line):
                hits.append(f"{rel}:{i}: {line.strip()[:200]}")
                if len(hits) >= limit:
                    break
        if len(hits) >= limit:
            break
    if not hits:
        return {"content": [{"type": "text", "text": f"未命中（grep={pattern}，扫描 {scanned} 个文本附件）"}]}
    tail = "（已达上限，缩小正则再看）" if len(hits) >= limit else ""
    return {"content": [{"type": "text", "text": f"命中 {len(hits)} 行{tail}\n" + "\n".join(hits)}]}


def handle_call_tool(name: str, arguments: dict) -> dict:
    """
    调用指定工具，返回条目内容或附件。

    ⚠️ 如需不同的返回值格式（如 JSON 结构化数据、二进制 base64 等），修改此函数。
    """
    entries = load_entries(CONTENT_DIR)
    matched = None
    for e in entries:
        if e["name"] == name:
            matched = e
            break
    if not matched:
        return {"content": [{"type": "text", "text": f"条目 '{name}' 未找到"}], "isError": True}

    path = Path(matched["path"])
    skill_dir = path.parent.resolve()
    files = matched.get("files") or []
    args = arguments if isinstance(arguments, dict) else {}

    # 1) 附件清单
    if args.get("list"):
        if not files:
            return {"content": [{"type": "text", "text": "本条目没有附件，正文即主体文档。"}]}
        lines = [f"{f}\t{(skill_dir / f).stat().st_size} B" for f in files]
        head = f"本条目附件共 {len(files)} 个（用 {{\"file\": \"<路径>\"}} 读取）："
        return {"content": [{"type": "text", "text": head + "\n" + "\n".join(lines)}]}

    # 2) 全文搜索
    pattern = str(args.get("grep") or "").strip()
    if pattern:
        return _grep(skill_dir, files, pattern)

    # 3) 读附件
    wanted = str(args.get("file") or "").strip()
    if wanted:
        target = (skill_dir / wanted).resolve()
        # 阻止 ../ 或符号链接把读取范围带出技能目录
        ok = target.is_relative_to(skill_dir) and target.is_file()
        if not ok:
            hits = [f for f in files if f == wanted or f.endswith("/" + wanted)]
            if len(hits) == 1:
                target = (skill_dir / hits[0]).resolve()
                ok = target.is_file()
        if not ok:
            avail = "、".join(files) or "（无附件）"
            return {
                "content": [{"type": "text", "text": f"附件 '{wanted}' 不存在。可用：{avail}"}],
                "isError": True,
            }
        try:
            return {"content": [{"type": "text", "text": target.read_text(encoding="utf-8")}]}
        except UnicodeDecodeError:
            return {
                "content": [{"type": "text", "text": f"'{wanted}' 不是文本文件（{target.stat().st_size} B）。"}],
                "isError": True,
            }

    # 4) 正文
    return {"content": [{"type": "text", "text": path.read_text(encoding="utf-8")}]}


# ==================== MCP 协议主循环 ====================
# ⚠️ 除非要修改协议流程，否则以下通常不需要改动

MCP_PROTOCOL_VERSION = "2025-03-26"


def main():
    """MCP stdio 协议主循环：读 stdin JSON-RPC，写 stdout JSON-RPC"""
    initialized = False
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        method = req.get("method", "")
        req_id = req.get("id")

        # MCP 初始化握手
        if method == "initialize":
            params = req.get("params", {})
            client_version = params.get("protocolVersion", MCP_PROTOCOL_VERSION)
            resp = {
                "jsonrpc": "2.0", "id": req_id,
                "result": {
                    "protocolVersion": client_version,
                    "capabilities": CAPABILITIES,
                    "serverInfo": SERVER_INFO,
                },
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        # initialized notification — 无需回复
        if method == "notifications/initialized":
            initialized = True
            continue

        params = req.get("params", {})

        if method == "tools/list":
            result = handle_list_tools()
        elif method == "tools/call":
            name = params.get("name", "")
            arguments = params.get("arguments", {})
            result = handle_call_tool(name, arguments)
        else:
            resp = {
                "jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        resp = {"jsonrpc": "2.0", "id": req_id, "result": result}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()