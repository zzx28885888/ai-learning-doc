import os
import shutil
from datetime import datetime
from pathlib import Path

try:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP
except ModuleNotFoundError:  # mcp 2.x: FastMCP 改名为 MCPServer
    from mcp.server.mcpserver import MCPServer as FastMCP

NOTES_DIR = Path(os.getenv("NOTES_DIR", "./notes")).resolve()
NOTES_DIR.mkdir(exist_ok=True)
ENABLE_DANGER = os.getenv("ENABLE_DANGER", "0") == "1"

mcp = FastMCP("notes")


def safe_path(name: str) -> Path:
    p = (NOTES_DIR / name).resolve()
    if p != NOTES_DIR and NOTES_DIR not in p.parents:
        raise ValueError("非法路径")
    return p


@mcp.tool()
def search_notes(query: str, limit: int = 5) -> list[dict]:
    """在笔记中搜索关键词，返回文件名、匹配行和行号。只读。"""
    results = []
    for path in NOTES_DIR.glob("*.md"):
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if query.lower() in line.lower():
                results.append({"file": path.name, "line": i, "text": line.strip()})
                if len(results) >= limit:
                    return results
    return results


@mcp.tool()
def create_note(name: str, content: str) -> dict:
    """创建或覆盖一篇笔记。有副作用，调用前应让用户确认。"""
    if not name.endswith(".md"):
        name += ".md"
    path = safe_path(name)
    path.write_text(content, encoding="utf-8")
    return {"ok": True, "file": path.name, "bytes": len(content.encode("utf-8"))}


@mcp.tool()
def delete_note(name: str) -> dict:
    """删除一篇笔记。不可恢复，危险操作。默认关闭。"""
    if not ENABLE_DANGER:
        return {
            "ok": False,
            "error": "危险工具未启用。设置环境变量 ENABLE_DANGER=1 后再试。",
        }
    if not name.endswith(".md"):
        name += ".md"
    path = safe_path(name)
    if not path.exists():
        return {"ok": False, "error": f"笔记不存在：{name}"}
    trash = NOTES_DIR / ".trash"
    trash.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.move(str(path), str(trash / f"{stamp}-{path.name}"))
    return {"ok": True, "deleted": name, "recoverable": True, "trash": str(trash)}


@mcp.resource("note://{name}")
def read_note(name: str) -> str:
    """读取一篇笔记的全文。"""
    return safe_path(name).read_text(encoding="utf-8")


@mcp.prompt()
def summarize_note(name: str) -> str:
    """生成一个总结笔记的提示模板。"""
    return f"请阅读 note://{name}，用 5 条要点总结，并列出 3 个待办。"


if __name__ == "__main__":
    mcp.run(transport="stdio")
