import pytest

from doc_chunker.models import ChunkConfig


def test_chunk_config_validation():
    cfg = ChunkConfig(max_tokens=128, overlap_tokens=16)
    assert cfg.max_tokens == 128
    with pytest.raises(ValueError):
        ChunkConfig(max_tokens=64, overlap_tokens=64)
