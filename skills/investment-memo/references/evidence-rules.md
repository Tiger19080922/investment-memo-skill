# Evidence rules

## Status of a claim

| Tag | Meaning |
|---|---|
| FACT | A primary or independent source shows it: filing, regulator, customer's own statement, code you read, a dated profile for a job title |
| REPORTED | Press or a third party says it, without showing proof |
| COMPANY | Only the company, its founders or its investors say it, wherever it was printed. A news story quoting the CEO is COMPANY |
| CALL | Someone told the user directly. Give role and date, not the name unless the user agrees |
| INFERENCE | Your reasoning from stated facts. Say which facts and why they lead there. At an early stage most deciding claims are this, and that is proper (`reasoning-with-little.md`) |
| ASSUMPTION | An input you chose. Give a range |
| CONTRADICTED | Sources disagree. Show both |
| NOT FOUND | Searched and missing. List where. If the decision depends on it, add an INFERENCE beside it |

A LinkedIn profile is written by its owner. It is FACT for "the profile says X", and good enough for ordinary dates and titles. Achievements on it are COMPANY-grade.

In the memo: `[FACT: LinkedIn; F12]`, `[COMPANY: founder interview, Jan 2026; F31]`, `[INFERENCE]`. One tag per claim group, not per sentence. These tags are for you: `build_docx.py` turns each into a small number and lists the sources as notes at the end, so the reader never sees the codes. Add `--tags` to print them, for a review copy.

## Ledger row

```json
{"id":"F12","claim":"Resolves about 80% of inbound calls at Customer A","status":"COMPANY","source":"Company case study","url":"https://...","published":"2026-08","accessed":"2026-12-26","track":"traction","critical":true,"rechecked":true,"origin":"company site","note":"No definition of resolved"}
```

- `origin`: who first said it. Five articles with one origin are one source.
- Private input: no url, `"source":"private: deck p.4"`.
- Undated page: `"published":"undated"`.
- If you saw only a search snippet and could not open the page, write "snippet only" in `note` and do not use FACT.

## Traps

- **Funding databases** lag and merge rounds. Prefer the announcement, then filings. "Raised to date" must equal the sum of the rounds listed, or say why not.
- **ARR** may be contracted, billed, annualised best month, or pilots. State which, or "definition not given".
- **Customer logos** may mean a pilot, a past pilot or one team. Look for the customer saying it.
- **Growth claims** need a base. "5x" from an unstated base is discounted in the text.
- **Headcount** differs across LinkedIn, press and payroll. Name the measure.
- **Benchmarks** run by the company: who chose the test, the rivals' settings, the sample size?
- **Auto-generated transcripts** mishear names and numbers. Confirm any figure elsewhere or mark it "as heard".
- **Units**: lakh and crore, million and billion, INR and USD. Recompute every conversion and state the exchange rate and date.
- Quotes: short, exact, linked. Paraphrase the rest.
