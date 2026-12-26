# Changelog

## 1.1.0 (2026-12-26)

**Writing**

- Finished text no longer mentions "the notes" or lists missing data for the reader.
- Sections have size limits, so a finding such as "timing does not matter here" stays short.
- A request for one section returns only that section.
- New rule against adding small details that are not in the sources, and against percentages measured against the wrong base.

**Research and valuation**

- The skill now settles how customers pay (one-time, yearly, usage) before it sizes a market or sets a price.
- `model.py`: names for inputs in tables (`label`), a `metric` other than ARR for one-time sales, `ask_is_mine` when the price is your own proposal, correct minus signs, and a readable price chart when a value sits on the target line. Existing input files give the same result as before.

**Tests**

- Five test cases instead of three, and they now check the finished file. Results are in the README.

## 1.0.0 (2026-12-26)

First public release: seven-stage workflow, evidence ledger, valuation and return model, memo checker, Word builder, YouTube and GitHub research scripts, and three test cases.
