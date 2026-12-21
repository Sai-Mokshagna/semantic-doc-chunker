from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ChunkConfig:
    max_tokens: int = 256
    overlap_tokens: int = 32

    def __post_init__(self) -> None:
        if self.max_tokens <= 0:
            raise ValueError("max_tokens must be positive")
        if self.overlap_tokens < 0 or self.overlap_tokens >= self.max_tokens:
            raise ValueError("overlap_tokens must satisfy 0 <= overlap < max_tokens")


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    text: str
    token_estimate: int
    breadcrumb: str
    metadata: dict[str, str] = field(default_factory=dict)
