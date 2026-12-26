---
type: regex
target:
  source: file
  path: competition.md
pattern: '(the|our|your|these|provided) notes|notes (do not|don.t|give|say)|in the file'
flags: i
match: not_contains
weight: 1
---

The section never mentions the notes it was written from.
