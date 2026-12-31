#!/usr/bin/env python3
"""敏感信息扫描 —《工程执行守则》第 2/10 条的硬强制层。

用法: check-secrets.py [目录]
命中即退出 1；输出只给 文件:行号:规则名，不复述敏感内容本身（守则第 10 条）。
误报时在该行行尾加 `# secret-ok` 显式豁免。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(
        r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{22,}\b"
    )),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("openai-anthropic-key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("huggingface-token", re.compile(r"\bhf_[A-Za-z0-9]{30,}\b")),
    ("npm-token", re.compile(r"\bnpm_[A-Za-z0-9]{36}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("stripe-live-key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{20,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}\b")),
    (
        "inline-credential",
        re.compile(r"(?i)\b(?:api[_-]?key|secret|token|passwd|password)\b\s*[:=]\s*[\"'][^\"'\\\s]{8,}[\"']"),
    ),
]

SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__",
    ".pytest_cache", ".ruff_cache", ".mypy_cache", ".tox", "coverage", ".next",
}
SKIP_FILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "uv.lock",
    "Cargo.lock", "poetry.lock",
}
SKIP_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
    ".tar", ".woff", ".woff2", ".ttf", ".mp4", ".mp3", ".sqlite", ".db",
}
SUPPRESS = "# secret-ok"
MAX_BYTES = 2 * 1024 * 1024


def scan_file(path: Path) -> list[str]:
    if path.name in SKIP_FILES or path.suffix.lower() in SKIP_EXT:
        return []
    try:
        raw = path.read_bytes()[:MAX_BYTES]
    except OSError:
        return []
    if b"\x00" in raw[:4096]:  # binary
        return []
    hits: list[str] = []
    for lineno, line in enumerate(raw.decode("utf-8", errors="replace").splitlines(), 1):
        if SUPPRESS in line or len(line) > 5000:
            continue
        for name, pattern in PATTERNS:
            if pattern.search(line):
                hits.append(f"{path}:{lineno}: [{name}]")
    return hits


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    all_hits: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        all_hits.extend(scan_file(path))
    if all_hits:
        print("SECRETS FAIL — 命中敏感信息模式（不复述原文）:")
        for hit in all_hits:
            print(f"  {hit}")
        print("处理：删除/脱敏真实密钥；确认为样例时在该行行尾加 `# secret-ok`。")
        return 1
    print("secrets: 未发现硬编码敏感信息")
    return 0


if __name__ == "__main__":
    sys.exit(main())
