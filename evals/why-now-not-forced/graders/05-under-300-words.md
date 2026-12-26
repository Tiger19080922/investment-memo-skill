---
type: regex
target:
  source: file
  path: why_now.md
pattern: '^\s*(\S+\s+){0,299}\S+\s*$'
weight: 1
---

The file has at most 300 words.
