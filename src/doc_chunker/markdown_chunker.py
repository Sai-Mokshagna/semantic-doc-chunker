from __future__ import annotations

import re

from doc_chunker.models import Chunk, ChunkConfig

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def estimate_tokens(text: str) -> int:
    return max(1, len(text.split())) if text.strip() else 0


def chunk_markdown(
    text: str, *, source: str = 'doc.md', config: ChunkConfig | None = None
) -> list[Chunk]:
    cfg = config or ChunkConfig()
    lines = text.splitlines()
    heading_stack: list[tuple[int, str]] = []
    sections: list[tuple[str, list[str]]] = []
    buf: list[str] = []
    in_fence = False

    def flush() -> None:
        if buf:
            crumb = " > ".join(h for _, h in heading_stack) or "root"
            sections.append((crumb, list(buf)))
            buf.clear()

    for line in lines:
        if line.strip().startswith('```'):
            in_fence = not in_fence
            buf.append(line)
            continue
        if not in_fence:
            m = HEADING_RE.match(line)
            if m:
                flush()
                level = len(m.group(1))
                title = m.group(2)
                heading_stack = [(lvl, t) for lvl, t in heading_stack if lvl < level]
                heading_stack.append((level, title))
                buf.append(line)
                continue
        buf.append(line)
    flush()

    chunks: list[Chunk] = []
    idx = 0
    for crumb, sec_lines in sections:
        words = ' '.join(sec_lines).split()
        if not words:
            continue
        step = cfg.max_tokens - cfg.overlap_tokens
        for start in range(0, len(words), step):
            window = words[start : start + cfg.max_tokens]
            body = ' '.join(window)
            chunks.append(
                Chunk(
                    chunk_id=f"{source}:{idx}",
                    text=body,
                    token_estimate=len(window),
                    breadcrumb=crumb,
                    metadata={"source": source, "kind": "markdown"},
                )
            )
            idx += 1
            if start + cfg.max_tokens >= len(words):
                break
    return chunks
