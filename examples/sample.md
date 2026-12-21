# Retrieval Notes

## Hybrid Scoring

Combine lexical BM25 with dense similarity using Reciprocal Rank Fusion.

```python
# heading inside fence should stay grouped
score = 1.0 / (60 + rank)
```
