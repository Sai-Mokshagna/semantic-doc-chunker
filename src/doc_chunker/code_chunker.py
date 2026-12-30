from __future__ import annotations

import ast

from doc_chunker.markdown_chunker import estimate_tokens
from doc_chunker.models import Chunk, ChunkConfig


def chunk_python(
    source_code: str, *, source: str = 'module.py', config: ChunkConfig | None = None
) -> list[Chunk]:
    cfg = config or ChunkConfig()
    tree = ast.parse(source_code)
    lines = source_code.splitlines()
    chunks: list[Chunk] = []

    def add_node(node: ast.AST, breadcrumb: str) -> None:
        start = getattr(node, 'lineno', 1) - 1
        end = getattr(node, 'end_lineno', len(lines))
        snippet = '\n'.join(lines[start:end])
        toks = estimate_tokens(snippet)
        if toks <= cfg.max_tokens or not isinstance(node, ast.ClassDef):
            chunks.append(
                Chunk(
                    chunk_id=f"{source}:{len(chunks)}",
                    text=snippet,
                    token_estimate=toks,
                    breadcrumb=breadcrumb,
                    metadata={"source": source, "kind": "python"},
                )
            )
            return
        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                add_node(child, f"{breadcrumb}.{child.name}")

    for top in tree.body:
        if isinstance(top, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            add_node(top, top.name)
    return chunks
